import os
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly, ClockCycles

# Must match the TIMEOUT default in design/gen_wdt/rtl/gen_wdt_top.v
TIMEOUT = 100

# Fault injection for demonstrating a failing check:
# WDT_INJECT_OFF=1 offsets the latency expectation by one cycle, so the check must fail.
INJECT_OFF = int(os.environ.get('WDT_INJECT_OFF', '0'))

# Reset DUT coro
async def reset_dut(dut, cycles=5):
    dut.rst_n.value = 0
    dut.en.value = 0
    dut.kick.value = 0
    await ClockCycles(dut.clk, cycles)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

@cocotb.test()
async def wdt_latency(dut):
    """Enabled with no kicks, panic rises TIMEOUT edges after enable (count starts on the enable edge)."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    dut.en.value = 1
    edges = 0
    while True:
        await RisingEdge(dut.clk)
        edges += 1
        await ReadOnly()
        if int(dut.timeout_panic.value):
            break
        assert edges < 4 * TIMEOUT, "panic never asserted"
    expected = TIMEOUT + INJECT_OFF
    assert edges == expected, f"panic latency: expected {expected} edges, got {edges}"
