import { AgentInfo } from "../api";

export default function AgentPanel({ agents }: { agents: AgentInfo[] }) {
  if (agents.length === 0) return <div className="empty">暂无智能体。</div>;
  return (
    <div className="agent-list">
      {agents.map((a) => (
        <div key={a.agent_id} className="agent-row">
          <span className="agent-name">{a.name}</span>
          <span className="badge">{a.role}</span>
          <span className="badge">{a.provider}</span>
          <span className="agent-state">{a.state}</span>
        </div>
      ))}
    </div>
  );
}
