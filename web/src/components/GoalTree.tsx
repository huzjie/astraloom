import { Goal } from "../api";

const STATUS_ICON: Record<string, string> = {
  completed: "✅",
  in_progress: "🔄",
  blocked: "⛔",
  failed: "❌",
  pending: "⏳",
  review: "👀",
};

function Node({ goal, depth }: { goal: Goal; depth: number }) {
  return (
    <div className="goal-node" style={{ marginLeft: depth * 16 }}>
      <div className="goal-line">
        <span>{STATUS_ICON[goal.status] ?? "⏳"}</span>
        <span className="goal-title">{goal.title}</span>
        <span className="goal-progress">{(goal.progress * 100).toFixed(0)}%</span>
      </div>
      {goal.children.map((c) => (
        <Node key={c.goal_id} goal={c} depth={depth + 1} />
      ))}
    </div>
  );
}

export default function GoalTree({ goals }: { goals: Goal[] }) {
  if (goals.length === 0)
    return <div className="empty">暂无目标，输入一个长期目标开始协作。</div>;
  return (
    <div className="goal-tree">
      {goals.map((g) => (
        <Node key={g.goal_id} goal={g} depth={0} />
      ))}
    </div>
  );
}
