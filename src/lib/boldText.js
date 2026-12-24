// BLG-FE-374: the AI marks key words with Markdown bold (**word**). Split a
// text into plain and bold parts; every other character is kept as written.
// A mark with no partner, or with a space just inside it ("2 ** 3"), is not
// bold and stays visible.
const BOLD = /\*\*(?=\S)([^*\n]*[^*\s])\*\*/g;

export function splitBold(text) {
  if (typeof text !== "string" || !text) return [];
  const parts = [];
  let last = 0;
  for (const match of text.matchAll(BOLD)) {
    if (match.index > last) parts.push({ text: text.slice(last, match.index), bold: false });
    parts.push({ text: match[1], bold: true });
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push({ text: text.slice(last), bold: false });
  return parts;
}
