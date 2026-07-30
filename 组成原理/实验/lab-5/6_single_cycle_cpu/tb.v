`timescale 1ns / 1ps
//*************************************************************************
//   > File: tb.v
//   > Desc: Testbench for single cycle CPU with SUB and BGTZ instructions
//   > Author: Claude
//   > Date: 2026-05-21
//*************************************************************************
module tb;
    reg clk;
    reg resetn;

    // Display ports
    reg  [ 4:0] rf_addr;
    reg  [31:0] mem_addr;
    wire [31:0] rf_data;
    wire [31:0] mem_data;
    wire [31:0] cpu_pc;
    wire [31:0] cpu_inst;

    // DUT instantiation
    single_cycle_cpu cpu(
        .clk      (clk     ),
        .resetn   (resetn  ),
        .rf_addr  (rf_addr ),
        .mem_addr (mem_addr),
        .rf_data  (rf_data ),
        .mem_data (mem_data),
        .cpu_pc   (cpu_pc  ),
        .cpu_inst (cpu_inst)
    );

    // Clock generation (10ns period)
    initial clk = 1'b0;
    always #5 clk = ~clk;

    // Test sequence
    integer cycle_count;
    integer fib_result;

    initial begin
        $display("========================================");
        $display("Single Cycle CPU Testbench");
        $display("Testing SUB and BGTZ instructions");
        $display("========================================");

        // Initialize
        resetn = 1'b0;
        rf_addr = 5'd0;
        mem_addr = 32'd0;
        cycle_count = 0;

        // Reset for 2 cycles
        @(posedge clk);
        @(posedge clk);
        resetn = 1'b1;
        $display("Reset released at cycle %0d", cycle_count);

        // Run for enough cycles to complete Fibonacci calculation
        // Original code: ~19 cycles
        // Fibonacci code: ~80 cycles (10 iterations * 8 instructions)
        repeat(200) begin
            @(posedge clk);
            cycle_count = cycle_count + 1;

            // Monitor key signals
            if (cpu_pc >= 32'h4C && cpu_pc <= 32'h74) begin
                $display("Cycle %3d: PC=%H, Inst=%H", cycle_count, cpu_pc, cpu_inst);
            end
        end

        // Check results
        $display("\n========================================");
        $display("Simulation Results:");
        $display("========================================");

        // Read register values after Fibonacci calculation
        rf_addr = 5'd1;
        #1;
        $display("Register $1  = %0d (0x%H)", rf_data, rf_data);

        rf_addr = 5'd2;
        #1;
        $display("Register $2  = %0d (0x%H)", rf_data, rf_data);

        rf_addr = 5'd3;
        #1;
        $display("Register $3  = %0d (0x%H)", rf_data, rf_data);

        rf_addr = 5'd5;
        #1;
        $display("Register $5  = %0d (0x%H)", rf_data, rf_data);

        // Check memory for Fibonacci result
        mem_addr = 32'h20;
        #1;
        fib_result = mem_data;
        $display("\nMemory[0x20] = %0d (0x%H) - Fib(10) result", mem_data, mem_data);

        // Verify SUB instruction worked (register $3 should be 0 after loop)
        rf_addr = 5'd3;
        #1;
        if (rf_data == 32'd0) begin
            $display("SUB instruction: PASS (counter decremented to 0)");
        end else begin
            $display("SUB instruction: FAIL (counter = %0d)", rf_data);
        end

        // Verify BGTZ instruction worked (loop completed correctly)
        if (fib_result == 32'd55) begin
            $display("BGTZ instruction: PASS (loop completed, Fib(10)=55)");
        end else begin
            $display("BGTZ instruction: FAIL (Fib(10)=%0d, expected 55)", fib_result);
        end

        // Check other memory locations from original code
        mem_addr = 32'h14;
        #1;
        $display("\nMemory[0x14] = %0d (0x%H) - from SUBU", mem_data, mem_data);

        mem_addr = 32'h1C;
        #1;
        $display("Memory[0x1C] = %0d (0x%H) - from XOR", mem_data, mem_data);

        mem_addr = 32'h10;
        #1;
        $display("Memory[0x10] = %0d (0x%H) - from SRL", mem_data, mem_data);

        $display("\n========================================");
        if (fib_result == 32'd55) begin
            $display("TEST PASSED: Fibonacci calculation correct!");
        end else begin
            $display("TEST FAILED: Fibonacci result incorrect!");
        end
        $display("========================================");

        $finish;
    end

    // Optional: dump waveforms
    initial begin
        $dumpfile("cpu_tb.vcd");
        $dumpvars(0, tb);
    end
endmodule
