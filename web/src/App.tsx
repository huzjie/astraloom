import { useCallback, useEffect, useState } from "react";
import { api, Goal, AgentInfo, Summary } from "./api";
import GoalTree from "./components/GoalTree";
import AgentPanel from "./components/AgentPanel";
import SummaryCards from "./components/SummaryCards";

export default function App() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [goals, setGoals] = useState<Goal[]>([]);
  const [agents, setAgents] = useState<AgentInfo[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    const [s, g, a] = await Promise.all([api.summary(), api.goals(), api.agents()]);
    setSummary(s);
    setGoals(g);
    setAgents(a);
  }, []);

  useEffect(() => {
    refresh().catch(console.error);
  }, [refresh]);

  async function createAndRun() {
    if (!title.trim()) return;
    setBusy(true);
    try {
      const goal = await api.createGoal(title, description, "normal");
      await api.runGoal(goal.goal_id);
      await refresh();
      setTitle("");
      setDescription("");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>astraloom</h1>
        <span className="subtitle">长时程多智能体协作平台</span>
      </header>

      <SummaryCards summary={summary} />

      <div className="composer">
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="输入一个长期目标，例如：为团队搭建一套智能运维平台"
        />
        <input
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="目标描述（可选）"
        />
        <button onClick={createAndRun} disabled={busy}>
          {busy ? "执行中…" : "创建并执行"}
        </button>
      </div>

      <div className="columns">
        <div className="panel">
          <h2>目标树</h2>
          <GoalTree goals={goals} />
        </div>
        <div className="panel">
          <h2>协作团队</h2>
          <AgentPanel agents={agents} />
        </div>
      </div>
    </div>
  );
}
