`timescale 1ns / 1ps
//*************************************************************************
//   > File: inst_rom.v
//   > Desc: 256x32 synchronous instruction ROM for Vivado simulation/synthesis
//*************************************************************************
module inst_rom(
    input             clka,
    input      [7 :0] addra,
    output reg [31:0] douta
);
    reg [31:0] rom [0:255];
    integer i;

    initial begin
        for (i = 0; i < 256; i = i + 1)
            rom[i] = 32'd0;
        $readmemb("inst_rom.mif", rom);
    end

    always @(posedge clka) begin
        douta <= rom[addra];
    end
endmodule
