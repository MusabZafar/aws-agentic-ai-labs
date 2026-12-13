import pytest

from labkit.evidence import Answer, Citation


def test_page(lab, demo):
    answer = lab.answer(demo, lab.SAMPLE, "How long are backups retained?")
    assert answer.citations[0].source == "page 2, passage 1"
    assert "35 days" in answer.answer


def test_answer_beats_matching_heading(lab, demo):
    answer = lab.answer(demo, lab.SAMPLE, "Who approves access requests?")
    assert answer.answer.startswith("Team leads approve")
    assert answer.citations[0].source == "page 1, passage 1"


def test_abstain(lab, demo):
    assert not lab.answer(demo, lab.SAMPLE, "Restaurant menu?").citations


@pytest.mark.parametrize("source", ["page 9", "page 2, passage 1"])
def test_forged_citation(lab, demo, source):
    demo.structured = lambda *_: Answer(
        answer="wrong", citations=[Citation(source=source, quote="100 days")]
    )
    with pytest.raises(ValueError, match="Citation"):
        lab.answer(demo, lab.SAMPLE, "backups")
