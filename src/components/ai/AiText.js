import { splitBold } from "../../lib/boldText";

// The model's own text, with its **bold** marks shown as bold (BLG-FE-374;
// positions.md §Ask the AI Widget, dashboard.md §5). The words never change.
export default function AiText({ text }) {
  return splitBold(text).map((part, i) =>
    part.bold ? <strong key={i} className="font-semibold">{part.text}</strong> : <span key={i}>{part.text}</span>
  );
}
