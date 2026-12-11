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
async def wdt_kick_holds(dut):
    """Kicks every TIMEOUT-2 cycles keep the watchdog from expiring over 10 periods."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    dut.en.value = 1
    for i in range(10 * TIMEOUT):
        dut.kick.value = 1 if i % (TIMEOUT - 2) == 0 else 0
        await ReadOnly()
        assert int(dut.timeout_panic.value) == 0, f"spurious panic at cycle {i}"
        await RisingEdge(dut.clk)
