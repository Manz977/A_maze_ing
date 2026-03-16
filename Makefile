.PHONY: venv install run debug clean lint lint-strict build installation_check

# Define environment variables
VENV = .venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip
SYSTEM_PYTHON = /usr/bin/python3.10

# Create the virtual environment
venv: $(VENV)/bin/activate

$(VENV)/bin/activate:
	$(SYSTEM_PYTHON) -m venv $(VENV)

# Install requirements AND the build module into the virtual environment
install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt || true
	$(PIP) install build

# Create the distribution (generates the dist/ and build/ folders)
build: install
	$(PYTHON) -m build

# Run using the isolated Python in the virtual environment
run: venv
	$(PYTHON) a_maze_ing.py config.txt

# Debug using the isolated Python
debug: venv
	$(PYTHON) -m pdb a_maze_ing.py config.txt

# Clean up all generated files, including the virtual environment and dist folders
clean:
	rm -rf __pycache__
	rm -rf .mypy_cache
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +

# Helper to ensure the virtual environment exists before linting
installation_check:
	@test -d $(VENV) || (echo "Virtual environment not found. Run 'make install' first." && exit 1)

lint: installation_check
	@$(PYTHON) -m flake8 --exclude .venv,venv,env .
	@$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

lint-strict: installation_check
	@$(PYTHON) -m flake8 --exclude .venv,venv,env .
	@$(PYTHON) -m mypy . --strict
