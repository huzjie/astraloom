"""目标树与分解测试。"""
from astraloom.goals.goal import GoalTree, GoalBuilder
from astraloom.goals.decomposer import GoalDecomposer
from astraloom.schema import GoalStatus


def test_tree_build():
    b = GoalBuilder()
    root = b.root("搭建智能运维平台")
    b.sub(root.goal_id, "设计监控模块")
    tree = b.build()
    assert len(tree.all_goals()) == 2


def test_decompose():
    d = GoalDecomposer()
    from astraloom.schema import Goal, new_id
    g = Goal(goal_id=new_id("goal"), title="研究并实现智能监控系统")
    d.decompose(g)
    assert len(g.children) > 0
