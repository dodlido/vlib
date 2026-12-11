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
async def wdt_sticky(dut):
    """Once expired, panic stays high through kicks and disable until reset."""
    cocotb.start_soon(Clock(dut.clk, 1, 'ns').start())
    await reset_dut(dut)
    dut.en.value = 1
    for _ in range(TIMEOUT + 5):
        await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.timeout_panic.value) == 1, "expected panic before sticky check"
    await RisingEdge(dut.clk)
    dut.kick.value = 1
    dut.en.value = 0
    await RisingEdge(dut.clk)
    dut.kick.value = 0
    for _ in range(5):
        await ReadOnly()
        assert int(dut.timeout_panic.value) == 1, "panic cleared without reset"
        await RisingEdge(dut.clk)
    await reset_dut(dut)
    await ReadOnly()
    assert int(dut.timeout_panic.value) == 0, "panic not cleared by reset"
