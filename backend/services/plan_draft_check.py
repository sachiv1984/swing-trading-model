"""
Wording check for the sections "Improve with AI" drafts (ST-81, BLG-AI-53, v9.22).

The trader gives a planned entry price and a stop price. A draft must not turn
the first into a breakout, support or resistance level, nor the second into a
closing-price rule ("if price closes below the stop"). A Breakout setup type is
the trader's own label and passes.

Contract: docs/specs/api_contracts/ai_thesis_generation.md.
"""
import re
from typing import Optional

from services.trading_change_check import split_sentences
from utils.ai_text_marks import without_marks

_I = re.IGNORECASE
_LEVEL = r"(?:breakout|support|resistance)"
_LEVEL_NOUN = r"(?:levels?|points?|prices?|zones?|areas?|lines?|thresholds?|triggers?)"
_ARTICLES = r"(?:(?:a|an|the|key|prior|recent|major|strong)\s+){0,3}"
# "a Breakout setup" names the setup type, not a level.
_NOT_THE_TYPE = r"\b(?!\s+(?:setups?|trades?|plans?|strateg\w+|types?|patterns?|entry|entries|label)\b)(?!-(?:style|type))"
_MAKES_IT = (r"(?:mark(?:s|ing)?|initiat\w+|anticipat\w+|clear(?:s|ing)?|trigger(?:s|ing)?|represent(?:s|ing)?|confirm(?:s|ing)?"
             r"|signal(?:s|l?ing)?|start(?:s|ing)?|begin(?:s|ning)?|defin(?:es?|ing)|form(?:s|ing)?"
             r"|acts\s+as|serv\w+\s+as|coincid\w+\s+with|aligns?\s+with)")
_NUMBER = r"\d[\d.,]*"
# From the entry or price to the verb. "Entry needs volume that confirms the
# breakout" is about volume; "does not mark support" denies it.
_TO_THE_VERB = (rf"\b(?:entry|levels?|prices?|{_NUMBER})\b(?:(?!\b(?:volume|momentum|rsi)\b)[^,;:]){{0,60}}?"
                r"\b(?<!not\s)(?<!n't\s)(?<!after\s)(?<!before\s)(?<!until\s)(?<!upon\s)(?<!when\s)(?<!for\s)(?<!on\s)(?<!by\s)")
_LEVEL_RE = re.compile(
    rf"\b{_LEVEL}\s+{_LEVEL_NOUN}\b"
    rf"|\b{_LEVEL_NOUN}\s+of\s+{_LEVEL}\b"
    # The 2026-12-31 ruling (BLG-AI-53): the planned price is not a signal or a
    # level that somebody designated.
    rf"|\bbreakout\s+(?:entry|signal|trigger)\s+{_LEVEL_NOUN}\b"
    rf"|\b{_LEVEL}\b(?!\s+(?:setup|plan|strategy|type|pattern)\b)[^,;:]{{0,40}}?\b(?:at|from|above|through)\s+(?:the|a|this|that)\s+(?:designated|identified|specified|key|critical|technical|defined)\s+{_LEVEL_NOUN}\b(?!\s+of\s+risk)"
    r"|\b(?:the|a)\s+breakout\s+(?:move\s+)?(?:to|will|should|would|may|is\s+expected\s+to)\s+(?:initiate|begin|start|occur|happen|trigger|confirm|take\s+place)\b"
    rf"|\b(?:at|above|through|near|from|over|below|on|past)\s+{_ARTICLES}{_LEVEL}{_NOT_THE_TYPE}"
    rf"|\b{_LEVEL}\s+(?:above|through|from|over|past|at)\b"
    r"|\b(?:breaks?|broken?|breaking)\s+out\s+(?:above|over|through|past|from)\b|\bwhere\s+(?:a|the)\s+breakout\b"
    rf"|{_TO_THE_VERB}{_MAKES_IT}\s+{_ARTICLES}{_LEVEL}{_NOT_THE_TYPE}"
    # "planned at $250.0, triggering the breakout signal"
    rf"|\b(?:entry|levels?|prices?|{_NUMBER})\b(?:(?!\b(?:volume|momentum|rsi)\b)[^,;:]){{0,60}},\s+"
    rf"(?:mark|initiat|anticipat|trigger|represent|confirm|signall?|start|beginn|form|clear|defin)ing\s+"
    rf"{_ARTICLES}{_LEVEL}{_NOT_THE_TYPE}"
    rf"|{_TO_THE_VERB}(?:is|as)\s+{_ARTICLES}(?:support|resistance){_NOT_THE_TYPE}"
    # "is a Breakout" and "as a Breakout" name the type; "is the breakout", or
    # a level or price that is one, does not.
    rf"|{_TO_THE_VERB}(?:is|as)\s+the\s+(?:key\s+)?breakout{_NOT_THE_TYPE}"
    rf"|\b(?:levels?|prices?|{_NUMBER})\s+is\s+{_ARTICLES}breakout{_NOT_THE_TYPE}",
    _I)
# "A breakout from a defined level" claims a level nobody gave, whatever else the
# sentence is about. "Exit the breakout trade at the defined level" is the stop.
_CLAIMED_LEVEL_RE = re.compile(
    rf"\b(?:breakout|(?:breaks?|breaking|broken)\s+out)\s+(?:moves?\s+)?(?:from|above|through|over|past|beyond|at|of)\s+"
    r"(?:(?:the|an?|this|that)\s+)?(?:(?:(?:clearly|well)[-\s]+)?(?:designated|identified|specified|specific|established|key"
    r"|critical|technical|important|significant|major|clear|set|price|(?:pre-?)?(?:defined|determined))\s+"
    rf"(?:(?:support|resistance)\s+)?|(?:support|resistance)\s+){_LEVEL_NOUN}\b(?!\s+of\s+risk)", _I)
# "No signal data confirms a breakout above a defined level" claims nothing. "With
# no signal data, the setup follows a breakout from a defined level" still does.
_UNCONFIRMED_RE = re.compile(
    r"(?:\bno\s+(?:signal\s+)?(?:data|signal|information)\s+"
    r"(?:(?:is|was|has\s+been)\s+)?(?:(?:available|given|provided|supplied)\s+)?(?:(?:to|that|which)\s+)?"
    r"(?:confirm|show|support|indicat|suggest|identif|defin)(?:y|ies|es?|s|ing|ying)?"
    r"|(?:\bnot|n't)\s+(?:claim|assume|imply|state|describe|confirm|include)"
    r"|\b(?:unclear|unknown|not\s+known)\s+(?:whether|if)\s+(?:there\s+is|this\s+is))\s+(?:(?:an?|the|any)\s+)?$", _I)
_NOT_CONFIRMED_RE = re.compile(
    r"\s+(?:(?:has|have)\s+not\s+been|(?:is|was|are|were)\s+not|cannot\s+be|can't\s+be|hasn't\s+been|isn't)\s+"
    r"(?:yet\s+)?(?:confirmed|given|claimed|shown|identified|assumed)\b", _I)
_ENTRY_RE = re.compile(r"\b(?:entry|entries|enter(?:s|ed|ing)?|planned\s+price|this\s+(?:level|price))\b", _I)

# "Check volume on the breakout before entry": the entry is only the time.
_WHEN_RE = re.compile(r"\b(?:before|after|prior\s+to|ahead\s+of|upon|until)\s+(?:the\s+|your\s+)?"
                      r"(?:entry|entering)\b(?!\s+(?:at|is|as|price|level|point)\b)", _I)

_BELOW = r"(?:at\s+or\s+below|below|beneath|under|lower\s+than|through|past)"
_FIRMLY = r"(?:(?:decisively|firmly|clearly|back|the\s+(?:day|session|week))\s+){0,2}"
# "below the $235.0 stop"; not "volume is below average".
_BELOW_THE_STOP = rf"{_BELOW}\s+(?:(?:the|its|your|this|that|planned)\s+){{0,2}}(?:[$£]\d[\d.,]*(?:\s+stop)?|stops?|level|it)\b"
_CLOSING_RE = re.compile(
    rf"\b(?<!sits\s)(?<!is\s)(?<!set\s)(?<!placed\s)clos(?:e|es|ed|ing)\s+(?:is\s+)?{_FIRMLY}{_BELOW}\b"
    r"|\bclos(?:e|es|ed|ing)\s+at\s+(?:\S+\s+){1,4}?or\s+(?:lower|below|less|under)\b"
    rf"|\b(?:ends?|ended|ending|finish(?:es|ed|ing)?)\s+(?:the\s+)?(?:day|session|week)\s+{_FIRMLY}{_BELOW}\b"
    rf"|\b(?:finish(?:es|ed|ing)?|settl(?:es?|ed|ing)|ends?|ended)\s+{_FIRMLY}{_BELOW_THE_STOP}"
    rf"|\b{_BELOW_THE_STOP}(?:\s+price)?\s+at\s+the\s+close\b"
    r"|\b(?:on|by)\s+(?:a|the)\s+(?:daily\s+|weekly\s+)?clos(?:e|ing\s+basis)\b"
    rf"|\ba\s+(?:daily\s+|weekly\s+)?close\s+(?:or\s+\w+\s+)?(?:to|at|{_BELOW})\s+(?:(?:the|this|that|its|your)\s+)?(?:(?:[$£]?{_NUMBER}\s+)?stop|level|price|it)\b"
    # "Closure" is also how a position ends: "closure through the stop order".
    rf"|(?<!position\s)(?<!trade\s)\bclosure\s+(?:or\s+\w+\s+|of\s+(?:the\s+)?(?:candle|day|session|week|price)\s+)?"
    rf"{_FIRMLY}(?:to\s+or\s+)?{_BELOW}\b(?!\s+(?:(?:the|a|your|its)\s+)?(?:stop\s+(?:orders?|rules?)|orders?|rules?|brokers?|entry)\b)"
    r"|\bclosure\s+(?:or\s+\w+\s+)?to\s+(?:this|that|the)\s+(?:level|price)\b"
    r"|\bclosure\s+at\s+(?:this|that|the)\s+(?:level|price|stop)\s+(?:would\s+)?invalidat\w+"
    r"|\b(?:daily|weekly)\s+closure\b"
    r"|\b(?:closing[- ]basis|closing\s+prices?|(?:daily|weekly)\s+close)\b", _I)
_STOP_RE = re.compile(r"\bstops?(?:[- ]loss)?\b", _I)
# After a sentence about the stop, "below this level" and "below it" mean the stop.
_THAT_STOP_RE = re.compile(rf"\b(?:this|that)\s+(?:level|price)\b|\b{_BELOW}\s+it\b", _I)
# After a sentence about the entry, "This is the breakout level" means the entry.
_THAT_ENTRY_RE = re.compile(
    rf"\s*(?:this|that|it)\s+(?:(?:price|level|entry)\s+)?(?:also\s+)?(?:is|was|{_MAKES_IT})\s+(?:\w+\s+){{0,3}}?{_LEVEL}\b", _I)
# Only a denial of the phrase itself: "not a breakout level", "no support or
# resistance level", "rather than on a close". "No longer valid if price closes
# below the stop" states the rule.
_DENIED_RE = re.compile(
    r"(?:\b(?:no|not|nor|neither|never|without|rather\s+than|instead\s+of)\b|n't\b)"
    r"(?:\s+(?:an?|the|any|on|at|by|as|for|or|nor|known|clear|given|key|prior|recent|major|strong|daily|weekly"
    r"|support|resistance|breakout|levels?|mark|represent|wait(?:ing)?|depend(?:ing|ent)?|based|triggered|activated))*\s*$"
    # "do not say whether $250.0 is a breakout level", "do not treat it as one"
    r"|(?:\bnot|n't)\s+(?:say|state|show|specify|indicate)\s+(?:whether|if)\b[^,;]{0,40}$"
    r"|(?:\bnot|n't)\s+(?:treat|describe|call|regard)\b[^,;]{0,40}\b(?:as|an?|the)\s+$"
    # "whether hit intraday or on a daily close"
    r"|\bwhether\b[^.;]{0,20}\bintraday\s+or\s+$", _I)
# "Support and resistance levels are not set."
_NOT_GIVEN_RE = re.compile(r"\s+(?:is|are|was|were|has|have)(?:\s+not|n't)\s+(?:been\s+)?"
                           r"(?:set|given|provided|specified|available|known|defined|identified|supplied|stated)\b", _I)


def _price_re(price: Optional[float]):
    """Matches the plan's own price as text: 250, 250.0, 1250 or 1,250.00."""
    if not price:
        return None
    whole, _, cents = f"{float(price):.4f}".rstrip("0").rstrip(".").partition(".")
    whole = f"{int(whole):,}".replace(",", ",?")
    decimals = rf"\.{cents}0*" if cents else r"(?:\.0+)?"
    return re.compile(rf"(?<![\d.,]){whole}{decimals}(?!\d|[.,]\d)")


def _found(pattern, sentence: str) -> bool:
    return any(not _DENIED_RE.search(sentence[:m.start()]) and not _NOT_GIVEN_RE.match(sentence, m.end())
               for m in pattern.finditer(sentence))


def draft_wording_failures(text: Optional[str], entry_price: Optional[float] = None,
                           stop_price: Optional[float] = None) -> list:
    """The failed categories for one drafted section; [] passes.
    entry_level: a sentence about the entry calls it a breakout, support or
    resistance level, or any sentence claims a breakout from a defined level.
    closing_rule: a sentence about the stop makes it depend on a closing price."""
    if not isinstance(text, str) or not text.strip():
        return []
    entry, stop = _price_re(entry_price), _price_re(stop_price)
    failures = set()
    after_entry = after_stop = False
    for sentence in (s.text for s in split_sentences(without_marks(text))):
        names_entry = bool(_ENTRY_RE.search(_WHEN_RE.sub(" ", sentence)) or (entry and entry.search(sentence)))
        if (names_entry or (after_entry and _THAT_ENTRY_RE.match(sentence))) and _found(_LEVEL_RE, sentence):
            failures.add("entry_level")
        if any(not _DENIED_RE.search(sentence[:m.start()]) and not _UNCONFIRMED_RE.search(sentence[:m.start()])
               and not _NOT_CONFIRMED_RE.match(sentence, m.end()) for m in _CLAIMED_LEVEL_RE.finditer(sentence)):
            failures.add("entry_level")
        names_stop = bool(_STOP_RE.search(sentence) or (stop and stop.search(sentence)))
        if (names_stop or (after_stop and _THAT_STOP_RE.search(sentence))) and _found(_CLOSING_RE, sentence):
            failures.add("closing_rule")
        after_entry, after_stop = names_entry and not names_stop, names_stop
    return sorted(failures)
