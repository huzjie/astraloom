export interface Goal {
  goal_id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  progress: number;
  children: Goal[];
}

export interface Summary {
  overall_progress: number;
  status_counts: Record<string, number>;
  blocked: string[];
  total_goals: number;
}

export interface AgentInfo {
  agent_id: string;
  name: string;
  role: string;
  provider: string;
  state: string;
}
