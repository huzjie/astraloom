"""编排器端到端测试。"""
from astraloom.orchestrator import Orchestrator


def test_end_to_end(tmp_path):
    orch = Orchestrator({
        "memory": {"backend": "memory"},
        "scheduler": {"queue_dir": str(tmp_path / "queue")},
        "providers": {"default": "mock"},
    })
    orch.add_default_team()
    goal = orch.create_goal("研究并实现智能监控系统")
    result = orch.run_goal(goal)
    assert result["status"] == "completed"
    assert orch.summary()["total_goals"] > 0
    orch.close()
