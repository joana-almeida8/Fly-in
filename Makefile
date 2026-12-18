UV = uv
RM = rm -rf

MYPY_FLAGS = --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

.PHONY: install run debug clean lint lint-strict destroy

install:
	@echo "Creating virtual environment and installing dependencies..."
	@$(UV) sync

run:
	@$(UV) run python fly_in.py

debug:
	@$(UV) run python -m pdb fly_in.py

clean:
	@echo "Cleaning cache files..."
	@$(RM) pycache src/pycache src/*/pycache .mypy_cache
	@$(RM) .ruff_cache

lint:
	@echo "=== Running Linters ==="
	@$(UV) run flake8 fly_in.py src/
	@$(UV) run mypy fly_in.py src/ $(MYPY_FLAGS)

lint-strict:
	@echo "=== Running Strict Linters ==="
	@$(UV) run flake8 fly_in.py src/
	@$(UV) run mypy --strict fly_in.py src/

lint-fix:
	@echo "=== Running Linters with Auto-Fix ==="
	@$(UV) run autoflake --in-place --remove-unused-variables --remove-all-unused-imports fly_in.py src/
	@$(UV) run isort fly_in.py src/
	@$(UV) run black fly_in.py src/