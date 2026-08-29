import { AgentInfo, Goal, Summary } from "./types";

export class AstraloomClient {
  constructor(private baseUrl: string = "http://localhost:8000") {}

  private async request<T>(path: string, init?: RequestInit): Promise<T> {
    const resp = await fetch(this.baseUrl + path, {
      headers: { "Content-Type": "application/json" },
      ...init,
    });
    if (!resp.ok) throw new Error(`astraloom error ${resp.status}: ${resp.statusText}`);
    return resp.json();
  }

  health(): Promise<{ status: string; version: string }> {
    return this.request("/healthz");
  }

  summary(): Promise<Summary> {
    return this.request("/api/v1/summary");
  }

  goals(): Promise<Goal[]> {
    return this.request<{ goals: Goal[] }>("/api/v1/goals").then((r) => r.goals);
  }

  agents(): Promise<AgentInfo[]> {
    return this.request<{ agents: AgentInfo[] }>("/api/v1/agents").then((r) => r.agents);
  }

  createGoal(title: string, description = "", priority = "normal"): Promise<Goal> {
    return this.request("/api/v1/goals", {
      method: "POST",
      body: JSON.stringify({ title, description, priority }),
    });
  }

  runGoal(goalId: string): Promise<unknown> {
    return this.request(`/api/v1/goals/${goalId}/run`, { method: "POST" });
  }
}
