PYTHONPATH := src
AS_OF_DATE := 2026-12-10

.PHONY: all generate analyze test

all: generate analyze test

generate:
	PYTHONPATH=$(PYTHONPATH) python scripts/generate_data.py --claims 5000 --seed 42 --as-of-date $(AS_OF_DATE)

analyze:
	PYTHONPATH=$(PYTHONPATH) python scripts/analyze.py --input data/claims.csv --as-of-date $(AS_OF_DATE)

test:
	PYTHONPATH=$(PYTHONPATH) python -m unittest discover -s tests -v
