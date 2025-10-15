
# DK Construction Barometer (Step 1)

Open, GitHub-ready scaffold for the **Construction Barometer**.  
This step contains the **database schema** and **tiny sample data** so you can run things in GitHub Codespaces (or locally) before hooking up real data.

## What's here
- `sql/schema.sql` — PostgreSQL + PostGIS schema (boundaries, tenders, metrics)
- `data/samples/` — tiny CSVs so you can load demo data
- `.devcontainer/` — Codespaces/VS Code dev container with PostGIS service
- `docker-compose.yaml` — local stack (db + pgadmin)
- `.github/workflows/ci.yml` — checks SQL compiles; prints table list

## Quick start (Codespaces)
1. Click **Code → Create codespace on main**.
2. Wait for the container to build (installs PostGIS, psql).
3. In the terminal, create DB and load schema + samples:
   ```bash
   psql -h localhost -U postgres -d barometer -c 'SELECT version()';
   psql -h localhost -U postgres -d barometer -f sql/schema.sql
   python scripts/load_samples.py
   ```
4. Test a query:
   ```bash
   psql -h localhost -U postgres -d barometer -c "SELECT * FROM v_metrics_latest_kommune WHERE window_label='90d';"
   ```

## Local quick start (Docker)
```bash
docker compose up -d
psql -h localhost -U postgres -d barometer -f sql/schema.sql
python scripts/load_samples.py
```

> Default DB creds are in `.devcontainer/docker-compose.codespaces.yaml` and `docker-compose.yaml` (postgres/postgres).
