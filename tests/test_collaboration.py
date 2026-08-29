"""协作协议测试。"""
from astraloom.collaboration.consensus import ConsensusEngine
from astraloom.collaboration.handoff import HandoffManager
from astraloom.collaboration.reviewer import Reviewer


def test_consensus():
    c = ConsensusEngine(threshold=0.6)
    r = c.consensus(["A", "A", "A", "B"])
    assert r["winner"].lower() == "a"
    assert r["consensus"] is True


def test_handoff():
    h = HandoffManager()
    h.handoff("t1", "a", "b", "context")
    assert len(h.pending_for("b")) == 1
    h.accept("t1", "b")
    assert len(h.pending_for("b")) == 0


def test_reviewer():
    r = Reviewer()
    res = r.review("这是一段干净的产出内容")
    assert res["score"] > 5
