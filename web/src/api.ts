export interface Goal {
  goal_id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  progress: number;
  children: Goal[];
}

export interface AgentInfo {
  agent_id: string;
  name: string;
  role: string;
  provider: string;
  state: string;
}

export interface Summary {
  overall_progress: number;
  status_counts: Record<string, number>;
  blocked: string[];
  total_goals: number;
}

const BASE = "/api/v1";

async function get<T>(path: string): Promise<T> {
  const resp = await fetch(BASE + path);
  if (!resp.ok) throw new Error(resp.statusText);
  return resp.json();
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const resp = await fetch(BASE + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!resp.ok) throw new Error(resp.statusText);
  return resp.json();
}

export const api = {
  summary: () => get<Summary>("/summary"),
  goals: () => get<{ goals: Goal[] }>("/goals").then((r) => r.goals),
  agents: () => get<{ agents: AgentInfo[] }>("/agents").then((r) => r.agents),
  createGoal: (title: string, description: string, priority: string) =>
    post<Goal>("/goals", { title, description, priority }),
  runGoal: (goalId: string) => post<unknown>(`/goals/${goalId}/run`),
  searchMemory: (q: string) =>
    get<{ results: unknown[] }>(`/memory/search?q=${encodeURIComponent(q)}`).then((r) => r.results),
  report: async () => (await fetch(BASE + "/report")).text(),
};
