"""进度追踪测试。"""
from astraloom.goals.goal import GoalTree
from astraloom.progress.tracker import ProgressTracker
from astraloom.schema import Goal, GoalStatus, new_id


def test_progress():
    tree = GoalTree()
    g = Goal(goal_id=new_id("goal"), title="目标")
    tree.add_root(g)
    tracker = ProgressTracker(tree)
    tracker.set_progress(g.goal_id, 0.5)
    assert tracker.overall_progress() == 0.5
