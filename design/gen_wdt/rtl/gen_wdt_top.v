//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
//|                                                                                    |//
//| ~~ gen_wdt_top.v ~~                                                                |//
//|                                                                                    |//
//| Top-level description:                                                             |//
//|    1. Watchdog timer: expires TIMEOUT cycles after the last kick                  |//
//|                                                                                    |//
//| Features:                                                                          |//
//|    1. Configurable timeout in cycles (TIMEOUT)                                     |//
//|    2. Counting is done by a gen_cnt_top instance (vlib/design/gen_cnt)             |//
//|    3. Kick (kick) restarts the countdown                                           |//
//|    4. Counting runs only while enable (en) is high, en low clears the counter      |//
//|    5. Expiry is sticky: timeout_panic stays high until reset                       |//
//|                                                                                    |//
//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//

module gen_wdt_top #(
    parameter  TIMEOUT = 100,  // Cycles without a kick before expiry, must be in [1, 2**CNT_W]
    localparam CNT_W   = $clog2(TIMEOUT) // Internal counter width [bits]
) (
    // General //
    // ------- //
    input  logic [      0:0] clk           , // Clock signal
    input  logic [      0:0] rst_n         , // sync reset, active low

    // Input Controls //
    // -------------- //
    input  logic [      0:0] en            , // Watchdog enable, low clears and pauses the countdown
    input  logic [      0:0] kick          , // Restart the countdown

    // Output Status //
    // ------------- //
    output logic [      0:0] timeout_panic , // Sticky, high once the countdown reached TIMEOUT
    output logic [CNT_W-1:0] count           // Current countdown value
);

// Wires //
logic [      0:0] cnt_clr    ; // Clear the counter
logic [      0:0] cnt_inc    ; // Advance the counter
logic [      0:0] expire_hit ; // Counter is on its last count and advancing
logic [      0:0] expired_q  ; // Sticky expiry flag

// Logic //
assign cnt_clr    = kick | ~en | expired_q ; // Counting restarts on kick, is paused when disabled or expired
assign cnt_inc    = en & ~expired_q         ; // Count while enabled and not expired
assign expire_hit = (count==CNT_W'(TIMEOUT-1)) & cnt_inc & ~kick ; // Last count reached, no kick in same cycle

// Counter instance //
gen_cnt_top #(
    .CNT_W (CNT_W)
) u_gen_cnt_top (
    .clk   (clk              ), // i
    .rst_n (rst_n            ), // i
    .lim   (CNT_W'(TIMEOUT-1)), // i
    .inc   (cnt_inc          ), // i
    .dec   (1'b0             ), // i
    .clr   (cnt_clr          ), // i
    .count (count            )  // o
);

// Expiry flag FFs //
always_ff @( posedge clk) begin
    if (!rst_n) begin
        expired_q <= 1'b0 ; // Clear expiry on reset
    end
    else if (expire_hit) begin
        expired_q <= 1'b1 ; // Latch expiry
    end
end

assign timeout_panic = expired_q ;

endmodule

//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
//|                                               |//
//| 1. Project  :  vlib                           |//
//| 2. Author   :  Etay Sela                      |//
//| 3. Date     :  2026-12-11                     |//
//| 4. Version  :  v0.11.0                        |//
//|                                               |//
//|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|//
