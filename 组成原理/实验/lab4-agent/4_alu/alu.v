`timescale 1ns / 1ps
//*************************************************************************
//   > 文件名: alu.v
//   > 描述  ：ALU模块，实现15种运算（4位二进制编码）
//             操作码映射：
//               0000:add  0001:sub  0010:slt  0011:sltu
//               0100:and  0101:nor  0110:or   0111:xor
//               1000:sll  1001:srl  1010:sra  1011:lui
//               1100:lbu  1101:nand 1110:seq  1111:保留
//   > 作者  : LOONGSON
//   > 日期  : 2016-04-14
//*************************************************************************
module alu(
    input  [3:0]  alu_control,  // ALU控制信号（4位二进制编码）
    input  [31:0] alu_src1,     // ALU操作数1
    input  [31:0] alu_src2,     // ALU操作数2
    output [31:0] alu_result    // ALU结果
    );

    wire [31:0] add_sub_result;
    wire [31:0] slt_result;
    wire [31:0] sltu_result;

    wire [31:0] adder_operand1;
    wire [31:0] adder_operand2;
    wire        adder_cin;
    wire [31:0] adder_result;
    wire        adder_cout;
    wire        adder_sub;

    assign adder_operand1 = alu_src1;
    assign adder_sub      = (alu_control == 4'b0001)
                          | (alu_control == 4'b0010)
                          | (alu_control == 4'b0011);
    assign adder_operand2 = adder_sub ? ~alu_src2 : alu_src2;
    assign adder_cin      = adder_sub;

    adder adder_module(
        .operand1(adder_operand1),
        .operand2(adder_operand2),
        .cin     (adder_cin     ),
        .result  (adder_result  ),
        .cout    (adder_cout    )
    );

    assign add_sub_result = adder_result;

    assign slt_result[31:1] = 31'd0;
    assign slt_result[0]    = (alu_src1[31] & ~alu_src2[31])
                            | (~(alu_src1[31] ^ alu_src2[31]) & adder_result[31]);

    assign sltu_result = {31'd0, ~adder_cout};

    reg [31:0] result;
    assign alu_result = result;

    always @(*) begin
        case (alu_control)
            4'b0000: result = add_sub_result;
            4'b0001: result = add_sub_result;
            4'b0010: result = slt_result;
            4'b0011: result = sltu_result;
            4'b0100: result = alu_src1 & alu_src2;
            4'b0101: result = ~(alu_src1 | alu_src2);
            4'b0110: result = alu_src1 | alu_src2;
            4'b0111: result = alu_src1 ^ alu_src2;
            4'b1000: result = alu_src2 << alu_src1[4:0];
            4'b1001: result = alu_src2 >> alu_src1[4:0];
            4'b1010: result = $signed(alu_src2) >>> alu_src1[4:0];
            4'b1011: result = {alu_src2[15:0], 16'd0};
            4'b1100: result = {24'd0, alu_src2[7:0]};
            4'b1101: result = ~(alu_src1 & alu_src2);
            4'b1110: result = (alu_src1 == alu_src2) ? 32'd1 : 32'd0;
            default: result = 32'd0;
        endcase
    end

endmodule
