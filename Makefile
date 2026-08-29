.PHONY: doctor run serve build docker test clean

doctor:
	python -m astraloom doctor

run:
	python -m astraloom run "$(GOAL)"

serve:
	python -m astraloom serve --host 0.0.0.0 --port 8000

build:
	python -m compileall astraloom

docker:
	docker build -t huzjie/astraloom:latest .

test:
	python -m pytest tests -q

clean:
	find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name '*.pyc' -delete 2>/dev/null || true
