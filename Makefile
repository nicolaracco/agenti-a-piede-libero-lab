DC = docker compose
RUN = $(DC) exec -T producer python
.PHONY: up down reset seed status logs worker-stop worker-start redis-cli psql

up:
	$(DC) up -d --wait --build
down:
	$(DC) down -v
reset: down
	$(MAKE) up
seed: worker-stop
	$(RUN) scripts/seed.py
	$(MAKE) worker-start
status:
	$(RUN) scripts/status.py
logs:
	$(DC) logs --tail=15 worker
worker-stop:
	$(DC) stop worker
worker-start:
	$(DC) start worker
redis-cli:
	$(DC) exec redis redis-cli
psql:
	$(DC) exec postgres psql -U lab

ID ?= order-123
export ID
.PHONY: send retry
send retry:
	$(DC) exec -T -e ID producer python scripts/send.py

.PHONY: verify verify-incident
verify: worker-stop
	$(RUN) - prepare < tests/check_lab.py || { $(MAKE) worker-start; exit 1; }
	$(MAKE) worker-start
	$(RUN) - experiments < tests/check_lab.py
verify-incident:
	$(RUN) - incident < tests/check_lab.py
	$(DC) logs worker | grep -m1 'claim_failed: OOM'
