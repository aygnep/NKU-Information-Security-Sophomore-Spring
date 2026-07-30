`timescale 1ns / 1ps
//*************************************************************************
//   > 文件名: alu_tb.v
//   > 描述  ：ALU仿真测试，覆盖4位操作码下的15种运算和保留操作码
//*************************************************************************
module alu_tb;
    reg  [3:0]  alu_control;
    reg  [31:0] alu_src1;
    reg  [31:0] alu_src2;
    wire [31:0] alu_result;

    alu dut(
        .alu_control(alu_control),
        .alu_src1   (alu_src1),
        .alu_src2   (alu_src2),
        .alu_result (alu_result)
    );

    task check;
        input [3:0]  op;
        input [31:0] src1;
        input [31:0] src2;
        input [31:0] expected;
        begin
            alu_control = op;
            alu_src1    = src1;
            alu_src2    = src2;
            #1;
            if (alu_result !== expected) begin
                $display("FAIL op=%b src1=%h src2=%h result=%h expected=%h",
                         op, src1, src2, alu_result, expected);
                $fatal;
            end
            else begin
                $display("PASS op=%b src1=%h src2=%h result=%h",
                         op, src1, src2, alu_result);
            end
        end
    endtask

    initial begin
        alu_control = 4'd0;
        alu_src1    = 32'd0;
        alu_src2    = 32'd0;
        #1;

        check(4'b0000, 32'h1234_5678, 32'h1111_1111, 32'h2345_6789); // add
        check(4'b0001, 32'h1234_5678, 32'h1111_1111, 32'h0123_4567); // sub
        check(4'b0001, 32'h0000_0001, 32'h0000_0002, 32'hffff_ffff); // sub wrap

        check(4'b0010, 32'hffff_ffff, 32'h0000_0001, 32'h0000_0001); // slt: -1 < 1
        check(4'b0010, 32'h7fff_ffff, 32'h8000_0000, 32'h0000_0000); // slt: +max > -min
        check(4'b0010, 32'h8000_0000, 32'h7fff_ffff, 32'h0000_0001); // slt overflow edge

        check(4'b0011, 32'hffff_ffff, 32'h0000_0001, 32'h0000_0000); // sltu
        check(4'b0011, 32'h0000_0001, 32'hffff_ffff, 32'h0000_0001); // sltu
        check(4'b0011, 32'h0000_0000, 32'h0000_0000, 32'h0000_0000); // sltu equal

        check(4'b0100, 32'hf0f0_f0f0, 32'h0f0f_0f0f, 32'h0000_0000); // and
        check(4'b0101, 32'hf0f0_0000, 32'h0ff0_00f0, 32'h000f_ff0f); // nor
        check(4'b0110, 32'hf0f0_0000, 32'h0ff0_00f0, 32'hfff0_00f0); // or
        check(4'b0111, 32'ha5a5_a5a5, 32'h0f0f_f0f0, 32'haaaa_5555); // xor

        check(4'b1000, 32'h0000_0004, 32'h0000_0001, 32'h0000_0010); // sll
        check(4'b1000, 32'h0000_001f, 32'h0000_0001, 32'h8000_0000); // sll max
        check(4'b1001, 32'h0000_0004, 32'h8000_0000, 32'h0800_0000); // srl
        check(4'b1001, 32'h0000_001f, 32'h8000_0000, 32'h0000_0001); // srl max
        check(4'b1010, 32'h0000_0004, 32'h8000_0000, 32'hf800_0000); // sra
        check(4'b1010, 32'h0000_001f, 32'h8000_0000, 32'hffff_ffff); // sra max

        check(4'b1011, 32'h0000_0000, 32'h1234_5678, 32'h5678_0000); // lui
        check(4'b1100, 32'hffff_ffff, 32'h1234_5678, 32'h0000_0078); // lbu
        check(4'b1101, 32'hffff_0000, 32'h00ff_00ff, 32'hff00_ffff); // nand
        check(4'b1110, 32'h0000_1234, 32'h0000_1234, 32'h0000_0001); // seq equal
        check(4'b1110, 32'h0000_1234, 32'h0000_5678, 32'h0000_0000); // seq not equal
        check(4'b1111, 32'hffff_ffff, 32'hffff_ffff, 32'h0000_0000); // reserved

        $display("alu_tb passed");
        $finish;
    end
endmodule
