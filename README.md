# Phoenix: Detect. Investigate. Repair.
**`demo-app` is deliberately vulnerable. Run it locally only.**

## Run the full demo
Needs Docker (running) and Python 3.11+. Run from the repo root.

    python scripts/phoenix.py setup     # venv, secrets, agent token, sandbox image
    # add OPENAI_API_KEY to .env
    python scripts/phoenix.py check     # OpenAI key and sandbox
    python scripts/phoenix.py backend   # terminal 1
    docker compose up                   # terminal 2

The backend listens on all interfaces so containers can reach it: use a trusted network.

## Judge script
1. Open http://localhost:3001 and enter `PHOENIX_ADMIN_KEY`.
2. At http://localhost:3000, sign in with username `' OR 1=1 --` and any password. You are in as admin.
3. Watch Incidents, Vulnerabilities, then Repairs.
4. Click **Approve patch**, then repeat the attack: it now fails.

Reset between runs: `python scripts/phoenix.py reset`.

## Demo store
Store: http://localhost:3000. Admin: http://localhost:3000/admin.
Fake accounts: `admin` and `alice`, password = `DEMO_PASSWORD` (set in `.env`).
Delete `demo-app/store.db` to reseed.

Flow: sign in to /admin, check "PHOENIX: connected", run **SQL injection test input**, open the PHOENIX
dashboard, compare original and patched code, approve, press **Re-run tests**, then run the scenario again.

Planted flaw: SQL injection in `lib/auth.mjs`. Customer login also has no rate limit (detected, not repaired).

## Limits
One rule set, one function-level repair, polling instead of websockets, a single shared admin key.
# Phoenix
