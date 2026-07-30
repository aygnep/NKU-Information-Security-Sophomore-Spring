`timescale 1ns / 1ps

module tb_new;
    reg clk;
    reg resetn;
    reg  [ 4:0] rf_addr;
    reg  [31:0] mem_addr;
    wire [31:0] rf_data;
    wire [31:0] mem_data;
    wire [31:0] cpu_pc;
    wire [31:0] cpu_inst;

    single_cycle_cpu uut (
        .clk     (clk     ),
        .resetn  (resetn  ),
        .rf_addr (rf_addr ),
        .mem_addr(mem_addr),
        .rf_data (rf_data ),
        .mem_data(mem_data),
        .cpu_pc  (cpu_pc  ),
        .cpu_inst(cpu_inst)
    );

    task check_reg;
        input [4:0] addr;
        input [31:0] expected;
        begin
            rf_addr = addr;
            #1;
            if (rf_data !== expected) begin
                $display("FAIL: reg[%0d] = 0x%08X, expected 0x%08X (PC=0x%08X)",
                         addr, rf_data, expected, cpu_pc);
                $fatal(1);
            end
            else begin
                $display("OK:   reg[%0d] = 0x%08X", addr, rf_data);
            end
        end
    endtask

    task step;
        begin
            @(posedge clk);
            #1;
        end
    endtask

    integer i;
    initial begin
        clk = 0;
        resetn = 0;
        rf_addr = 0;
        mem_addr = 0;

        #20;
        @(posedge clk);
        #1;
        resetn = 1;
        @(posedge clk);
        #1;

        // Execute instructions 0-18
        for (i = 0; i < 19; i = i + 1) begin
            step();
        end

        // inst 19: j 50H -> jumps to addr 20
        step();
        $display("=== After j: PC = 0x%08X ===", cpu_pc);

        // inst 20: sra $13, $6, #3
        step();
        $display("=== After sra $13,$6,#3: PC = 0x%08X ===", cpu_pc);
        check_reg(5'd13, 32'hFFFFFFFC);

        // inst 21: ori $14, $6, #15
        step();
        $display("=== After ori $14,$6,#15: PC = 0x%08X ===", cpu_pc);
        check_reg(5'd14, 32'hFFFFFFEF);

        // inst 22: addi $15, $6, #1
        step();
        $display("=== After addi $15,$6,#1: PC = 0x%08X ===", cpu_pc);
        check_reg(5'd15, 32'hFFFFFFE3);

        $display("");
        $display("=== Verifying original instructions ===");
        check_reg(5'd1,  32'h00000001);
        check_reg(5'd2,  32'h00000010);
        check_reg(5'd3,  32'h00000011);
        check_reg(5'd4,  32'h00000004);
        check_reg(5'd5,  32'h0000000D);
        check_reg(5'd6,  32'hFFFFFFE2);
        check_reg(5'd7,  32'hFFFFFFF3);
        check_reg(5'd8,  32'h00000011);
        check_reg(5'd9,  32'h00000001);
        check_reg(5'd12, 32'h000C0000);

        $display("");
        $display("ALL TESTS PASSED!");
        $finish;
    end

    always #5 clk = ~clk;
endmodule
