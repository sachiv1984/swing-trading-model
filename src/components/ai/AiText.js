import { splitEmphasis } from "../../lib/aiEmphasis";

// The model's own text, with its **bold** and *italic* marks shown as such
// (BLG-FE-374, BLG-FE-375; positions.md §Ask the AI Widget, dashboard.md §5).
// The words never change.
export default function AiText({ text }) {
  return splitEmphasis(text).map((part, i) => {
    if (part.tag === "strong") return <strong key={i} className="font-semibold">{part.text}</strong>;
    if (part.tag === "em") return <em key={i}>{part.text}</em>;
    return <span key={i}>{part.text}</span>;
  });
}
