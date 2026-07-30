`timescale 1ns / 1ps
//*************************************************************************
//   > 文件名: alu.v
//   > 描述  ：ALU模块，实现15种运算
//             使用4位二进制操作码，由拨码开关直接控制
//   > 作者  : LOONGSON
//   > 日期  : 2016-04-14
//*************************************************************************
module alu(
    input  [3:0]  alu_control,  // ALU控制信号（4位二进制编码）
    input  [31:0] alu_src1,     // ALU操作数1，移位运算中为移位量
    input  [31:0] alu_src2,     // ALU操作数2，移位运算中为被移位数
    output reg [31:0] alu_result // ALU结果
    );

    localparam ALU_ADD  = 4'b0000;
    localparam ALU_SUB  = 4'b0001;
    localparam ALU_SLT  = 4'b0010;
    localparam ALU_SLTU = 4'b0011;
    localparam ALU_AND  = 4'b0100;
    localparam ALU_NOR  = 4'b0101;
    localparam ALU_OR   = 4'b0110;
    localparam ALU_XOR  = 4'b0111;
    localparam ALU_SLL  = 4'b1000;
    localparam ALU_SRL  = 4'b1001;
    localparam ALU_SRA  = 4'b1010;
    localparam ALU_LUI  = 4'b1011;
    localparam ALU_LBU  = 4'b1100;
    localparam ALU_NAND = 4'b1101;
    localparam ALU_SEQ  = 4'b1110;

//-----{加法器}begin
    wire        alu_sub;
    wire [31:0] adder_operand2;
    wire [31:0] add_sub_result;
    wire        adder_cout;

    assign alu_sub        = (alu_control == ALU_SUB);
    assign adder_operand2 = alu_sub ? ~alu_src2 : alu_src2;

    adder adder_module(
        .operand1(alu_src1),
        .operand2(adder_operand2),
        .cin     (alu_sub),
        .result  (add_sub_result),
        .cout    (adder_cout)
    );
//-----{加法器}end

    always @(*) begin
        case (alu_control)
            ALU_ADD : alu_result = add_sub_result;
            ALU_SUB : alu_result = add_sub_result;
            ALU_SLT : alu_result = ($signed(alu_src1) < $signed(alu_src2)) ? 32'd1 : 32'd0;
            ALU_SLTU: alu_result = (alu_src1 < alu_src2) ? 32'd1 : 32'd0;
            ALU_AND : alu_result = alu_src1 & alu_src2;
            ALU_NOR : alu_result = ~(alu_src1 | alu_src2);
            ALU_OR  : alu_result = alu_src1 | alu_src2;
            ALU_XOR : alu_result = alu_src1 ^ alu_src2;
            ALU_SLL : alu_result = alu_src2 << alu_src1[4:0];
            ALU_SRL : alu_result = alu_src2 >> alu_src1[4:0];
            ALU_SRA : alu_result = $signed(alu_src2) >>> alu_src1[4:0];
            ALU_LUI : alu_result = {alu_src2[15:0], 16'd0};
            ALU_LBU : alu_result = {24'd0, alu_src2[7:0]};
            ALU_NAND: alu_result = ~(alu_src1 & alu_src2);
            ALU_SEQ : alu_result = (alu_src1 == alu_src2) ? 32'd1 : 32'd0;
            default : alu_result = 32'd0;
        endcase
    end
endmodule
