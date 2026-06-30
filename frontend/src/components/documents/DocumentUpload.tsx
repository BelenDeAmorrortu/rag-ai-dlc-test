import { Loader2, Upload } from "lucide-react";
import { useRef } from "react";
import { toast } from "sonner";

import { useUploadDocument } from "@/api/hooks";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const ACCEPT = ".pdf,.md,.txt,.markdown";

export function DocumentUpload() {
  const inputRef = useRef<HTMLInputElement>(null);
  const upload = useUploadDocument();

  const handleFiles = async (files: FileList | null) => {
    if (!files?.length) return;
    const file = files[0];
    try {
      await upload.mutateAsync(file);
      toast.success(`Uploaded ${file.name}`);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Upload failed");
    } finally {
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Upload document</CardTitle>
        <CardDescription>
          PDF (≤50 pages), Markdown, or plain text — max 10 MB. Processing runs synchronously.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPT}
          className="hidden"
          onChange={(event) => handleFiles(event.target.files)}
        />
        <Button
          type="button"
          disabled={upload.isPending}
          onClick={() => inputRef.current?.click()}
        >
          {upload.isPending ? (
            <Loader2 className="size-4 animate-spin" />
          ) : (
            <Upload className="size-4" />
          )}
          Choose file
        </Button>
      </CardContent>
    </Card>
  );
}
