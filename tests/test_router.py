import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer
@cocotb.test()
async def test_single_packet(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    packet = 0x81234567

    dut.in_data[0].value = packet
    dut.in_valid.value = 0b0001

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000

@cocotb.test()
async def test_backpressure(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0

    # Output 2 is NOT ready
    dut.out_ready.value = 0b1011

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    packet = 0x81234567

    dut.in_data[0].value = packet
    dut.in_valid.value = 0b0001

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000
@cocotb.test()
async def test_contention_same_output(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    packet_a = 0x81234567
    packet_b = 0x8ABCDEF0
    dut.in_data[0].value = packet_a
    dut.in_data[1].value = packet_b
    dut.in_valid.value = 0b0011

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet_a

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet_b
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000
@cocotb.test()
async def test_parallel_different_outputs(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    packet_a = 0x41234567
    packet_b = 0xCABCDEF0

    dut.in_data[0].value = packet_a
    dut.in_data[2].value = packet_b
    dut.in_valid.value = 0b0101

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    assert dut.out_valid.value == 0b1010
    assert dut.out_data[1].value == packet_a
    assert dut.out_data[3].value == packet_b
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000


@cocotb.test()
async def test_random_traffic(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    expected = [[], [], [], []]
    received = [[], [], [], []]
    async def monitor_outputs():
        while True:
            await FallingEdge(dut.clk)
            await Timer(2, unit="ns")

            for output_id in range(4):
                if int(dut.out_valid.value) & (1 << output_id):
                    if int(dut.out_ready.value) & (1 << output_id):
                        packet = int(dut.out_data[output_id].value)
                        received[output_id].append(packet)

    cocotb.start_soon(monitor_outputs())

    num_packets = 20
    for packet_id in range(num_packets):
        dest = random.randint(0, 3)
        input_id = random.randint(0, 3)

        packet = (dest << 30) | packet_id

        while not (int(dut.in_ready.value) & (1 << input_id)):
            await RisingEdge(dut.clk)

        dut.in_data[input_id].value = packet
        dut.in_valid.value = (1 << input_id)

        expected[dest].append(packet)

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        dut.in_valid.value = 0
    for _ in range(100):
        total_received = sum(len(output) for output in received)

        if total_received == num_packets:
            break

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
    total_received = sum(len(output) for output in received)

    assert total_received == num_packets, \
        f"Expected {num_packets} packets, received {total_received}"

    for output_id in range(4):
        assert sorted(received[output_id]) == sorted(expected[output_id]), \
            f"Mismatch on Output {output_id}"
@cocotb.test()
async def test_four_inputs_same_output(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    packet0 = 0x80000001
    packet1 = 0x80000002
    packet2 = 0x80000003
    packet3 = 0x80000004
    dut.in_data[0].value = packet0
    dut.in_data[1].value = packet1
    dut.in_data[2].value = packet2
    dut.in_data[3].value = packet3

    dut.in_valid.value = 0b1111

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet2

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet3
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000

@cocotb.test()
async def test_input_fifo_full(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0

    # Block Output 2
    dut.out_ready.value = 0b1011

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    packet0 = 0x80000011
    packet1 = 0x80000022
    packet2 = 0x80000033
    packet3 = 0x80000044
    packets = [packet0, packet1, packet2, packet3]

    for packet in packets:
        assert int(dut.in_ready.value) & 0b0001

        dut.in_data[0].value = packet
        dut.in_valid.value = 0b0001

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        dut.in_valid.value = 0
    assert not (int(dut.in_ready.value) & 0b0001)
    packet4 = 0x80000055

    dut.in_data[0].value = packet4
    dut.in_valid.value = 0b0001

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_data[2].value == packet1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_data[2].value == packet2

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_data[2].value == packet3
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000
    assert int(dut.in_ready.value) & 0b0001

@cocotb.test()
async def test_random_traffic_with_backpressure(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    expected = [[], [], [], []]
    received = [[], [], [], []]
    async def monitor_outputs():
        while True:
            await FallingEdge(dut.clk)
            await Timer(2, unit="ns")
            for output_id in range(4):
                if int(dut.out_valid.value) & (1 << output_id):
                    if int(dut.out_ready.value) & (1 << output_id):
                        packet = int(dut.out_data[output_id].value)
                        received[output_id].append(packet)
    async def drive_backpressure():
        while True:
            await FallingEdge(dut.clk)
            await Timer(1, unit="ns")

            dut.out_ready.value = random.randint(0, 15)

    cocotb.start_soon(monitor_outputs())
    cocotb.start_soon(drive_backpressure())

    num_packets = 1000
    for packet_id in range(num_packets):
        dest = random.randint(0, 3)
        input_id = random.randint(0, 3)

        packet = (dest << 30) | packet_id

        while not (int(dut.in_ready.value) & (1 << input_id)):
            await RisingEdge(dut.clk)

        dut.in_data[input_id].value = packet
        dut.in_valid.value = (1 << input_id)

        expected[dest].append(packet)

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        dut.in_valid.value = 0
    for _ in range(500):
        total_received = sum(len(output) for output in received)

        if total_received == num_packets:
            break

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
    total_received = sum(len(output) for output in received)

    assert total_received == num_packets, \
        f"Expected {num_packets} packets, received {total_received}"

    for output_id in range(4):
        assert sorted(received[output_id]) == sorted(expected[output_id]), \
            f"Mismatch on Output {output_id}"
@cocotb.test()
async def test_output_stability(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst_n.value = 0
    dut.in_valid.value = 0
    dut.out_ready.value = 0b1011

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    packet_a = 0x80000001
    packet_b = 0x80000002

    dut.in_data[2].value = packet_a
    dut.in_valid.value = 0b0100

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet_a
    dut.in_data[0].value = packet_b
    dut.in_valid.value = 0b0001

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.in_valid.value = 0

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet_a
    dut.out_ready.value = 0b1111

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0100
    assert dut.out_data[2].value == packet_b

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.out_valid.value == 0b0000
