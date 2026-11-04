up:
	docker compose up --build

test:
	python -m unittest discover -s backend/tests/unit -v

.PHONY: up test
