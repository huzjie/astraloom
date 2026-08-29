"""智能体测试。"""
from astraloom.agents.agent import Agent
from astraloom.schema import Task, new_id


def test_agent_run():
    a = Agent(name="executor", role="executor", provider="mock")
    task = Task(task_id=new_id("task"), goal_id="g1", role="executor", instruction="总结一下")
    result = a.run(task)
    assert result
