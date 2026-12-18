"""Start the loopback-only Universal Agent dashboard."""
from __future__ import annotations

import argparse
from pathlib import Path

from agent.runtime.engine import AgentEngine
from agent.runtime.gateway import ToolGateway
from agent.runtime.dashboard import create_server


def main() -> int:
    parser = argparse.ArgumentParser(description="Universal Agent local dashboard")
    parser.add_argument("--workspace", default="./agent_workspace")
    parser.add_argument("--host", default="127.0.0.1", choices=["127.0.0.1", "localhost", "::1"])
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    workspace = Path(args.workspace).expanduser().resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    gateway = ToolGateway.owner_profile(workspace)
    engine = AgentEngine(workspace, gateway)
    server, token, _manager = create_server(engine, host=args.host, port=args.port)
    print("Universal Agent dashboard:", f"http://{args.host}:{args.port}/")
    print("Access token:", token)
    print("Only bind to loopback. Keep this token private.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping dashboard.")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
