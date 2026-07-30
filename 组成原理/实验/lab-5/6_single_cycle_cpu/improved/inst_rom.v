`timescale 1ns / 1ps
//*************************************************************************
//   > File: inst_rom.v
//   > Desc: Asynchronous instruction memory module
//   > Author: LOONGSON
//   > Date: 2016-04-14
//*************************************************************************
module inst_rom(
    input      [4 :0] addr,
    output reg [31:0] inst
    );

    wire [31:0] inst_rom[30:0];

    // Fibonacci calculation code (00H onwards)
    // Algorithm: calculate Fib(10) = 55
    // $1 = Fib(i-2), $2 = Fib(i-1), $3 = counter, $4 = 1 (for decrement)
    assign inst_rom[ 0] = 32'h24010000; // 00H: addiu $1 ,$0,#0   | $1 = 0 (Fib(0))
    assign inst_rom[ 1] = 32'h24020001; // 04H: addiu $2 ,$0,#1   | $2 = 1 (Fib(1))
    assign inst_rom[ 2] = 32'h24030009; // 08H: addiu $3 ,$0,#9   | $3 = 9 (counter)
    assign inst_rom[ 3] = 32'h24040001; // 0CH: addiu $4 ,$0,#1   | $4 = 1 (for decrement)
    assign inst_rom[ 4] = 32'h00222821; // 10H: addu  $5 ,$1,$2   | $5 = Fib(i-2) + Fib(i-1)
    assign inst_rom[ 5] = 32'h00020821; // 14H: addu  $1 ,$0,$2   | $1 = Fib(i-1)
    assign inst_rom[ 6] = 32'h00051021; // 18H: addu  $2 ,$0,$5   | $2 = Fib(i)
    assign inst_rom[ 7] = 32'h00641822; // 1CH: sub   $3 ,$3,$4   | $3 = $3 - 1 (use SUB)
    assign inst_rom[ 8] = 32'h1C60FFFB; // 20H: bgtz  $3 ,#-5     | if $3>0 goto 10H (use BGTZ)
    assign inst_rom[ 9] = 32'hAC020020; // 24H: sw    $2 ,#32($0) | Mem[0000_0020H] = Fib(10) = 55
    assign inst_rom[10] = 32'h08000000; // 28H: j     00H         | jump to start (loop)

    assign inst_rom[11] = 32'd0;        // padding
    assign inst_rom[12] = 32'd0;        // padding
    assign inst_rom[13] = 32'd0;        // padding
    assign inst_rom[14] = 32'd0;        // padding
    assign inst_rom[15] = 32'd0;        // padding
    assign inst_rom[16] = 32'd0;        // padding
    assign inst_rom[17] = 32'd0;        // padding
    assign inst_rom[18] = 32'd0;        // padding
    assign inst_rom[19] = 32'd0;        // padding
    assign inst_rom[20] = 32'd0;        // padding
    assign inst_rom[21] = 32'd0;        // padding
    assign inst_rom[22] = 32'd0;        // padding
    assign inst_rom[23] = 32'd0;        // padding
    assign inst_rom[24] = 32'd0;        // padding
    assign inst_rom[25] = 32'd0;        // padding
    assign inst_rom[26] = 32'd0;        // padding
    assign inst_rom[27] = 32'd0;        // padding
    assign inst_rom[28] = 32'd0;        // padding
    assign inst_rom[29] = 32'd0;        // padding
    assign inst_rom[30] = 32'd0;        // padding

    // Read instruction
    always @(*)
    begin
        case (addr)
            5'd0 : inst <= inst_rom[0 ];
            5'd1 : inst <= inst_rom[1 ];
            5'd2 : inst <= inst_rom[2 ];
            5'd3 : inst <= inst_rom[3 ];
            5'd4 : inst <= inst_rom[4 ];
            5'd5 : inst <= inst_rom[5 ];
            5'd6 : inst <= inst_rom[6 ];
            5'd7 : inst <= inst_rom[7 ];
            5'd8 : inst <= inst_rom[8 ];
            5'd9 : inst <= inst_rom[9 ];
            5'd10: inst <= inst_rom[10];
            5'd11: inst <= inst_rom[11];
            5'd12: inst <= inst_rom[12];
            5'd13: inst <= inst_rom[13];
            5'd14: inst <= inst_rom[14];
            5'd15: inst <= inst_rom[15];
            5'd16: inst <= inst_rom[16];
            5'd17: inst <= inst_rom[17];
            5'd18: inst <= inst_rom[18];
            5'd19: inst <= inst_rom[19];
            5'd20: inst <= inst_rom[20];
            5'd21: inst <= inst_rom[21];
            5'd22: inst <= inst_rom[22];
            5'd23: inst <= inst_rom[23];
            5'd24: inst <= inst_rom[24];
            5'd25: inst <= inst_rom[25];
            5'd26: inst <= inst_rom[26];
            5'd27: inst <= inst_rom[27];
            5'd28: inst <= inst_rom[28];
            5'd29: inst <= inst_rom[29];
            5'd30: inst <= inst_rom[30];
            default: inst <= 32'd0;
        endcase
    end
endmodule
