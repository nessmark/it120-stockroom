# Stockroom

IT 120 • Individual project • Option 2 • Campus inventory and stock movement ledger

## Start from a fresh copy

Use Docker Desktop with Linux containers or Docker Engine with recent Compose v2.20.2+ or v5. Use a POSIX shell with OpenSSL (macOS, Linux or WSL). Start Docker, open a terminal in this folder and run these commands. The first build requires internet access.

```sh
docker --version
docker compose version
sh setup.sh
docker compose build web
docker compose up -d --wait
docker compose exec -T web python seed.py
docker compose ps
```

Visit http://127.0.0.1:8120/ on the same computer. Seeding is optional and skips a ledger already in use. If the port is occupied, set `export WEB_PORT=8121` before starting and visit that port instead. Keep the generated .env private and available across restarts. On a shared computer use a unique Compose project name via COMPOSE_PROJECT_NAME.

## Try it

Add a USB hub with 5 units and minimum 3. Choose Adjust, issue 2 and check Low stock. Receive 4 and verify 7. Filter by status or search by name. Edit changes the name, category or threshold. To delete, first issue all remaining units, then choose Edit and Delete item. Activity retains the name at the time of each movement. The minimum is inclusive and zero is Out of stock.

## Inspect, stop and resume

```sh
docker compose images
docker compose port web 8000
docker compose logs --tail 10 web
docker inspect --format '{{.State.Status}}' "$(docker compose ps -q web)"
docker inspect --format '{{range .Mounts}}{{.Name}} {{.Destination}}{{end}}' "$(docker compose ps -q db)"
docker compose exec -T db psql -U postgres -c 'SELECT name,quantity FROM items ORDER BY name'
docker compose stop web
docker compose ps -a
docker compose start web
docker compose up -d --wait
docker compose down
docker compose up -d --wait
```

Refresh the page to verify persistence. Down removes the containers and network. The records volume remains. Adding -v deletes this project's volumes and data. Keep the same folder name and credentials for reuse. After code changes run `docker compose up --build -d --wait`. For startup problems check `docker compose logs --tail 40` and verify Docker is running. If the database password changed, restore the original .env for the volume.

## Test in isolation

After setup use a separate Compose project and unused port in a subshell. The test deletes its item but keeps the audit trail.

```sh
(
  export COMPOSE_PROJECT_NAME=stockroomcheck WEB_PORT=8122
  docker compose up --build -d --wait
  docker compose exec -T web python -m unittest -v
  docker compose down
)
```

## Repository pattern

Browser → Flask routes and apply_change in app.py → InventoryRepository in repository.py → PostgreSQL. A request opens one transaction. adjust conditionally updates the balance and inserts the corresponding ledger entry. A failure rolls both back. Templates handle presentation. The project targets a trusted single-user local demo. It lacks user authentication, remote access controls and automated backups. The database uses its initial admin role for this local exercise. Use a restricted database role and add authentication, CSRF tokens, backups and TLS before shared deployment.

See Documentation.pdf and evidence/ for the design diagram, code walkthrough and test results.

## Optional browser regression test

After building the app and running setup.sh, install Playwright in a separate environment with Google Chrome installed. Run from the project root with port 8122 free and the stockroomcheck test stopped.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright
.venv/bin/python tests/browser_workflow.py
```

This script runs Chrome at a 390 × 840 viewport. It creates a separate project with a process-specific name, runs the item workflow, checks the ledger and removes the test containers and test volume in a finally block.
