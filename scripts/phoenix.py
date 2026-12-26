"""One helper for every OS: python scripts/phoenix.py [setup|check|backend|reset]"""
import os, re, secrets, shutil, subprocess, sys, venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT / ".env"
BIN = ROOT / ".venv" / ("Scripts" if os.name == "nt" else "bin")
PY = BIN / ("python.exe" if os.name == "nt" else "python")

def load():
    env = dict(os.environ)
    for line in ENV.read_text().splitlines():
        if line.strip() and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if v.strip():
                env[k.strip()] = v.strip().strip("\"'")
    env["PATH"] = f"{BIN}{os.pathsep}{env['PATH']}"  # so the backend finds semgrep
    return env

def put(key, value):
    text = ENV.read_text()
    text, n = re.subn(rf"^{key}=.*$", lambda _: f"{key}={value}", text, flags=re.M)
    ENV.write_text(text if n else f"{text}\n{key}={value}\n")

def run(*cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)

def setup():
    if not shutil.which("docker"):
        sys.exit("Install and start Docker first.")
    if not PY.exists():
        venv.create(ROOT / ".venv", with_pip=True)
    run(PY, "-m", "pip", "install", "-q", "-r", ROOT / "backend/requirements.txt")
    if not ENV.exists():
        shutil.copy(ROOT / ".env.example", ENV)
    for key in ("PHOENIX_JWT_SECRET", "PHOENIX_ADMIN_KEY"):
        if not load().get(key):
            put(key, secrets.token_hex(32))
    token = run(PY, "main.py", "token", cwd=ROOT / "backend", env=load(), capture_output=True, text=True)
    put("PHOENIX_AGENT_TOKEN", token.stdout.strip())  # fresh 7-day token
    run("docker", "build", "-t", "phoenix-sandbox", ROOT / "docker/test-environment")
    print("Setup done. Put OPENAI_API_KEY in .env, then run: python scripts/phoenix.py check")

def check():
    """Proves the OpenAI key and the sandbox work before a demo."""
    code = "import os; from openai import OpenAI; OpenAI().models.retrieve(os.getenv('OPENAI_MODEL','gpt-4o-mini'))"
    run(PY, "-c", code, env=load())
    print("OpenAI: OK")
    run("docker", "run", "--rm", "--network", "none", "phoenix-sandbox", "node", "-e",
        "require('/opt/node_modules/better-sqlite3'); console.log('Sandbox: OK')")

def backend():
    run(PY, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", cwd=ROOT / "backend", env=load())

def reset():
    shutil.copy(ROOT / "scripts/auth.vulnerable.mjs", ROOT / "demo-app/lib/auth.mjs")
    print("Vulnerable login restored.")

commands = {"setup": setup, "check": check, "backend": backend, "reset": reset}
if len(sys.argv) != 2 or sys.argv[1] not in commands:
    sys.exit(__doc__)
commands[sys.argv[1]]()
