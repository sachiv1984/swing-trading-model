"""ST-83 to ST-86 (BLG-GOV-379, 380, 381, 383, EPIC-08, v9.21): a prompt split into a
core and an appendix keeps every moved section reachable from the core.
"""
import re
from pathlib import Path

import pytest

SYSTEM = Path(__file__).resolve().parent.parent / "claude" / "system"
PAIRS = [(SYSTEM / p.name.replace("_appendix", ""), p) for p in sorted(SYSTEM.glob("*_appendix.md"))]
HEADING = re.compile(r"^#{2,4} (?:STEPS? |§)?(-?\d+(?:\.[0-9][0-9A-Za-z]*)*)\b", re.M)
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
# Split at v9.28 by its own story: the core points to its STEP 9-12 as one range, not to each sub-step.
RANGE_POINTER = {"roadmap_prompt.md"}


def read(path):
    return path.read_text(encoding="utf-8")


def test_the_split_prompts_are_found():
    assert {core.name for core, _ in PAIRS} >= {"execution_prompt.md", "roadmap_prompt.md"}


@pytest.mark.parametrize("core, appendix", PAIRS, ids=lambda p: p.name)
def test_the_core_exists_and_names_its_appendix(core, appendix):
    assert appendix.name in read(core)
    assert core.name in read(appendix)


@pytest.mark.parametrize("core, appendix", PAIRS, ids=lambda p: p.name)
def test_every_appendix_section_is_pointed_to_by_number(core, appendix):
    if core.name in RANGE_POINTER:
        pytest.skip("points to a range of steps")
    text = read(core)
    numbers = set(HEADING.findall(FENCE.sub("", read(appendix))))
    assert numbers, "no numbered section found"
    missing = sorted(n for n in numbers if not re.search(r"(?<![\d.-])" + re.escape(n) + r"(?![\dA-Za-z]|\.\d)", text))
    assert not missing, f"{core.name} never mentions: {missing}"


@pytest.mark.parametrize("core, appendix", PAIRS, ids=lambda p: p.name)
def test_every_appendix_b_citation_has_a_section(core, appendix):
    cited = set(re.findall(r"Appendix B §(-?\d+(?:\.[0-9][0-9A-Za-z]*)*)", read(core)))
    assert cited <= set(HEADING.findall(read(appendix)))
