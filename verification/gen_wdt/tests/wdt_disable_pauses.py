import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly, ClockCycles

# Must match the TIMEOUT default in design/gen_wdt/rtl/gen_wdt_top.v
TIMEOUT = 100

# Reset DUT coro
async def reset_dut(dut, cycles=5):
    dut.rst_n.value = 0
    dut.en.value = 0
    dut.kick.value = 0
    await ClockCycles(dut.clk, cycles)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

@cocotb.test()
async def wdt_disable_pauses(dut):
    """Holding en low keeps the count at zero and never panics."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    dut.en.value = 0
    for _ in range(3 * TIMEOUT):
        await ReadOnly()
        assert int(dut.timeout_panic.value) == 0, "panic while disabled"
        assert int(dut.count.value) == 0, "count advanced while disabled"
        await RisingEdge(dut.clk)
