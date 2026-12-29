SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/rtl/fifo.sv
TOPLEVEL = fifo
MODULE = test_fifo
export PYTHONPATH := $(PWD)/tests:$(PYTHONPATH)
include $(shell cocotb-config --makefiles)/Makefile.sim
.PHONY: fifo arbiter router test_all lint

fifo:
	$(MAKE) sim TOPLEVEL=fifo MODULE=test_fifo SIM_BUILD=sim_build_fifo VERILOG_SOURCES="$(PWD)/rtl/fifo.sv"

arbiter:
	$(MAKE) sim TOPLEVEL=arbiter MODULE=test_arbiter SIM_BUILD=sim_build_arbiter VERILOG_SOURCES="$(PWD)/rtl/arbiter.sv"

router:
	$(MAKE) sim TOPLEVEL=router MODULE=test_router SIM_BUILD=sim_build_router VERILOG_SOURCES="$(PWD)/rtl/fifo.sv $(PWD)/rtl/arbiter.sv $(PWD)/rtl/router.sv"
test_all:
	$(MAKE) fifo
	$(MAKE) arbiter
	$(MAKE) router
lint:
	verilator --lint-only --top-module router rtl/fifo.sv rtl/arbiter.sv rtl/router.sv
