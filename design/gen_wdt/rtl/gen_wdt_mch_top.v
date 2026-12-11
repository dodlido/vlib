//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
//|                                                                                    |//
//| ~~ gen_wdt_mch_top.v ~~                                                            |//
//|                                                                                    |//
//| Top-level description:                                                             |//
//|    1. Multi-channel watchdog: NUM_CH independent gen_wdt_top instances             |//
//|                                                                                    |//
//| Features:                                                                          |//
//|    1. Channel count (NUM_CH) and per-channel timeout (TIMEOUT) are parameters      |//
//|    2. Each channel has its own en and kick inputs                                  |//
//|    3. Output panic is the OR of all channel panics                                 |//
//|                                                                                    |//
//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//

module gen_wdt_mch_top #(
    parameter NUM_CH  = 4  , // Number of independent watchdog channels
    parameter TIMEOUT = 100  // Per-channel timeout in cycles
) (
    // General //
    // ------- //
    input  logic [         0:0] clk           , // Clock signal
    input  logic [         0:0] rst_n         , // sync reset, active low

    // Input Controls //
    // -------------- //
    input  logic [NUM_CH-1:0] en            , // Per-channel enable
    input  logic [NUM_CH-1:0] kick          , // Per-channel kick

    // Output Status //
    // ------------- //
    output logic [NUM_CH-1:0] timeout_panic , // Per-channel sticky expiry
    output logic [         0:0] any_panic     // High when any channel expired
);

// Wires //
localparam int CNT_W = $clog2(TIMEOUT) ; // Per-channel counter width [bits]
logic [NUM_CH-1:0] ch_panic ; // Per-channel expiry
/* verilator lint_off UNUSEDSIGNAL */
logic [CNT_W-1:0]  ch_count [NUM_CH] ; // Per-channel count, observed but not exported
/* verilator lint_on UNUSEDSIGNAL */

// Channels //
genvar ch;
generate
    for (ch=0; ch<NUM_CH; ch++) begin : g_ch
        gen_wdt_top #(
            .TIMEOUT (TIMEOUT)
        ) u_gen_wdt_top (
            .clk           (clk            ), // i
            .rst_n         (rst_n          ), // i
            .en            (en[ch]         ), // i
            .kick          (kick[ch]       ), // i
            .timeout_panic (ch_panic[ch]   ), // o
            .count         (ch_count[ch]   )  // o, not exported at this level
        );
    end
endgenerate

assign timeout_panic = ch_panic ;
assign any_panic     = |ch_panic ;

endmodule

//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
//|                                               |//
//| 1. Project  :  vlib                           |//
//| 2. Author   :  Etay Sela                      |//
//| 3. Date     :  2026-12-11                     |//
//| 4. Version  :  v0.11.0                        |//
//|                                               |//
//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
