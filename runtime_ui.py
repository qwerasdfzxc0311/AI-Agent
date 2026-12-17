"""Start the loopback-only Universal Agent dashboard."""
import argparse, webbrowser
from pathlib import Path
from agent.runtime.engine import AgentEngine
from agent.runtime.gateway import ToolGateway
from agent.runtime.dashboard import create_server

def main():
    parser=argparse.ArgumentParser(description="Universal Agent local dashboard")
    parser.add_argument("--workspace",default="./agent_workspace")
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--no-open",action="store_true")
    args=parser.parse_args()
    workspace=Path(args.workspace).expanduser().resolve()
    workspace.mkdir(parents=True,exist_ok=True)
    engine=AgentEngine(workspace,ToolGateway.owner_profile(workspace))
    server,token,_=create_server(engine,port=args.port)
    url=f"http://127.0.0.1:{args.port}/"
    print("Universal Agent dashboard:",url)
    print("Access token stays in the local page session; do not share it.")
    if not args.no_open: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: print("\nStopping dashboard.")
    finally: server.server_close()
    return 0

if __name__=="__main__": raise SystemExit(main())
