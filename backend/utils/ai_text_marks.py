"""Formatting marks in AI-written text (BLG-FE-376, v9.21).

Every §13.2 language check reads the text through without_marks(), so a mark
inside or before the words can't hide advice from a check: "You **should**
exit" is read as "You should exit". The page shows **bold**, *italic* and
"# heading" as formatting (src/lib/aiEmphasis.js) and the other marks as typed.
"""
import re

_LINE_START_RE = re.compile(r"(?m)^[ \t]{0,3}(?:(?:>|#{1,6}[ \t])[ \t]*)+")
_BOLD_OR_CODE_RE = re.compile(r"\*\*|__|`")
_ITALIC_RES = (
    re.compile(r"(?<![\w*])\*([^\s*](?:[^*\n]*[^\s*])?)\*(?![\w*])"),
    re.compile(r"(?<!\w)_([^\s_](?:[^_\n]*[^\s_])?)_(?!\w)"),
)


def without_marks(text: str) -> str:
    """The text without its bold, italic, code, heading and quote marks."""
    text = _LINE_START_RE.sub("", text)
    text = _BOLD_OR_CODE_RE.sub("", text)
    for italic in _ITALIC_RES:
        text = italic.sub(r"\1", text)
    return text
