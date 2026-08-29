# -*- coding: utf-8 -*-
"""astraloom 命令行工具。"""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .config import load_config
from .orchestrator import Orchestrator
from .providers import available


def cmd_doctor(args):
    orch = Orchestrator(load_config(args.config))
    print(f"astraloom {__version__} 自检通过")
    print(f"  Providers 可用：{available()}")
    print(f"  默认 Provider：{orch.default_provider}")
    print(f"  存储后端：{orch.cfg['memory']['backend']}")
    print(f"  协作拓扑：{orch.topology.name}")
    orch.close()
    return 0


def cmd_run(args):
    orch = Orchestrator(load_config(args.config))
    orch.add_default_team()
    goal = orch.create_goal(args.goal, args.description or "")
    print(f"已创建目标：{goal.goal_id}  {goal.title}")
    result = orch.run_goal(goal)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(orch.report())
    orch.close()
    return 0


def cmd_resume(args):
    orch = Orchestrator(load_config(args.config))
    state = orch.resume(args.goal_id)
    if state is None:
        print("未找到检查点")
        return 1
    print(json.dumps(state, ensure_ascii=False, indent=2))
    orch.close()
    return 0


def cmd_goals(args):
    orch = Orchestrator(load_config(args.config))
    for g in orch.tree.all_goals():
        print(f"  {g.goal_id}  [{g.status.value}]  {g.title}")
    orch.close()
    return 0


def cmd_agents(args):
    orch = Orchestrator(load_config(args.config))
    orch.add_default_team()
    for a in orch.registry.list():
        print(f"  {a['name']}  role={a['role']}  provider={a['provider']}")
    orch.close()
    return 0


def cmd_memory(args):
    orch = Orchestrator(load_config(args.config))
    for e in orch.semantic.keyword_search(args.query):
        print(f"  [{e.get('memory_type')}] {e.get('content', '')[:120]}")
    orch.close()
    return 0


def cmd_serve(args):
    orch = Orchestrator(load_config(args.config))
    orch.add_default_team()
    host = args.host or orch.cfg.get("server", {}).get("host", "0.0.0.0")
    port = args.port or orch.cfg.get("server", {}).get("port", 8000)
    print(f"astraloom 控制面启动于 http://{host}:{port}")
    try:
        from .api import create_app
        import uvicorn
        uvicorn.run(create_app(orch), host=host, port=port, log_level="info")
    except ImportError:
        from .api import StdlibServer
        StdlibServer(orch, host=host, port=port).serve_forever()
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="astraloom", description="长时程多智能体协作平台")
    p.add_argument("--config", default=None, help="JSON 配置文件路径")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("doctor", help="自检")
    sp_run = sub.add_parser("run", help="创建并执行一个长期目标")
    sp_run.add_argument("goal", help="目标标题")
    sp_run.add_argument("--description", default="", help="目标描述")
    sp_resume = sub.add_parser("resume", help="从检查点恢复")
    sp_resume.add_argument("goal_id", help="目标 ID")
    sub.add_parser("goals", help="列出目标")
    sub.add_parser("agents", help="列出智能体")
    sp_mem = sub.add_parser("memory", help="搜索记忆")
    sp_mem.add_argument("query", help="关键词")
    sp_serve = sub.add_parser("serve", help="启动控制面")
    sp_serve.add_argument("--host", default=None)
    sp_serve.add_argument("--port", type=int, default=None)

    args = p.parse_args(argv)
    handlers = {"doctor": cmd_doctor, "run": cmd_run, "resume": cmd_resume,
                "goals": cmd_goals, "agents": cmd_agents, "memory": cmd_memory,
                "serve": cmd_serve}
    if args.cmd not in handlers:
        p.print_help()
        return 0
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
