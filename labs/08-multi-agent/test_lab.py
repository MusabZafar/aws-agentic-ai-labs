def test_veto(lab, demo):
    result = lab.coordinate(demo, "rollback tested")
    assert result["decision"] == "hold"
    assert result["reviews"]["support"]["verdict"] == "hold"


def test_consensus(lab, demo):
    assert lab.coordinate(demo, "rollback tested, support staffed")["decision"] == "ready"
