.PHONY: help populate fetch qa build validate all clean

help:
	@echo "Sept-2019 repo-crisis state pack (Phases 0-2 only; see inputs/SCOPE_AMENDMENTS.md)"
	@echo ""
	@echo "  make populate   Run the 18 population jobs via the Anthropic API script"
	@echo "                  (requires ANTHROPIC_API_KEY; this run was executed in-session"
	@echo "                  instead - see DECISIONS.md D3)"
	@echo "  make fetch      Pull primary data (NY Fed rates/percentiles, repo ops, FRED,"
	@echo "                  Treasury DTS, TreasuryDirect auctions) -> statepack/primary/"
	@echo "  make build      Reconcile population outputs + primary pulls into the single"
	@echo "                  deliverable statepack/t0_state_pack.json (+ per-node intermediates)"
	@echo "  make validate   Parse-check the deliverable and print per-section counts"
	@echo "  make all        fetch + build + validate"

populate:
	cd population && python3 populate_sept2019_nodes.py --all

fetch:
	python3 statepack/fetch_primary.py

qa:
	python3 statepack/qa_checks.py

build:
	python3 statepack/build.py

validate:
	python3 statepack/build.py --validate-only

all: fetch qa build validate

clean:
	rm -rf statepack/primary statepack/t0_state_pack statepack/t0_state_pack.json
