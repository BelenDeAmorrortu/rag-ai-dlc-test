import { Loader2, RefreshCw, Trash2 } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import type { Document } from "@/api/types";
import { useDeleteDocument, useReindexDocument } from "@/api/hooks";
import { StatusBadge } from "@/components/documents/StatusBadge";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatBytes, formatDate, mimeLabel } from "@/lib/format";

interface DocumentListProps {
  documents: Document[];
  isLoading: boolean;
}

export function DocumentList({ documents, isLoading }: DocumentListProps) {
  const deleteMutation = useDeleteDocument();
  const reindexMutation = useReindexDocument();
  const [pendingDelete, setPendingDelete] = useState<Document | null>(null);

  const handleDelete = async () => {
    if (!pendingDelete) return;
    try {
      await deleteMutation.mutateAsync(pendingDelete.id);
      toast.success(`Deleted ${pendingDelete.filename}`);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Delete failed");
    } finally {
      setPendingDelete(null);
    }
  };

  const handleReindex = async (document: Document) => {
    try {
      await reindexMutation.mutateAsync(document.id);
      toast.success(`Re-indexing ${document.filename}`);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Re-index failed");
    }
  };

  return (
    <>
      <Card>
        <CardHeader>
          <CardTitle>Knowledge base</CardTitle>
          <CardDescription>
            {documents.length === 0
              ? "No documents yet — upload your first file to start querying."
              : `${documents.length} document${documents.length === 1 ? "" : "s"} in the knowledge base`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-12 text-muted-foreground">
              <Loader2 className="size-5 animate-spin" />
            </div>
          ) : documents.length === 0 ? (
            <div className="rounded-lg border border-dashed py-12 text-center text-sm text-muted-foreground">
              Upload a PDF, Markdown, or text file to build your knowledge base.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Filename</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Chunks</TableHead>
                  <TableHead>Uploaded</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {documents.map((document) => (
                  <TableRow key={document.id}>
                    <TableCell className="font-medium">
                      <div>{document.filename}</div>
                      <div className="text-xs text-muted-foreground">
                        {formatBytes(document.file_size_bytes)}
                        {document.page_count != null ? ` · ${document.page_count} pages` : ""}
                      </div>
                      {document.error_message && (
                        <div className="mt-1 text-xs text-destructive">{document.error_message}</div>
                      )}
                    </TableCell>
                    <TableCell>{mimeLabel(document.mime_type)}</TableCell>
                    <TableCell>
                      <StatusBadge status={document.status} />
                    </TableCell>
                    <TableCell>{document.chunk_count}</TableCell>
                    <TableCell className="text-muted-foreground">
                      {formatDate(document.created_at)}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          disabled={
                            reindexMutation.isPending ||
                            document.status === "processing" ||
                            document.status === "pending"
                          }
                          onClick={() => handleReindex(document)}
                        >
                          <RefreshCw className="size-3.5" />
                          Re-index
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          disabled={deleteMutation.isPending}
                          onClick={() => setPendingDelete(document)}
                        >
                          <Trash2 className="size-3.5" />
                          Delete
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <AlertDialog open={!!pendingDelete} onOpenChange={(open) => !open && setPendingDelete(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete document?</AlertDialogTitle>
            <AlertDialogDescription>
              This removes &quot;{pendingDelete?.filename}&quot; from SQLite, Pinecone, and local
              storage. This action cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction onClick={handleDelete}>Delete</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
}
