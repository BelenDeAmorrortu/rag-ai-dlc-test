import { useDocuments } from "@/api/hooks";
import { DocumentList } from "@/components/documents/DocumentList";
import { DocumentUpload } from "@/components/documents/DocumentUpload";

export function DocumentsPage() {
  const { data: documents = [], isLoading } = useDocuments();

  return (
    <div className="space-y-6">
      <DocumentUpload />
      <DocumentList documents={documents} isLoading={isLoading} />
    </div>
  );
}
