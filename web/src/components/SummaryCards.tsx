import { Summary } from "../api";

export default function SummaryCards({ summary }: { summary: Summary | null }) {
  if (!summary) return <div className="cards">加载中…</div>;
  return (
    <div className="cards">
      <div className="card">
        <div className="card-value">{(summary.overall_progress * 100).toFixed(0)}%</div>
        <div className="card-label">总体进度</div>
      </div>
      <div className="card">
        <div className="card-value">{summary.total_goals}</div>
        <div className="card-label">目标总数</div>
      </div>
      <div className="card">
        <div className="card-value">{summary.blocked.length}</div>
        <div className="card-label">阻塞目标</div>
      </div>
      <div className="card">
        <div className="card-value">{Object.keys(summary.status_counts).length}</div>
        <div className="card-label">状态种类</div>
      </div>
    </div>
  );
}
