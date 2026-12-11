import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, ReadOnly, ClockCycles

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
async def wdt_kick_on_last_count(dut):
    """A kick on the cycle the count reaches TIMEOUT-1 prevents expiry."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    dut.en.value = 1
    # Wait until the count sits on its last value; writes are only legal outside ReadOnly,
    # so sample and drive at the falling edge (count is stable there)
    while True:
        await FallingEdge(dut.clk)
        if int(dut.count.value) == TIMEOUT - 1:
            break
    # Kick in this cycle, then check no panic appears
    dut.kick.value = 1
    await RisingEdge(dut.clk)
    dut.kick.value = 0
    for _ in range(5):
        await ReadOnly()
        assert int(dut.timeout_panic.value) == 0, "kick on last count did not prevent expiry"
        await RisingEdge(dut.clk)
