import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


@cocotb.test()
async def test_initial_priority(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.req.value = 0
    dut.advance.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    dut.req.value = 0b1111
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b0001

@cocotb.test()
async def test_round_robin_rotation(dut) : 
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.req.value = 0
    dut.advance.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    dut.req.value = 0b1111
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b0001
    dut.advance.value = 1

    for expected in [0b0010, 0b0100, 0b1000, 0b0001]:
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        assert dut.grant.value == expected

    dut.advance.value = 0

@cocotb.test()
async def test_no_advance_holds_priority(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.req.value = 0
    dut.advance.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    dut.req.value = 0b1111
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b0001

    for _ in range(3):
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        assert dut.grant.value == 0b0001

@cocotb.test()
async def test_skip_inactive_requests(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.req.value = 0
    dut.advance.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    dut.req.value = 0b1010
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b0010

    dut.advance.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b1000

    dut.advance.value = 0

@cocotb.test()
async def test_no_requests(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.req.value = 0
    dut.advance.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    dut.req.value = 0b0000
    await Timer(1, unit="ns")

    assert dut.grant.value == 0b0000
