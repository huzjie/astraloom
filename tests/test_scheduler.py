"""调度器测试。"""
from astraloom.scheduler.queue import PersistentQueue
from astraloom.scheduler.retry import Retryable, RetryPolicy
from astraloom.schema import Task, new_id


def test_queue_roundtrip(tmp_path):
    q = PersistentQueue(str(tmp_path / "q.db"))
    t = Task(task_id=new_id("task"), goal_id="g1", role="executor", instruction="x")
    q.push(t)
    got = q.pop()
    assert got.task_id == t.task_id
    q.complete(t.task_id)
    q.close()


def test_retry():
    r = Retryable(RetryPolicy(max_retries=2, base_delay=0.01))
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 2:
            raise ValueError("boom")
        return "ok"

    assert r.call(flaky) == "ok"
    assert calls["n"] == 2
