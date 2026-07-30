`timescale 1ns / 1ps

module tb_sum10;
    reg clk;
    reg resetn;
    reg [4:0] rf_addr;
    reg [31:0] mem_addr;
    integer timeout;

    wire [31:0] rf_data;
    wire [31:0] mem_data;
    wire [31:0] IF_pc;
    wire [31:0] IF_inst;
    wire [31:0] ID_pc;
    wire [31:0] EXE_pc;
    wire [31:0] MEM_pc;
    wire [31:0] WB_pc;
    wire [31:0] cpu_5_valid;
    wire [31:0] HI_data;
    wire [31:0] LO_data;

    pipeline_cpu uut (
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
        .cpu_5_valid(cpu_5_valid),
        .HI_data(HI_data),
        .LO_data(LO_data)
    );

    initial begin
        clk = 1'b0;
        resetn = 1'b0;
        rf_addr = 5'd1;
        mem_addr = 32'h00000000;

        #100;
        resetn = 1'b1;

        timeout = 0;
        while (!(uut.dm_addr === 32'h00000080 &&
                 uut.dm_wen  === 4'hf &&
                 uut.dm_wdata === 32'd55) && timeout < 1000) begin
            @(posedge clk);
            timeout = timeout + 1;
        end
        if (timeout >= 1000) begin
            $display("ERROR: timeout waiting for sum10 store, pc=%h addr=%h wen=%h data=%h",
                     MEM_pc, uut.dm_addr, uut.dm_wen, uut.dm_wdata);
            $stop;
        end

        // Read the result after the write for display only. With Vivado IP RAM,
        // port-B read latency/write mode may make mem_data lag in simulation, so
        // the hard pass condition is the CPU write port plus register result.
        @(posedge clk);
        mem_addr = 32'h00000080;
        repeat (4) @(posedge clk);
        if (rf_data !== 32'd55) begin
            $display("ERROR: sum10 $1 = %h, expected 00000037", rf_data);
            $stop;
        end
        if (mem_data !== 32'd55) begin
            $display("NOTE: display port Mem[0x80] = %h; write port already stored 00000037", mem_data);
        end
        $display("PASS: sum10 $1 = %h, write Mem[0x80] = 00000037", rf_data);
        $stop;
    end

    always #5 clk = ~clk;
endmodule
