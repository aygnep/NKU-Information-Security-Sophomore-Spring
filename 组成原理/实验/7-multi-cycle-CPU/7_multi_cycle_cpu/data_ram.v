`timescale 1ns / 1ps
//*************************************************************************
//   > File: data_ram.v
//   > Desc: 256x32 dual-port synchronous data RAM with byte write enable.
//   > Note: This replaces the old generated IP wrapper so simulation uses
//   >       the intended one-cycle memory timing without an extra output reg.
//*************************************************************************
module data_ram(
    input             clka,
    input      [3 :0] wea,
    input      [7 :0] addra,
    input      [31:0] dina,
    output reg [31:0] douta,
    input             clkb,
    input      [3 :0] web,
    input      [7 :0] addrb,
    input      [31:0] dinb,
    output reg [31:0] doutb
);
    reg [31:0] ram [0:255];
    reg [31:0] next_a;
    reg [31:0] next_b;
    integer i;

    initial begin
        for (i = 0; i < 256; i = i + 1)
            ram[i] = 32'd0;
    end

    always @(posedge clka) begin
        next_a = ram[addra];
        if (wea[0]) next_a[ 7: 0] = dina[ 7: 0];
        if (wea[1]) next_a[15: 8] = dina[15: 8];
        if (wea[2]) next_a[23:16] = dina[23:16];
        if (wea[3]) next_a[31:24] = dina[31:24];

        if (|wea)
            ram[addra] <= next_a;
        douta <= next_a;
    end

    always @(posedge clkb) begin
        next_b = ram[addrb];
        if (web[0]) next_b[ 7: 0] = dinb[ 7: 0];
        if (web[1]) next_b[15: 8] = dinb[15: 8];
        if (web[2]) next_b[23:16] = dinb[23:16];
        if (web[3]) next_b[31:24] = dinb[31:24];

        if (|web)
            ram[addrb] <= next_b;
        doutb <= next_b;
    end
endmodule
