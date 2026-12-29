// BLG-FE-374, BLG-FE-375: the AI marks key words with Markdown bold (**word**)
// and italic (*word*). Split a text into plain, bold and italic parts; every
// other character is kept as written. A mark with no partner, with a space just
// inside it ("2 ** 3", "* list item") or inside a word ("2*3*4") stays visible.
// BLG-FE-376: a heading line ("# Title") is one bold part without its marks;
// "#1" and a "#" later in a line stay as written.
const MARKED = /\*\*\*([^\s*](?:[^*\n]*[^\s*])?)\*\*\*|\*\*([^\s*](?:[^*\n]*[^\s*])?)\*\*|\*([^\s*](?:[^*\n]*[^\s*])?)\*(?![\w*])/g;
const WORD_OR_STAR = /[\w*]/;
const HEADING_LINE = /^[ \t]{0,3}#{1,6}[ \t]+(\S.*)$/gm;

function splitMarks(text) {
  const parts = [];
  let last = 0;
  for (const match of text.matchAll(MARKED)) {
    const [whole, both, bold, italic] = match;
    if (italic && match.index > 0 && WORD_OR_STAR.test(text[match.index - 1])) continue;
    if (match.index > last) parts.push({ text: text.slice(last, match.index), tag: null });
    parts.push({ text: both || bold || italic, tag: italic ? "em" : "strong" });
    last = match.index + whole.length;
  }
  if (last < text.length) parts.push({ text: text.slice(last), tag: null });
  return parts;
}

export function splitEmphasis(text) {
  if (typeof text !== "string" || !text) return [];
  const parts = [];
  let last = 0;
  for (const match of text.matchAll(HEADING_LINE)) {
    const [whole, title] = match;
    parts.push(...splitMarks(text.slice(last, match.index)));
    const shown = title.replace(/[ \t]+#*[ \t]*$/, "");
    parts.push({ text: splitMarks(shown).map(part => part.text).join(""), tag: "strong" });
    last = match.index + whole.length;
  }
  parts.push(...splitMarks(text.slice(last)));
  return parts;
}
