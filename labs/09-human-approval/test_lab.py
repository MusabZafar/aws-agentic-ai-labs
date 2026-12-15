import pytest


@pytest.mark.parametrize("action", ["approve", "reject"])
def test_resume_only_once(lab, demo, tmp_path, action):
    path = tmp_path / "queue.sqlite"
    db = lab.connect(path)
    request = lab.propose(db, demo, "test")
    assert request["status"] == "pending"
    assert not db.execute("SELECT * FROM outbox").fetchall()
    db.close()
    db = lab.connect(path)
    lab.decide(db, request["id"], action)
    with pytest.raises(ValueError):
        lab.decide(db, request["id"], "approve")
    contents = [r[0] for r in db.execute("SELECT body FROM outbox")]
    assert contents == ([request["draft"]] if action == "approve" else [])
    db.close()
