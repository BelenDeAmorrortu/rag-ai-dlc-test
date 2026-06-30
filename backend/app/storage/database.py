import logging
import shutil
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine, event
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config.settings import Settings
from app.models.document import ProcessingStatus, utc_now

logger = logging.getLogger(__name__)
Base = declarative_base()


class DocumentModel(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    filename = Column(String, nullable=False)
    mime_type = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    page_count = Column(Integer, nullable=True)
    chunk_count = Column(Integer, nullable=False, default=0)
    status = Column(String, nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)


class DocumentRepository:
    def __init__(self, settings: Settings) -> None:
        settings.sqlite_db_path.parent.mkdir(parents=True, exist_ok=True)
        self._engine = create_engine(
            f"sqlite:///{settings.sqlite_db_path}",
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(self._engine, "connect")
        def set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

        Base.metadata.create_all(self._engine)
        self._session_factory = sessionmaker(bind=self._engine, autoflush=False, autocommit=False)

    @contextmanager
    def session(self) -> Session:
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def create(
        self,
        *,
        filename: str,
        mime_type: str,
        file_path: str,
        file_size_bytes: int,
        page_count: int | None = None,
    ) -> DocumentModel:
        now = utc_now()
        document = DocumentModel(
            id=str(uuid4()),
            filename=filename,
            mime_type=mime_type,
            file_path=file_path,
            file_size_bytes=file_size_bytes,
            page_count=page_count,
            chunk_count=0,
            status=ProcessingStatus.PENDING.value,
            error_message=None,
            created_at=now,
            updated_at=now,
        )
        with self.session() as session:
            session.add(document)
            session.flush()
            session.refresh(document)
            session.expunge(document)
        return document

    def get_by_id(self, document_id: str) -> DocumentModel | None:
        with self.session() as session:
            document = session.get(DocumentModel, document_id)
            if document:
                session.expunge(document)
            return document

    def list_all(self) -> list[DocumentModel]:
        with self.session() as session:
            documents = (
                session.query(DocumentModel).order_by(DocumentModel.created_at.desc()).all()
            )
            for document in documents:
                session.expunge(document)
            return documents

    def update_status(
        self,
        document_id: str,
        status: ProcessingStatus,
        *,
        chunk_count: int | None = None,
        page_count: int | None = None,
        error_message: str | None = None,
    ) -> DocumentModel | None:
        with self.session() as session:
            document = session.get(DocumentModel, document_id)
            if not document:
                return None
            document.status = status.value
            document.updated_at = utc_now()
            if chunk_count is not None:
                document.chunk_count = chunk_count
            if page_count is not None:
                document.page_count = page_count
            if error_message is not None:
                document.error_message = error_message
            elif status != ProcessingStatus.FAILED:
                document.error_message = None
            session.flush()
            session.refresh(document)
            session.expunge(document)
            return document

    def update_file_path(self, document_id: str, file_path: str) -> None:
        with self.session() as session:
            document = session.get(DocumentModel, document_id)
            if document:
                document.file_path = file_path
                document.updated_at = utc_now()

    def has_indexed_documents(self) -> bool:
        with self.session() as session:
            count = (
                session.query(DocumentModel)
                .filter(DocumentModel.status == ProcessingStatus.INDEXED.value)
                .count()
            )
            return count > 0

    def delete(self, document_id: str) -> bool:
        with self.session() as session:
            document = session.get(DocumentModel, document_id)
            if not document:
                return False
            session.delete(document)
            return True


class FileStorageManager:
    def __init__(self, settings: Settings) -> None:
        self._upload_dir = settings.upload_dir
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    def save(self, document_id: str, filename: str, content: bytes) -> Path:
        document_dir = self._upload_dir / document_id
        document_dir.mkdir(parents=True, exist_ok=True)
        target = document_dir / filename
        target.write_bytes(content)
        return target.resolve()

    def delete_document_files(self, file_path: str) -> None:
        path = Path(file_path)
        if path.exists():
            path.unlink()
        parent = path.parent
        if parent.exists() and parent.is_dir():
            shutil.rmtree(parent, ignore_errors=True)
