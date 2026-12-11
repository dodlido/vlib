import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly, ClockCycles

# Reset DUT coro
async def reset_dut(dut, cycles=5):
    dut.rst_n.value = 0
    dut.en.value = 0
    dut.kick.value = 0
    await ClockCycles(dut.clk, cycles)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

@cocotb.test()
async def wdt_reset_state(dut):
    """After reset the watchdog is idle: no panic, count zero."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    await ReadOnly()
    assert int(dut.timeout_panic.value) == 0, "panic high right after reset"
    assert int(dut.count.value) == 0, "count not zero after reset"
