import { Info } from "lucide-react";

// Text the app's code wrote about an AI answer, shown apart from the model's own
// (ST-08, BLG-UX-07, v9.21; dashboard.md §5 App-Written Notes). `notes` is one
// *_notes list from POST /ai/daily-briefing or POST /ai/chat.
export default function AppNote({ notes }) {
  return (notes || []).map((note, i) => (
    <p
      key={i}
      data-testid="ai-app-note"
      data-kind={note.kind}
      className="flex items-start gap-1.5 pt-1 text-xs text-app-muted"
    >
      <Info className="w-3.5 h-3.5 mt-px shrink-0" aria-hidden="true" />
      <span>
        <span className="font-medium">Added by the app:</span> {note.text}
      </span>
    </p>
  ));
}
