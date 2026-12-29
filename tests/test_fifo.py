import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test()
async def test_reset(dut):
        cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
        dut.rst_n.value = 0
        await RisingEdge(dut.clk)
        await RisingEdge(dut.clk)
        dut.rst_n.value = 1
        await RisingEdge(dut.clk)
        assert dut.empty.value == 1
        assert dut.full.value == 0

@cocotb.test()
async def test_single_write(dut):
        cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
        dut.rst_n.value = 0
        await RisingEdge(dut.clk)
        await RisingEdge(dut.clk)
        dut.rst_n.value = 1
        dut.wr_data.value = 0x12345678
        dut.wr_en.value = 1
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        dut.wr_en.value = 0
        assert dut.empty.value == 0
        assert dut.full.value == 0
        dut.rd_en.value = 1
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        dut.rd_en.value = 0
        assert dut.rd_data.value == 0x12345678
        assert dut.empty.value == 1

@cocotb.test()
async def test_fill_fifo(dut):
        cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
        dut.rst_n.value = 0
        dut.wr_en.value = 0
        dut.rd_en.value = 0

        await RisingEdge(dut.clk)
        await RisingEdge(dut.clk)

        dut.rst_n.value = 1
        await RisingEdge(dut.clk)
        for value in [0x11, 0x22, 0x33, 0x44]:
         dut.wr_data.value = value
         dut.wr_en.value = 1

         await RisingEdge(dut.clk)
         await Timer(1, unit="ns")

        dut.wr_en.value = 0

        assert dut.full.value == 1
        assert dut.empty.value == 0
        dut.wr_data.value = 0x55
        dut.wr_en.value = 1

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        dut.wr_en.value = 0


        assert dut.full.value == 1


        for expected in [0x11, 0x22, 0x33, 0x44]:
         dut.rd_en.value = 1

         await RisingEdge(dut.clk)
         await Timer(1, unit="ns")

         assert dut.rd_data.value == expected

        dut.rd_en.value = 0

        assert dut.empty.value == 1
        assert dut.full.value == 0
@cocotb.test()
async def test_simultaneous_read_write(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    dut.wr_data.value = 0xAA
    dut.wr_en.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.wr_en.value = 0
    dut.wr_data.value = 0xBB
    dut.wr_en.value = 1
    dut.rd_en.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.wr_en.value = 0
    dut.rd_en.value = 0
    assert dut.rd_data.value == 0xAA
    assert dut.empty.value == 0
    assert dut.full.value == 0
    dut.rd_en.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.rd_en.value = 0

    assert dut.rd_data.value == 0xBB
    assert dut.empty.value == 1

@cocotb.test()
async def test_read_when_empty(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    dut.rd_en.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.rd_en.value = 0

    assert dut.empty.value == 1
    assert dut.full.value == 0
    assert dut.rd_data.value == 0
