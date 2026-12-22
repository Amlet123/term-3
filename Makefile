PYTHON ?= python3
SRC ?= programs/copy_array.yaml
BIN ?= result.bin
DUMP ?= result.dump.json
RANGE ?= 10 24

.PHONY: assemble run test lint

assemble:
	$(PYTHON) src/asm.py $(SRC) $(BIN) --test

run: assemble
	$(PYTHON) src/vm.py $(BIN) $(DUMP) --range $(RANGE)

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

lint:
	$(PYTHON) -m flake8 --max-line-length=80 src tests
