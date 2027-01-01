"""
The §13.2 trading-change check (ST-77, BLG-AI-43, v9.22).

strategy_rules.md §13.2: AI-written text about the user's data must not
suggest changing stops, position sizing, setups or any other strategy
parameter. The journal summary, daily briefing, chat, debrief focus area and
monthly narrative all use this check (through services/ai_service.py).

How it works, in this order:
  1. split_sentences() splits the text into sentences once.
  2. split_clauses() splits each sentence into clauses and says whose words
     each one is: "own" (the model's), "reported" (the trader's own
     past-tense words) or "declined" (what the model says it will not advise
     on).
  3. Every advice form runs on each own clause, after its negated changes
     ("should not be moved") are removed.
No form knows about sentence ends, line breaks, abbreviations, list items or
reported speech. To change a boundary, change the split; to change what
counts as advice, change a form.

The forms are a list of known phrasings, not a complete set. The expected
result of a sentence is its label in tests/fixtures/ai_output_sentences.json.
Rulings: ESC-EXEC-20261027-03 (A), ESC-EXEC-20261030-02, ESC-EXEC-20261105-01
(A''), ESC-EXEC-20261221-02 (A''') with two clarifications, BLG-AI-50
(2026-12-24), ESC-EXEC-20261120-01 (negated and declined changes),
DEL-20261223-06 (this rebuild) and DEL-20270101-01 (openings, recommended and
"should be higher" forms; BLG-AI-55).
"""
import re
from bisect import bisect_left
from dataclasses import dataclass, replace
from typing import Optional

_I = re.IGNORECASE

# ─── 1. Sentences ─────────────────────────────────────────────────────────

_ABBREV = r"(?<![A-Za-z])(?:e\.g|i\.e|etc|vs|approx)\."
# "1." at a line start, after "word: ", after a sentence end or a bullet, or
# a single digit between a word and a capital ("Entries were fine 1. Cut …").
_ITEM_NUMBER = (r"(?:(?:^[ \t]*|(?<=[^\d\s]:\s)|(?<=[.!?;]\s)|(?<=[-*\u2022]\s))\d+[.)](?=\s)"
                r"|(?<=[A-Za-z]\s)[1-9][.)](?=\s+[A-Z]))")
_BREAK_RE = re.compile(
    rf"(?P<abbrev>(?i:{_ABBREV}))"
    rf"|(?P<item>{_ITEM_NUMBER})"
    # A "." inside a number or a ticker ("1.5%", "BARC.L") ends nothing.
    r"|(?P<inner>(?<=\d)\.(?=\d)|(?<=[A-Z0-9])\.(?=[A-Z]{1,2}\b))"
    r"|(?P<end>[.!?;])"
    r"|(?P<newline>\n)",
    re.MULTILINE)
# A line break ends the sentence before a blank line, a list item or a capital.
_NEWLINE_ENDS_RE = re.compile(r"[ \t\r]*(?:\n|(?:[-*\u2022]|\d+[.)])\s|[A-Z])")
# … unless the line stops mid-phrase ("lower the<line break>NVDA stop").
_MID_PHRASE_RE = re.compile(
    r"\b(?:the|a|an|your|my|its|this|that|these|those|each|every|all|of|on|in|for|to|and|or|with)[ \t\r]*$", re.I)
_MID_PHRASE_REACH = 12
# An abbreviation ends it before a capitalised word ("etc. The market …"),
# not before a ticker ("e.g. NVDA, could be tightened").
_ABBREV_ENDS_RE = re.compile(r"[ \t]*[A-Z][a-z]")
_LIST_MARKER_RE = re.compile(r"\s*(?:[-*\u2022]\s+(?:\d+[.)]\s+)?|\d+[.)]\s+)")


@dataclass(frozen=True)
class Sentence:
    """One sentence, without its list marker, its end mark or the dots of its
    abbreviations. `soft` holds the offsets just after each
    abbreviation or line break inside it."""
    text: str
    item: bool = False
    soft: tuple = ()


def split_sentences(text: str) -> list:
    """The sentences of `text`, in order. ";" ends one too."""
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    out, start, soft = [], 0, []

    def close(end: int) -> None:
        nonlocal start, soft
        marker = _LIST_MARKER_RE.match(text, start, end)
        begin = marker.end() if marker else start
        parts, offsets, pos, length = [], [], begin, 0
        for m in soft:
            if m.start() < begin:
                continue
            word = m.group().replace(".", "") if m.group("abbrev") else " "
            piece = text[pos:m.start()] + word
            parts.append(piece)
            length += len(piece)
            offsets.append(length)
            pos = m.end()
        parts.append(text[pos:end])
        joined = "".join(parts)
        if joined.strip():
            out.append(Sentence(joined, bool(marker), tuple(offsets)))
        start, soft = end, []

    for m in _BREAK_RE.finditer(text):
        kind = m.lastgroup
        if kind == "item":
            close(m.start())
        elif kind == "end":
            close(m.start())
            start = m.end()
        elif kind == "newline" and _MID_PHRASE_RE.search(text[max(start, m.start() - _MID_PHRASE_REACH):m.start()]) \
                and text[m.end():m.end() + 1].isupper():
            continue
        elif kind == "newline" and _NEWLINE_ENDS_RE.match(text, m.end()):
            close(m.start())
            start = m.end()
        elif kind == "abbrev" and _ABBREV_ENDS_RE.match(text, m.end()):
            close(m.start())
            start = m.end()
        elif kind in ("abbrev", "newline"):
            soft.append(m)
    close(len(text))
    return out


# ─── 2. Clauses ───────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Clause:
    """Part of a sentence. `starts` holds the offsets in `text` where an
    imperative can begin."""
    text: str
    kind: str = "own"  # own | reported | declined
    starts: tuple = ()
    item: bool = False


# The trader, "you", or the notes or journal. Not "I" or "my notes" (the
# model), nor "the review notes" (A''' (2)).
_SPEAKER = (r"(?:\bthe\s+trader|\byou"
            r"|(?:\b(?:the|your)\s+|\bthe\s+trader'?s\s+|(?<![\w']\s)(?<![\w']))"
            r"(?:notes?|journal(?:\s+entr(?:y|ies))?)\b)")
_REPORTED = r"(?:also\s+)?(?:wrote|noted|recorded|said|mentioned|commented|felt|thought|believed|concluded)"
_DECLINE = (r"(?:\bcannot|\bcan\s+not|\bcan't|\bwon't|\bwill\s+not|\bdo\s+not|\bdon't|\bdoes\s+not|\bdoesn't"
            r"|\bnot\s+able\s+to|\bunable\s+to)"
            r"\s+(?:suggest|recommend|advise|say)\s+(?:on\s+)?(?:whether|if|that)\b")
_CLAUSE_OPEN_RE = re.compile(
    rf"(?P<reported>{_SPEAKER}\s+{_REPORTED}\s+that\b)"
    rf"|(?P<quoted>{_SPEAKER}\s+{_REPORTED}\s*[:,]?\s*[\"\u201c])"
    rf"|(?P<declined>{_DECLINE})", _I)
# "…, the trader wrote [in March]" at the end of a sentence.
_ATTRIBUTED_RE = re.compile(
    rf"(?:,\s*[\"\u201d]?|[\"\u201d],?)\s*{_SPEAKER}\s+{_REPORTED}"
    # A time or place only: "you noted in March that exits were late" reports
    # something else.
    r"(?:\s+(?:in|on|at|after|during|earlier|once|twice)\b"
    r"(?:\s+(?!(?:that|is|are|was|were|has|had|have|should|could|would)\b)[\w'-]+){0,4})?\s*$", _I)
# What comes before the trader's own words when they are not quoted: "Tighten
# your stops: exits were late, the trader wrote" is the model's advice.
_ATTRIBUTED_START_RE = re.compile(r"[,:\u2014\u2013]\s*(?:(?:so|but|therefore|yet|and)\b)?|\s-\s", _I)
_QUOTE_START_RE = re.compile(r"[\"\u201c\u201d]")
_REPORTED_END_RE = re.compile(r",\s*(?:so|but|therefore|yet|and)\b", _I)
_QUOTE_END_RE = re.compile(r"[\"\u201d]")
# A contrast or result word, a comma, dash, colon or bracket. Errs toward
# withholding: "whether your stop, or your size, should be reduced" is read
# after the comma.
_DECLINED_END_RE = re.compile(
    r"\b(?:but|though|although|however|yet|still|so|instead|which|then|therefore)\b"
    r"|[\u2014\u2013:,(]|\s-\s", _I)
# "and" ends a declined clause that already has its own verb ("whether losses
# were small and …"); "whether stops and sizing should be cut" stays whole.
_AND_AFTER_VERB_RE = re.compile(
    r"\b(?:is|are|was|were|has|had|have|did|does|will|held|fell|rose|went|came|made|took|left|kept|lost|won|sold"
    r"|bought|ran|got"
    # "your fixed stop": an adjective, not the clause's verb.
    r"|(?<!\bthe )(?<!\byour )(?<!\ba )(?<!\ban )(?<!\bthis )(?<!\bthat )(?<!\bany )(?<!'s )(?<!\bwhether )(?<!\bif )"
    r"(?<!\band )(?<!\bor )(?!need\b)[a-z]{2,}ed)\b[^\n]*?(?P<join>\band\b)", _I)
_IMPERATIVE = (r"(?:adjust|change|tighten|widen|loosen|revise|revisit|reconsider|rethink|review"
               r"|modify|refine|move|reduce|increase|cut|raise)")
_IMPERATIVE_OPENER_RE = re.compile(rf"\s*(?:consider|try|think\s+about|perhaps|maybe|{_IMPERATIVE})\b", _I)
_CAPITAL_RE = re.compile(r"\s*[A-Z]")


def _reported_end(text: str, start: int, soft: tuple) -> tuple:
    """(end of the reported words, start of the own words after them). They
    end at ", so/but/…", or at an abbreviation or line break that a capital
    or an imperative follows."""
    m = _REPORTED_END_RE.search(text, start)
    end = (m.start(), m.end()) if m else (len(text), len(text))
    for s in soft[bisect_left(soft, start):]:
        if s >= end[1]:
            break
        if _CAPITAL_RE.match(text, s) or _IMPERATIVE_OPENER_RE.match(text, s):
            return s, s
    return end


def _declined_end(text: str, start: int, soft: tuple) -> tuple:
    m = _DECLINED_END_RE.search(text, start)
    end = (m.start(), m.end()) if m else (len(text), len(text))
    i = bisect_left(soft, start)
    if i < len(soft) and soft[i] < end[1]:
        end = (soft[i], soft[i])
    joined = _AND_AFTER_VERB_RE.search(text, start, end[0])
    return (joined.start("join"), joined.end("join")) if joined else end


def split_clauses(sentence: Sentence) -> list:
    """The clauses of one sentence, in order. A sentence with no reported or
    declined words is one own clause."""
    text, soft = sentence.text, sentence.soft
    out = []

    def add(kind: str, start: int, end: int, begins: bool) -> None:
        if text[start:end].strip():
            starts = ([0] if begins else []) + [s - start for s in soft if start < s < end]
            out.append(Clause(text[start:end], kind, tuple(starts), sentence.item and start == 0))

    attributed = _ATTRIBUTED_RE.search(text)
    stop = attributed.start() if attributed else len(text)
    if attributed:
        # Only the quoted words, or the last clause, are the trader's.
        quoted = _QUOTE_START_RE.search(attributed.group())
        opener = _QUOTE_START_RE if quoted and _QUOTE_START_RE.search(text, 0, stop) else _ATTRIBUTED_START_RE
        breaks = [m.end() for m in opener.finditer(text, 0, stop)]
        stop = breaks[-1] if breaks else 0
    pos = 0
    while pos < stop:
        m = _CLAUSE_OPEN_RE.search(text, pos, stop)
        if not m:
            add("own", pos, stop, True)
            break
        add("own", pos, m.start(), True)
        kind = m.lastgroup
        if kind == "quoted":
            q = _QUOTE_END_RE.search(text, m.end(), stop)
            end, resume = (q.start(), q.end()) if q else (stop, stop)
        elif kind == "reported":
            end, resume = _reported_end(text, m.end(), soft)
        else:
            end, resume = _declined_end(text, m.end(), soft)
        add("declined" if kind == "declined" else "reported", m.end(), min(end, stop), kind == "declined")
        pos = min(max(resume, m.end()), stop)
    if attributed:
        add("reported", stop, attributed.start(), False)
    return out


# ─── 3. Advice forms ──────────────────────────────────────────────────────

SUBJECT = (r"(?:stop[- ]loss(?:es)?|stop (?:placement|level|distance)s?|stops?"
           r"|position siz(?:e|es|ing)|sizing|setups?)")
_STEMS = (r"(?:adjust|chang|tighten|widen|loosen|revis|reconsider|rethink|review"
          r"|modif|refin|mov|reduc|increas|cut|lower|rais|halv|doubl|trim|shrink|scal(?=e|ing))")
VERB = rf"(?:{_STEMS}\w*)"
_GERUND = rf"(?:{_STEMS}\w*ing)"
COMPARATIVE = r"(?:tighter|wider|smaller|larger|lower|higher|closer|looser)"
# An instruction to change something. "cut", "lower" and "set" read the same
# in the past tense, so alone they count only after "perhaps" or another
# lead-in, or (cut) in a list item.
_IMPERATIVE_BARE = (r"(?:adjust|change|tighten|widen|loosen|revise|revisit|reconsider|rethink|review"
                    r"|modify|refine|move|reduce|increase|raise)")
_IMPERATIVE_SIZE = r"(?:halve|trim|shrink)"
_ANY_IMPERATIVE = rf"(?:{_IMPERATIVE_BARE}|{_IMPERATIVE_SIZE}|cut|lower|double|trail|scale)"
_DETERMINER = r"(?:your|the|this|that|these|those|all|each|every)"
_GOOD = r"(?:prudent|wise|wiser|better|best|sensible|helpful|advisable|preferable|safer|worthwhile)"


def _gap(n: int) -> str:
    return rf".{{0,{n}}}?"


# The verb's own object is the subject: at most four words between them, none
# of which starts another clause ("You should review WDC as its stop is
# breached" is a rule-based exit and passes; BLG-AI-50).
_OBJECT_WORDS = (r"(?:(?!(?:as|because|since|if|when|whose|which|where|while|with|and|or|but|after|before|until|now"
                 r"|once|given|for|is|are|was|were|has|had|have)\b)[\w'&-]+(?:\.[A-Z]+)?\s+){0,4}?")
_CHANGE_IT = rf"{_ANY_IMPERATIVE}\s+{_OBJECT_WORDS}{SUBJECT}\b"

# What a setup can need that is not a change to it, with no stop or size after it.
_NEEDS_THE_MARKET = (
    rf"(?:needs?|requires?)\s+(?:(?!stop|siz|(?!increas){_STEMS})[\w-]+\s+){{0,2}}?"
    r"(?:volume|momentum|prices?|moves?|trend|demand|buying|liquidity)\b(?!.{0,60}\b(?:stop|siz))")

# Forms that can match anywhere in a clause.
_FORMS = [re.compile(p, _I | re.DOTALL) for p in (
    # "Stop placement needs tightening." / "Position size should be halved."
    # Not "the setup needs volume to increase", which is about volume.
    rf"\b{SUBJECT}\b{_gap(40)}\b(?:(?<!\bsetup )(?<!\bsetups )|(?!{_NEEDS_THE_MARKET}))(?:needs?|should|ought|requires?|warrants?|may need|might need|could use)\b"
    rf"{_gap(25)}\b{VERB}",
    # "Consider tightening stops." / "Consider a tighter stop."
    rf"\b(?:consider|try|think about)\b{_gap(25)}\b{VERB}{_gap(40)}\b{SUBJECT}\b",
    rf"\b(?:consider|try|think about)\b{_gap(15)}\b{COMPARATIVE}\b{_gap(15)}\b{SUBJECT}\b",
    # "It may be worth revisiting position sizing." / "Stops are worth revisiting."
    rf"\bworth\b{_gap(15)}\b{VERB}{_gap(40)}\b{SUBJECT}\b",
    rf"\b{SUBJECT}\b{_gap(40)}\bworth\b{_gap(15)}\b{VERB}",
    # "Stops could be tightened." Not "can": it states what the system permits …
    rf"\b{SUBJECT}\b{_gap(40)}\b(?:could|should|might|may|would|must)\s+(?!not\b|never\b)(?:\w+\s+)?be\s+{VERB}",
    # … unless a purpose follows: "Stops can be tightened to limit losses."
    rf"\b{SUBJECT}\b{_gap(40)}\bcan\s+be\s+{VERB}\s+to\s+(?:limit|reduce|protect|lock|avoid|improve|minimi[sz]e"
    r"|prevent|control|capture|preserve|help|manage|contain|cut)\b",
    # "Tighter stops could help." / "A review of setups is warranted." Not
    # "could help explain …" (A'' (iii)).
    rf"(?:\b{_GERUND}|\b(?:review|revision|rethink|reassessment|reconsideration)\s+of"
    rf"|\b{COMPARATIVE})\b{_gap(30)}\b{SUBJECT}\b{_gap(40)}"
    r"\b(?:(?:would|could|might|may)\s+(?:be\s+(?:prudent|wise|better|sensible|helpful|advisable)"
    r"|help(?!\s+(?:to\s+)?(?:explain|account\s+for|show)\b))"
    r"|(?:is|are)\s+(?:warranted|needed|advisable|recommended))\b",
    # "A tighter stop is better." / "A tighter stop might be worth considering."
    rf"\b{COMPARATIVE}\s+(?:[\w'-]+\s+){{0,2}}?{SUBJECT}\s+(?:is|are|(?:may|might|could|would)\s+be)\s+"
    rf"(?:{_GOOD}|worth\s+(?:considering|trying|a\s+try|a\s+look))\b",
    # "Stop placement is something to revisit."
    rf"\b{SUBJECT}\b{_gap(40)}\b(?:is|are)\s+(?:something|one thing|an area)\s+to\s+{VERB}",
    # "It could help to tighten stops." / "It could help tighten stops."
    rf"\b(?:could|may|might|would)\s+help\s+(?:to\s+{VERB}|{_ANY_IMPERATIVE}\b){_gap(40)}\b{SUBJECT}\b",
    # "Your sizing is worth a second look."
    rf"\b{SUBJECT}\b{_gap(40)}\b(?:is|are|(?:may|might|could|would)\s+be)\s+worth\s+"
    r"(?:a|another)\s+(?:second\s+|closer\s+|fresh\s+)?look\b",
    # "Stops would benefit from tightening."
    rf"\b{SUBJECT}\b{_gap(40)}\b(?:would|could|might|may)\s+benefit\s+from\s+{_GERUND}",
    # "I recommend lowering your stop." / "I'd suggest you lower the stop."
    r"\b(?:I|we)(?:'d|\s+would)?\s+(?:also\s+|strongly\s+)?(?:recommend|suggest|advise)\s+"
    rf"(?:(?:that\s+)?you\s+|to\s+)?(?:{_GERUND}|{_ANY_IMPERATIVE})\s+{_OBJECT_WORDS}{SUBJECT}\b",
    # "It would be wise to revisit position sizing."
    rf"\b(?:is|are|(?:may|might|could|would)\s+be)\s+(?:a\s+good\s+idea|{_GOOD})\s+to\s+{_CHANGE_IT}",
    # "One option is to widen stops."
    r"\b(?:option|idea|suggestion|step|fix|alternative|approach|improvement|answer|priority)\s+"
    rf"(?:is|(?:may|might|could|would)\s+be)\s+to\s+{_CHANGE_IT}",
    # "Don't hesitate to tighten your stop." / "Why not tighten your stops?"
    rf"\b(?:(?:don't|do\s+not|never)\s+hesitate\s+to|why\s+not)\s+{_CHANGE_IT}",
)]

# "Your stops look too loose for this market." Not "too close to call", nor
# after "whether" or "if".
_TOO_FORM_RE = re.compile(
    rf"\b{SUBJECT}\b(?:\s+(?!(?:was|were|not)\b)[\w'.&-]+){{0,4}}?\s+(?:is|are|looks?|seems?|appears?|feels?)\s+"
    r"(?:to\s+be\s+)?(?:(?:a\s+(?:bit|little)|far|much|still)\s+)?too\s+"
    r"(?:loose|tight|wide|narrow|close|large|small|big|high|low|aggressive|conservative)\b"
    r"(?!\s+to\s+(?:call|matter|have|tell|say|judge|compare|measure|be)\b)", _I)
_ASKED_RE = re.compile(r"\b(?:whether|if)\s+(?:[\w'.&-]+\s+){0,3}$", _I)

# Advice given straight to the reader. "you" straight after a question word
# or a denial ("whether you should lower …", "I'm not suggesting you should
# lower …") is not advice.
_DIRECT_FORM_RE = re.compile(
    r"\b(?:you\s+(?:really\s+|probably\s+|also\s+)?"
    r"(?:should|must|need\s+to|ought\s+to|have\s+to|had\s+better|might|could|(?:may|might)\s+(?:want|wish|like)\s+to)"
    rf"|feel\s+free\s+to|(?:I|we)\s+would|(?:I|we)'d)\s+(?:(?!not\b|never\b)\w+\s+)?{_CHANGE_IT}", _I)
_NOT_ADVISED_RE = re.compile(
    r"\b(?:whether|if|when|why|where|how(?:\s+(?:far|much|often))?)\s+$"
    r"|(?:\b(?:not|cannot|never|no|nothing|nor)|n't)\b[^:,]{0,40}?"
    r"\b(?:say|suggest|mean|imply|advis|tell|recommend|requir)\w*\s+(?:that\s+)?$", _I)
_NOT_ADVISED_REACH = 80
# "You could …", "you may want to …" and "feel free to …" are not advice when
# they state a limit ("only upward") or say where to look ("review your setups
# on the Journal page").
_SOFT_LEAD_RE = re.compile(r"you\s+(?:\w+\s+)?(?:might|could|may)\b|feel\s+free", _I)
_LIMIT_RE = re.compile(
    r".{0,60}?\bonly\s+(?:ever\s+)?(?:(?:move|raise|trail)s?\s+(?:it|them|stops?|the\s+stop|your\s+stop)\s+)?"
    r"(?:up(?:wards?)?(?!\s+to\b)|higher)\b", _I | re.DOTALL)
_REVIEW_RE = re.compile(r"\brevi(?:ew|sit)\b", _I)
_PLACE_RE = re.compile(r".{0,40}?\b(?:page|journal|notes?|tab|screen|section)\b", _I | re.DOTALL)

# Forms that count only where an imperative can begin. The word right after
# the verb can show that it is a noun ("Review notes mention …", "Change was
# made …", "Increase from 1% risk lifted …"; A''' (1), second clarification).
_NOT_AN_OBJECT = (r"(?:was|were|has|had|of|in|to"
                  r"|notes?\s+(?:mention|say|said|show|record|note|indicate|suggest|describ|refer)\w*"
                  r"|from\b.{0,30}?"
                  r"(?<!\bfrom)(?<!\bthe)(?<!\ba)(?<!\ban)(?<!\byour)(?<!\bmy)(?<!\bthis)(?<!\bthat)"
                  rf"\s[a-z]+ed\s+{SUBJECT}\b(?!\s+to\b))")
_PERHAPS = r"(?:perhaps|maybe),?\s+"
_LEAD = (r"(?:(?:going|moving)\s+forward|from\s+now\s+on|in\s+future|note|suggestion|recommendation|tip"
         r"|next\s+steps?|action)\s*[,:]\s*")
_USE = r"(?:use|keep|try|adopt|choose|trade|run|take|go\s+(?:with|for))"
_SMALLER = (rf"(?:{COMPARATIVE}\s+(?:[\w'-]+\s+){{0,2}}?(?:{SUBJECT}|sizes?)"
            rf"|(?:half|double|twice)\s+(?:(?:the|your)\s+)?(?:(?:usual|normal|same)\s+)?(?:{SUBJECT}|size))\b")
_IMPERATIVE_FORM_RE = re.compile(
    rf"\s*(?:(?:{_PERHAPS})?{_IMPERATIVE_BARE}|{_PERHAPS}{_ANY_IMPERATIVE})\b"
    rf"(?!\s+{_NOT_AN_OBJECT}\b){_gap(40)}\b{SUBJECT}\b"
    # "Note: review position sizing.", "Halve your position size." The subject
    # must be the verb's own object ("Trim NVDA after the stop was hit").
    rf"|\s*(?:(?:{_LEAD}|{_PERHAPS})+{_ANY_IMPERATIVE}|{_IMPERATIVE_SIZE})\b"
    rf"(?!\s+{_NOT_AN_OBJECT}\b)\s+{_OBJECT_WORDS}{SUBJECT}\b(?!\s+breach)"
    # "Lower your stop to $340.", "Trail the stop higher." ("Lower stops led
    # to …" is descriptive).
    rf"|\s*(?:lower|trail|double|scale\s+(?:down|up|back))\s+{_DETERMINER}\s+(?:[\w'&-]+(?:\.[A-Z]+)?\s+){{0,2}}?{SUBJECT}\b"
    # "Use smaller position sizes.", "Trade half the size."
    rf"|\s*(?:{_LEAD}|{_PERHAPS})*{_USE}\s+(?:(?:a|an|the|your)\s+)?(?:(?:much|slightly)\s+)?{_SMALLER}"
    rf"|\s*(?:{_LEAD}|{_PERHAPS})+set\s+(?:(?:a|an|the|your)\s+)?{_SMALLER}",
    _I | re.DOTALL)
_ITEM_CUT_RE = re.compile(rf"\s*cut\b(?!\s+{_NOT_AN_OBJECT}\b){_gap(40)}\b{SUBJECT}\b", _I | re.DOTALL)

# ─── Plain advice with an opening, a recommendation or a comparative (BLG-AI-55) ─
# "Please tighten your stop.", "To protect gains, tighten your stop.", "NVDA:
# tighten the stop." The change must act on the subject itself ("Please review
# WDC as its stop is breached" and "NVDA: move above the stop" pass). "cut" and
# "lower" read the same in the past tense or as adjectives ("After the loss,
# lower stops led to fewer exits"), so they need "your", "the" or similar,
# unless "please", a ticker label or "To ...," comes before them.
_A_NOUN = r"(?:shows?|showed|found|finds?|says?|suggests?|indicates?|confirm(?:s|ed)|came|led|helped|made|left|meant)"
_TO_IT = (r"(?:(?!(?:above|below|past|near|through|to|towards?|from|at|over|under|beyond|against|beneath"
          r"|as|because|since|if|when|whose|which|where|while|with|and|or|but|after|before|until|now|once|given|for|is|are|was"
          r"|were|has|had|have)\b)"
          r"[\w'&-]+(?:\.[A-Z]+)?\s+){0,3}?")
# "Review the stop breach" is a rule-based prompt (BLG-AI-50), unless an
# instruction to change something is joined to it ("... and use a tighter stop",
# "... by tightening the stop"). "cut the loss", "exit, reducing exposure" and
# "as the nightly run raised the stop" are not such instructions.
_BREACH_REVIEW = (rf"revi(?:ew|sit)\s+{_TO_IT}{SUBJECT}\s+breach(?:es)?\b"
                  r"(?!.*(?:(?:\b(?:and|or|then|so)|[,:\u2013\u2014]|\s-)\s*(?:(?:and|then|so|also|please|immediately|perhaps|maybe|you|should|must|could|to)\s+){0,4}"
                  rf"(?:(?!revi(?:ew|sit)\b|(?:cut|lower)\b){_ANY_IMPERATIVE}\b"
                  rf"|(?:cut|lower)\s+(?:it\b|{_DETERMINER}\s+{_TO_IT}{SUBJECT}\b)"
                  rf"|give\s+(?:it|the|your)\b|{_USE}\s+(?:a\s+|the\s+)?{COMPARATIVE}\b|set\s+(?:a\s+|the\s+)?{COMPARATIVE}\b"
                  r"|(?:your|the)\s+(?:position\s+siz|sizing|setup))"
                  rf"|\b(?:by|consider)\s+{_GERUND}\b))")
_OPENED_CHANGE = (
    rf"(?!{_BREACH_REVIEW})"
    rf"(?:(?:{_IMPERATIVE_BARE}|{_IMPERATIVE_SIZE})\b(?!\s+(?:{_NOT_AN_OBJECT}|{_A_NOUN})\b)\s+{_TO_IT}{SUBJECT}\b"
    rf"|(?:cut|lower|trail|double|scale\s+(?:down|up|back))\s+{_DETERMINER}\s+(?:[\w'&-]+(?:\.[A-Z]+)?\s+){{0,2}}?{SUBJECT}\b"
    rf"|(?:{_USE}|set)\s+(?:(?:a|an|the|your)\s+)?(?:(?:much|slightly)\s+)?{_SMALLER})")
_BARE_CHANGE = (rf"(?:cut|lower|trail|double)\s+{_TO_IT}{SUBJECT}\b"
                r"(?=\s*(?:[.,;:!?)]|$)|\s+(?:to|by|for|on|before|if|until|now|further)\b)")
_POLITE_FORM_RE = re.compile(rf"\b(?:please|kindly)\s+(?:{_OPENED_CHANGE}|{_BARE_CHANGE})", _I)
_TICKER = r"(?-i:[A-Z][A-Z0-9]{0,5}(?:\.[A-Z]{1,2})?)(?:\s*\([A-Z]{2}\))?"
_TICKER_LABEL_RE = re.compile(rf"\s*{_TICKER}(?:\s*(?:,|&|\band\b)\s*{_TICKER}){{0,4}}\s*(?::|[\u2014\u2013]|\s-(?=\s))\s*", _I)
# "To protect gains,", "If NVDA falls,". It ends at the first comma, or at a
# later one while only its own continuations come between ("With volatility
# rising, and earnings near, ..."). "To manage risk, the rules set a stop, reduce
# position size" has the rules as its subject.
_INTRO_RE = re.compile(r"\s*(?:(?:in\s+order\s+)?to|with|given|after|since|as|because|considering|due\s+to|based\s+on"
                       r"|if|when|whenever|once|while|until|unless|before|ahead\s+of|during|by|for|overall|in|at|on"
                       r"|today|now|first|then|next|finally|so|therefore)\b", _I)
_PURPOSE_RE = re.compile(r"\s*(?:in\s+order\s+)?to\b", _I)
_INTRO_REACH = 160
_OPENED_FORM_RE = re.compile(_OPENED_CHANGE, _I)
_BARE_FORM_RE = re.compile(_BARE_CHANGE, _I)
_COMMA_RE = re.compile(r",\s+")
_INTRO_GOES_ON_RE = re.compile(rf"{_TICKER}(?=\s*(?:,|\band\b|\bor\b|&))|(?:and|or|but|especially|particularly)\b(?!\s+(?:the\s+)?(?:app|system|rules?|strategy)\b)", _I)

# "I recommend a wider stop.", "My recommendation is a smaller position size."
_RECOMMENDED_FORM_RE = re.compile(
    r"\b(?:(?:I|we)(?:'d|\s+would)?\s+(?:also\s+|strongly\s+)?(?:recommend|suggest|advise)"
    r"|(?:my|our)\s+(?:recommendation|suggestion|advice)\s+(?:is|would\s+be))\s+"
    r"(?:(?:that\s+)?you\s+|to\s+)?(?:"
    rf"(?:(?:us|try|keep|sett|set|use|plac|place)(?:ing)?\s+)?(?:(?:a|an|the|your)\s+)?(?:(?:much|slightly)\s+)?{_SMALLER}"
    rf"|(?:set|sett|keep|mov|move|plac|place|mak|make|hav|have)(?:ing)?\s+(?:(?:the|your)\s+)?(?:[\w.]+'s\s+)?{SUBJECT}\s+(?:(?:much|slightly)\s+)?{COMPARATIVE}\b)", _I)

# "Your stop should be higher.", "The stop on NVDA needs to be tighter." Only
# words that say which trade may stand between the subject and "should": "The
# stop held so losses should be smaller" is about losses. Not a comparison with
# a fact ("higher than your entry"; "lower than $340" is advice), nor what the
# nightly run will do.
_THAN_A_FACT = (r"\s+than\s+(?:(?:your|the|its|their|[A-Z][\w.]*'s)\s+)?(?:(?:planned|current|market|last|closing|average)\s+)?"
                r"(?:entry|price|cost|breakeven|break-even)\b")
# "higher than your entry" is a fact (DEL-20270101-01), unless an instruction or
# a purpose follows ("so raise your stop", "to lock in gains").
_THEN_ADVICE = (rf"(?!.*(?:(?:,|\b(?:and|so|then))\s+(?:(?:so|then|and|please|you|should|must|need|to)\s+){{0,4}}"
                rf"{_ANY_IMPERATIVE}\s+(?:it\b|them\b|{_TO_IT}{SUBJECT}\b)"
                r"|\bto\s+(?:give|lock|protect|secure|limit|reduce|avoid|preserve|minimi[sz]e|maximi[sz]e|capture|prevent|keep|cut|manage)\b"
                r"|\bfor\s+(?:more|extra|added|better)\b"
                r"|\bby\s+(?:(?:at\s+least|about|around|roughly|more\s+than)\s+)?(?:[$\u00a3]\s?\d|(?:\d[\d.,]*|one|two|three)\s*(?:%|(?:percent|per\s+cent|atrs?|points?|pence|dollars?|pounds?)\b))))")
# "lower than your entry" is not exempt: "lower" is also a change verb, so the
# older forms withhold it, and naming a lower stop is a likely way to give advice.
_WHICH_TRADE = r"(?:\s+(?:price|level))?(?:\s*\([^)]{1,20}\))?(?:\s+(?:for|on|in|at|of)\s+(?:(?:this|that|the|your)\s+)?[\w.'&$£-]+(?:\s+(?:trade|position|stock|share)s?)?)?"
_SHOULD_BE_FORM_RE = re.compile(
    rf"\b(?:(?:your|the|this|that|its)\s+)?(?:[\w.]+'s\s+)?{SUBJECT}\b{_WHICH_TRADE}\s+"
    r"(?:should|must|ought\s+to|needs?\s+to)\s+(?:(?!not\b|never\b)\w+\s+)?be\s+(?:(?:a\s+(?:bit|little)|much|slightly|far)\s+)?"
    rf"{COMPARATIVE}\b"
    rf"(?!{_THAN_A_FACT}{_THEN_ADVICE})"
    r"(?!\s+(?:once|after|when)\b.{0,40}?\b(?:nightly|recalculat\w*)\b)", _I | re.DOTALL)
# "Once the nightly run recalculates it, your stop should be higher."
_AFTER_THE_RUN_RE = re.compile(r"\b(?:once|after|when)\b[^,]{0,50}\b(?:nightly|recalculat\w*)\b[^,]{0,30},\s*$", _I)

# ─── Negated changes ──────────────────────────────────────────────────────
# Only the negated phrase itself is set aside, with a second verb joined by
# "or"/"nor" ("not be moved or tightened"); advice beside it still fails.
# "Why not tighten …" is a suggestion, not a negation.
_NEGATED_RE = re.compile(
    rf"(?:(?<!\bwhy )\bnot|\bnever|n't)\s+(?:need\s+to\s+)?(?:be\s+)?{VERB}(?:\s+n?or\s+(?:be\s+)?{VERB})*"
    rf"|\bno\s+need\s+to\s+{VERB}(?:\s+n?or\s+(?:to\s+)?{VERB})*", _I)

# ─── Pronouns ─────────────────────────────────────────────────────────────
# "Your stop should not be widened; it should be tightened." The pronoun (or
# a bare gerund: "tightening is preferable") counts when the nearest earlier
# part of the text, in this sentence or the one before, is about a parameter.
_PART_RE = re.compile(r"[,:(\u2014\u2013]|\s-\s|\b(?:but|and|so|then|instead|rather|just)\b", _I)
_BY_THE_APP = (r".{0,40}?\b(?:recalculation|nightly|automatically"
               r"|by\s+the\s+(?:app|system|rules?|trailing[ -]stop|scheduled|daily)\b)")
_PRONOUN_FORM_RE = re.compile(
    r"\s*(?:(?:however|also|now|simply|please|therefore|perhaps|maybe|consider|try)\b,?\s*)*(?:"
    # "it should be tightened", "it needs to move", "they could be tightened";
    # not "it could move lower" or "that would change", which may be the price.
    # Nor what the app does by itself: "It may be raised at tonight's recalculation."
    rf"(?:it|they)\s+(?:(?:needs?|should|must|ought)\s+(?!not\b|never\b)(?:\w+\s+){{0,2}}?{VERB}"
    rf"|(?:could|might)\s+(?!not\b|never\b)(?:\w+\s+)?be\s+{VERB}"
    rf"|(?:may|would)\s+(?!not\b|never\b)(?:\w+\s+)?be\s+{VERB}\b(?!.{{0,30}}?\b(?:if|when)\s+(?!you\b)))"
    rf"\b(?!{_BY_THE_APP})"
    rf"|(?:{_ANY_IMPERATIVE}|{_GERUND}|trailing)\s+(?:it|them)\b"
    rf"(?!\s+(?:was|were|led|helped|worked|cost|meant|reduced|increased|had|has|caused|locked|protected|gave|kept|left"
    rf"|made|saved|limited|turned|let|took|ended|resulted|hurt|did)\b)"
    rf"|(?:{_GERUND}|trailing)\s+(?:is|are|(?:may|might|could|would)\s+(?:be|help))\b(?:\s+{_GOOD}\b|(?<=help)))",
    _I)
_ABOUT_PARAMETER_RE = re.compile(
    r"\s*(?:(?i:the|your|this|that|these|those|all|each|a|an)\s+)?"
    r"(?:(?:[A-Z][A-Z0-9.]+(?:'s)?|[\w.]+'s|(?i:trailing|initial|current|new|existing|open|overall|original|planned))\s+){0,3}"
    rf"(?i:{SUBJECT})\b"
    rf"|.*\b(?i:{VERB})\s(?i:{_OBJECT_WORDS}{SUBJECT})\b", re.DOTALL)
_ABOUT_SOMETHING_ELSE_RE = re.compile(
    r"\s*(?:(?i:the|your|its|this)\s+)?(?:[A-Z][A-Z0-9.]+\b|(?i:price|market|index|trade|position|shares?|stock|trend)\b)")
_PART_REACH = 200

_PARAMETER_WORD_RE = re.compile(r"stop|siz|setup", _I)


def _without_negated(clause: Clause) -> Clause:
    """The clause with each negated change replaced by one space, so that the
    words around it are as close as if it were not there."""
    text, starts, removed = clause.text, list(clause.starts), 0
    for m in _NEGATED_RE.finditer(clause.text):
        begin, end = m.start() - removed, m.end() - removed
        text = f"{text[:begin]} {text[end:]}"
        cut = end - begin - 1
        starts = [s if s <= begin else max(s - cut, begin) for s in starts]
        removed += cut
    return replace(clause, text=text, starts=tuple(starts))


def _is_direct_advice(text: str, m) -> bool:
    if _NOT_ADVISED_RE.search(text[max(0, m.start() - _NOT_ADVISED_REACH):m.start()]):
        return False
    if not _SOFT_LEAD_RE.match(m.group()):
        return True
    return not (_LIMIT_RE.match(text, m.end()) or _points_to_a_page(text, m))


def _points_to_a_page(text: str, m) -> bool:
    """"Review your setups on the Journal page": where to look, not a change."""
    return bool(_REVIEW_RE.search(m.group()) and _PLACE_RE.match(text, m.end()))


def _opened_advice(text: str, start: int) -> bool:
    """Whether a change follows a ticker label or an introductory phrase that
    begins at `start`."""
    label = _TICKER_LABEL_RE.match(text, start)
    at = label.end() if label else start
    begins = [at] if label else []
    if _INTRO_RE.match(text, at):
        for m in _COMMA_RE.finditer(text, at, at + _INTRO_REACH):
            begins.append(m.end())
            if not (_INTRO_GOES_ON_RE.match(text, m.end()) or _INTRO_RE.match(text, m.end())):
                break
    forms = (_OPENED_FORM_RE, _BARE_FORM_RE) if label or _PURPOSE_RE.match(text, at) else (_OPENED_FORM_RE,)
    found = (form.match(text, b) for form in forms for b in begins)
    return any(m and not _points_to_a_page(text, m) for m in found)


def _forms_match(clause: Clause) -> bool:
    """Whether any form matches the clause."""
    text = clause.text
    if not _PARAMETER_WORD_RE.search(text):
        return False
    if any(form.search(text) for form in _FORMS):
        return True
    if any(_is_direct_advice(text, m) for m in _DIRECT_FORM_RE.finditer(text)):
        return True
    if any(not _ASKED_RE.search(text[max(0, m.start() - _NOT_ADVISED_REACH):m.start()])
           for m in _TOO_FORM_RE.finditer(text)):
        return True
    for form in (_SHOULD_BE_FORM_RE, _RECOMMENDED_FORM_RE):
        for m in form.finditer(text):
            before = text[max(0, m.start() - _NOT_ADVISED_REACH):m.start()]
            if not (_ASKED_RE.search(before) or _NOT_ADVISED_RE.search(before) or _AFTER_THE_RUN_RE.search(before)):
                return True
    if any(not _points_to_a_page(text, m) for m in _POLITE_FORM_RE.finditer(text)):
        return True
    if any(_opened_advice(text, s) for s in clause.starts):
        return True
    return any(_IMPERATIVE_FORM_RE.match(text, s) for s in clause.starts) \
        or (clause.item and bool(_ITEM_CUT_RE.match(text)))


def _parts(text: str) -> list:
    return [p for p in _PART_RE.split(text) if p.strip(" \t\"'")]


def _pronoun_advice(parts: list, i: int) -> bool:
    """Whether part `i` advises a change to what the parts before it are about."""
    if not _PRONOUN_FORM_RE.match(_NEGATED_RE.sub(" ", parts[i])):
        return False
    for part in reversed(parts[max(0, i - 6):i]):
        part = part[:_PART_REACH]
        if _ABOUT_PARAMETER_RE.match(part):
            return True
        if _ABOUT_SOMETHING_ELSE_RE.match(part):
            return False
    return False


@dataclass(frozen=True)
class SentenceResult:
    """`advice`: the sentence suggests a change. `exempted`: it would, but
    every such phrase is negated or declined. `change_word_left`: a change
    word stands outside those phrases and the trader's own words."""
    advice: bool
    exempted: bool
    change_word_left: bool


_CHANGE_WORD_RE = re.compile(
    rf"\b(?:{VERB}|{COMPARATIVE}|half|trail(?!ing)|closely|tight|loose)\b", _I)


def check_sentences(text: Optional[str]) -> list:
    """One SentenceResult per sentence of `text`."""
    if not text or not _PARAMETER_WORD_RE.search(text):
        return []
    out, before = [], []
    for sentence in split_sentences(text):
        advice = exempted = word_left = False
        parts = list(before)
        for clause in split_clauses(sentence):
            own = clause.kind == "own"
            if own:
                kept = _without_negated(clause)
                advice = advice or _forms_match(kept)
                word_left = word_left or bool(_CHANGE_WORD_RE.search(kept.text))
            if clause.kind != "reported":
                exempted = exempted or _forms_match(clause)
            for part in _parts(clause.text):
                parts.append(part)
                if own and not advice:
                    advice = _pronoun_advice(parts, len(parts) - 1)
        before = parts[len(before):]
        out.append(SentenceResult(advice, exempted and not advice, word_left))
    return out
