PYTHON ?= python3

.PHONY: check package
check:
	$(PYTHON) -IB evals/harness.py verify
	$(PYTHON) -IB evals/harness.py selftest
	$(PYTHON) -IB -m unittest discover -s tests -v

# Verify a clean, pinned revision before publishing into dist/<commit>.
package:
	$(PYTHON) -IB tools/package_skill.py
