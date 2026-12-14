import pytest


@pytest.mark.parametrize(
    ("question", "queue"), [("duplicate charge", "billing"), ("app crash", "technical")]
)
def test_routes(lab, demo, question, queue):
    graph = lab.workflow(demo)
    events = list(graph.stream({"request": question}, stream_mode="updates"))
    assert [next(iter(e)) for e in events] == ["classify", queue]
    assert events[-1][queue]["reply"]
