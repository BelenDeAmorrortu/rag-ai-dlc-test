import type { Citation } from "@/api/types";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatScore } from "@/lib/format";

interface CitationListProps {
  citations: Citation[];
}

export function CitationList({ citations }: CitationListProps) {
  if (citations.length === 0) return null;

  return (
    <Card className="border-dashed bg-muted/30">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium">Sources</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {citations.map((citation, index) => (
          <div key={`${citation.document_id}-${citation.chunk_index}-${index}`} className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-sm font-medium">{citation.document_name}</span>
              <Badge variant="secondary">Chunk {citation.chunk_index}</Badge>
              {citation.page_number != null && (
                <Badge variant="outline">Page {citation.page_number}</Badge>
              )}
              {citation.section_title && (
                <Badge variant="outline">{citation.section_title}</Badge>
              )}
              <Badge variant="default">{formatScore(citation.similarity_score)} match</Badge>
            </div>
            <p className="text-xs text-muted-foreground line-clamp-2">{citation.excerpt}</p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
