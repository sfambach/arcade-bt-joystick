// Retro port of the arcade joystick add-on board: behaves like the 2x 74HC595 + 74LVC07A board,
// so the firmware (firmware/src/retro.cpp) works unchanged. Same source for EPM3064A and XC9572XL.
//   ds/sh/st : serial data, shift clock, latch (16 bits, MSB first; bit 0 ends up on rp[0])
//   oe_n     : LOW enables the outputs; a 10k pull-up keeps them released until the ESP drives it
//   rp[n]    : open drain, a set bit pulls the line LOW, otherwise high impedance (the host pulls up)
module retro_port (
    input  wire        ds,
    input  wire        sh,
    input  wire        st,
    input  wire        oe_n,
    inout  wire [15:0] rp,
    input  wire        host_rx1,
    input  wire        host_rx2,
    input  wire        host_sense,
    output wire        rx1,
    output wire        rx2,
    input  wire [4:0]  ext        // spare ESP lines, unused by this design
);
    reg [15:0] shift = 16'h0000;
    reg [15:0] latch = 16'h0000;

    always @(posedge sh) shift <= {shift[14:0], ds};
    always @(posedge st) latch <= shift;

    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : line
            assign rp[i] = (!oe_n && latch[i]) ? 1'b0 : 1'bz;
        end
    endgenerate

    // Return channel from the host (5-V-tolerant inputs) to the ESP at 3.3 V.
    assign rx1 = host_rx1;
    assign rx2 = host_rx2;
endmodule
