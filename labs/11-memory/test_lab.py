import pytest


def test_separate_users_and_forget(lab, demo, tmp_path):
    path = tmp_path / "mem.sqlite"
    db = lab.connect(path)
    lab.chat(db, demo, "a", "hi", "brief answers")
    db.close()
    db = lab.connect(path)
    assert "brief answers" not in lab.chat(db, demo, "b", "hi")["answer"]
    assert "brief answers" in lab.chat(db, demo, "a", "recall")["answer"]
    lab.forget(db, "a")
    assert lab.chat(db, demo, "a", "hi")["prior_turns_used"] == 0
    assert lab.chat(db, demo, "b", "hi")["prior_turns_used"] == 1
    db.close()


def test_budget(lab, demo, tmp_path):
    db = lab.connect(tmp_path / "db")
    lab.chat(db, demo, "a", "large " * 90)
    assert lab.chat(db, demo, "a", "question", budget=40)["prior_turns_used"] == 0
    with pytest.raises(ValueError, match="budget"):
        lab.chat(db, demo, "a", "question", budget=1)
    db.close()
