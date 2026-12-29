# 4x4 Packet Router – RTL Design & Verification

## Project Overview

A 4x4 packet router designed in SystemVerilog
and verified using Python and cocotb.

The design implements input FIFO buffering,
round-robin arbitration, parallel packet routing,
and valid/ready flow control with backpressure.

The verification environment includes directed
and randomized tests, stress testing with 1,000
packets, and static RTL analysis using Verilator.


## Key Features

- 4 input ports and 4 output ports.
- 32-bit packet format with destination-based routing.
- Four input FIFOs, each with a depth of 4 packets.
- Round-robin arbitration for each output port.
- Parallel packet forwarding to independent outputs.
- Valid/ready handshake with backpressure support.
- Grant locking to maintain output stability during stalls.
- Directed and randomized verification using cocotb.
- Automated regression testing and RTL linting.



## Architecture

```mermaid
flowchart LR
    I0[Input 0] --> F0[FIFO 0]
    I1[Input 1] --> F1[FIFO 1]
    I2[Input 2] --> F2[FIFO 2]
    I3[Input 3] --> F3[FIFO 3]

    F0 --> R[Routing Logic]
    F1 --> R
    F2 --> R
    F3 --> R

    R --> A0[RR Arbiter 0]
    R --> A1[RR Arbiter 1]
    R --> A2[RR Arbiter 2]
    R --> A3[RR Arbiter 3]

    A0 --> O0[Output 0]
    A1 --> O1[Output 1]
    A2 --> O2[Output 2]
    A3 --> O3[Output 3]
```


## Packet Format

Each packet is 32 bits wide.

| Bits | Description |
|------|-------------|
| 31:30 | Destination output port |
| 29:0 | Payload |

Destination encoding:

| Destination | Output Port |
|-------------|-------------|
| 00 | Output 0 |
| 01 | Output 1 |
| 10 | Output 2 |
| 11 | Output 3 |


## Verification

The design was verified using Python and cocotb
with Icarus Verilog as the simulator.

The verification environment includes:

- FIFO read/write and boundary condition tests.
- Round-robin arbitration and priority tests.
- Packet routing and destination validation.
- Parallel packet forwarding.
- Multiple inputs targeting the same output.
- FIFO full and backpressure handling.
- Randomized traffic with 1,000 packets.
- Output stability during backpressure.
- Packet integrity and loss detection.

### Verification Results

| Module | Tests | Passed | Failed |
|--------|-------|--------|--------|
| FIFO | 5 | 5 | 0 |
| Arbiter | 5 | 5 | 0 |
| Router | 9 | 9 | 0 |
| Total | 19 | 19 | 0 |

RTL lint analysis using Verilator completed
without warnings or errors.



## Running the Tests

Run individual module tests:

```bash
make fifo
make arbiter
make router
```

Run the full regression suite:

```bash
make test_all
```

Run RTL lint analysis:

```bash
make lint
```


## Tools and Requirements

- SystemVerilog
- Python 3.14
- cocotb 2.1.0
- Icarus Verilog 12.0
- Verilator 5.032
- GNU Make
- Linux / WSL


## Installation

Install the required system tools on Ubuntu / WSL:

```bash
sudo apt update
sudo apt install python3 python3-venv make iverilog verilator
```

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install cocotb:

```bash
pip install cocotb
```

## Project Structure

```text
packet-router/
├── rtl/
│   ├── fifo.sv
│   ├── arbiter.sv
│   └── router.sv
├── tests/
│   ├── test_fifo.py
│   ├── test_arbiter.py
│   └── test_router.py
├── Makefile
├── .gitignore
└── README.md
```
