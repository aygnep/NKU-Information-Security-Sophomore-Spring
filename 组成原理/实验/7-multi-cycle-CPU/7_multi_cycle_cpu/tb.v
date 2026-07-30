`timescale 1ns / 1ps

////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer:
//
// Create Date:   11:13:38 04/23/2016
// Design Name:   multi_cycle_cpu
// Module Name:   F:/new_lab/7_multi_cycle_cpu/tb.v
// Project Name:  multi_cycle_cpu
// Target Device:  
// Tool versions:  
// Description: 
//
// Verilog Test Fixture created by ISE for module: multi_cycle_cpu
//
// Dependencies:
// 
// Revision:
// Revision 0.01 - File Created
// Additional Comments:
// 
////////////////////////////////////////////////////////////////////////////////

module tb;

    // Inputs
    reg clk;
    reg resetn;
    reg [4:0] rf_addr;
    reg [31:0] mem_addr;

    // Outputs
    wire [31:0] rf_data;
    wire [31:0] mem_data;
    wire [31:0] IF_pc;
    wire [31:0] IF_inst;
    wire [31:0] ID_pc;
    wire [31:0] EXE_pc;
    wire [31:0] MEM_pc;
    wire [31:0] WB_pc;
    wire [31:0] display_state;

    // Instantiate the Unit Under Test (UUT)
    multi_cycle_cpu uut (
        .clk(clk), 
        .resetn(resetn), 
        .rf_addr(rf_addr), 
        .mem_addr(mem_addr), 
        .rf_data(rf_data), 
        .mem_data(mem_data), 
        .IF_pc(IF_pc), 
        .IF_inst(IF_inst), 
        .ID_pc(ID_pc), 
        .EXE_pc(EXE_pc), 
        .MEM_pc(MEM_pc), 
        .WB_pc(WB_pc), 
        .display_state(display_state)
    );

    initial begin
        // Initialize Inputs
        clk = 0;
        resetn = 0;
        rf_addr = 0;
        mem_addr = 32'h0000001c;

        // Wait 100 ns for global reset to finish
        #100;
        resetn = 1;

        // Keep the display memory port on the lab's key checkpoint:
        // Mem[0x1c] should become 0x00000011 after the store at PC=0x2c.
        #3000;
        if (mem_data !== 32'h00000011) begin
            $display("ERROR: Mem[0x1c] = %h, expected 00000011", mem_data);
            $stop;
        end
        $display("PASS: Mem[0x1c] = %h", mem_data);

        // Show several final register checkpoints for waveform screenshots.
        rf_addr = 5'd18; #100;
        rf_addr = 5'd19; #100;
        rf_addr = 5'd20; #100;
        rf_addr = 5'd21; #100;
        rf_addr = 5'd22; #100;
        $stop;
    end
   always #5 clk=~clk;
endmodule

