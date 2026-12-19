PYTHON ?= python3

.PHONY: run start stop status test test-core test-all demo check workbench test-workbench wiki

run:
	python3 server.py

start:
	sh deploy/start.sh

stop:
	sh deploy/stop.sh

status:
	sh deploy/status.sh

test:
	python3 tests/test_model_cafe.py

demo:
	python3 examples/demo_swarm.py

check:
	$(PYTHON) -m compileall -q platform tools workbench.py server.py workflow.py examples/demo_swarm.py tests
	$(PYTHON) -m py_compile mc

test-core:
	$(PYTHON) tests/test_gitops.py
	$(PYTHON) tests/test_events.py
	$(PYTHON) tests/test_flowpkg.py
	$(PYTHON) tests/test_m3_flow.py
	$(PYTHON) tests/test_m3_state.py
	$(PYTHON) tests/test_m3_artifacts.py
	$(PYTHON) tests/test_m4_wiring.py
	$(PYTHON) tests/test_m4_gate_outbox.py
	$(PYTHON) tests/test_maintenance.py

workbench:
	python3 workbench.py

test-workbench:
	python3 tests/test_workbench.py

test-all:
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'

wiki:
	$(PYTHON) tools/wiki_gen.py
