import http.client
import json
import os
import signal
import subprocess
import sys
import time
import urllib.parse

CONFIG = json.load(open("mcp.json"))
SERVERS = CONFIG["mcpServers"]

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://gateway:4444")
ADMIN_BEARER = os.environ["MCPGATEWAY_BEARER_TOKEN"]  # supply via env
BRIDGE_MOD = "mcpgateway.translate"  # from Context Forge package

# Store process info for better monitoring
process_info = []

procs = []
registrations = []


def register_sse(name, sse_url):
    data = json.dumps({"name": name, "url": sse_url}).encode()
    u = urllib.parse.urlparse(GATEWAY_URL)
    conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=30)
    try:
        conn.request(
            "POST",
            "/gateways",
            body=data,
            headers={
                "Authorization": f"Bearer {ADMIN_BEARER}",
                "Content-Type": "application/json",
            },
        )
        resp = conn.getresponse()
        body = resp.read().decode()
        if resp.status == 409:
            print(f"[register] {name} SKIPPED (already exists): {body}", flush=True)
        elif resp.status >= 300:
            print(f"[register] {name} FAILED {resp.status}: {body}", flush=True)
        else:
            print(f"[register] {name} OK: {body}", flush=True)
    except Exception as e:
        print(f"[register] {name} ERROR: {e}", flush=True)
    finally:
        conn.close()


def spawn_stdio_bridge(name, cmd, port, env_vars=None):
    # Each stdio MCP is bridged to SSE & Streamable HTTP on its own port
    bridge_cmd = [
        "python",
        "-m",
        BRIDGE_MOD,
        "--stdio",
        f'"{cmd}"',
        "--expose-sse",
        "--expose-streamable-http",
        f"--port {str(port)}",
        "--host 0.0.0.0",
    ]
    print(f"[spawn] {name} :: {bridge_cmd}", flush=True)

    # Prepare environment variables
    env = os.environ.copy()
    if env_vars:
        env.update(env_vars)
        print(f"[spawn] {name} :: env vars: {list(env_vars.keys())}", flush=True)

    p = subprocess.Popen(
        " ".join(bridge_cmd), shell=True, preexec_fn=os.setsid, env=env
    )
    procs.append(p)
    process_info.append({"name": name, "cmd": cmd, "port": port, "pid": p.pid})
    # naïve warmup wait; in production, poll /healthz instead
    time.sleep(2)
    sse_url = f"http://mcp-bridges:{port}/sse"
    registrations.append((name, sse_url))


def shutdown(*_):
    print("[shutdown] stopping children...", flush=True)
    for p in procs:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGTERM)
        except Exception:
            pass
    sys.exit(0)


signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

# 1) spawn bridges for stdio
port = 9000
for s in SERVERS:
    if s["transport"] == "stdio":
        # Use port from config if specified, otherwise use auto-incrementing port
        server_port = s.get("port", port)
        env_vars = s.get("env", None)
        spawn_stdio_bridge(s["name"], s["command"], server_port, env_vars)
        port += 1
    elif s["transport"] == "sse":
        registrations.append((s["name"], s["url"]))
    else:
        print(f"[skip] {s['name']} unknown transport {s['transport']}")

# 2) register everything in the Gateway
for name, url in registrations:
    register_sse(name, url)

# 3) stay alive; monitor processes and log failures
try:
    while True:
        time.sleep(5)
        for i, p in enumerate(list(procs)):
            if p.poll() is not None:
                info = (
                    process_info[i]
                    if i < len(process_info)
                    else {"name": f"unknown-{i}", "cmd": "unknown"}
                )
                print(
                    f"[error] Process '{info['name']}' (PID {info.get('pid', 'unknown')}) exited with code {p.returncode}",
                    flush=True,
                )
                print(f"[error] Command was: {info.get('cmd', 'unknown')}", flush=True)
                # Optional: Add respawn logic here if needed
except KeyboardInterrupt:
    shutdown()
