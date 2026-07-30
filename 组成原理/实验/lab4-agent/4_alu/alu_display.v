//*************************************************************************
//   > 文件名: alu_display.v
//   > 描述  ：ALU显示模块，连接FPGA板上的IO接口和触摸屏
//             操作码通过4位拨码开关直接控制（4位二进制编码）
//   > 作者  : LOONGSON
//   > 日期  : 2016-04-14
//*************************************************************************
module alu_display(
    input clk,
    input resetn,    // 后缀"n"表示低电平有效

    // 拨码开关，用于选择输入数据
    input [1:0] input_sel, // 10:输入为源操作数1(alu_src1)
                           // 11:输入为源操作数2(alu_src2)

    // 拨码开关，用于ALU操作码控制（4位二进制编码）
    input [3:0] sw,        // sw[3:0] -> alu_control

    // 触摸屏接口，无需修改
    output lcd_rst,
    output lcd_cs,
    output lcd_rs,
    output lcd_wr,
    output lcd_rd,
    inout[15:0] lcd_data_io,
    output lcd_bl_ctr,
    inout ct_int,
    inout ct_sda,
    output ct_scl,
    output ct_rstn
    );
//-----{实例化ALU模块}begin
    wire  [3:0]  alu_control;  // ALU控制信号（4位二进制编码，来自拨码开关）
    reg   [31:0] alu_src1;     // ALU操作数1
    reg   [31:0] alu_src2;     // ALU操作数2
    wire  [31:0] alu_result;   // ALU结果
    assign alu_control = sw;   // 操作码直接由拨码开关控制
    alu alu_module(
        .alu_control(alu_control),
        .alu_src1   (alu_src1   ),
        .alu_src2   (alu_src2   ),
        .alu_result (alu_result )
    );
//-----{实例化ALU模块}end

//---------------------{实例化触摸屏模块}begin--------------------//
    reg         display_valid;
    reg  [39:0] display_name;
    reg  [31:0] display_value;
    wire [5 :0] display_number;
    wire        input_valid;
    wire [31:0] input_value;

    lcd_module lcd_module(
        .clk            (clk           ),   //10Mhz
        .resetn         (resetn        ),

        .display_valid  (display_valid ),
        .display_name   (display_name  ),
        .display_value  (display_value ),
        .display_number (display_number),
        .input_valid    (input_valid   ),
        .input_value    (input_value   ),

        .lcd_rst        (lcd_rst       ),
        .lcd_cs         (lcd_cs        ),
        .lcd_rs         (lcd_rs        ),
        .lcd_wr         (lcd_wr        ),
        .lcd_rd         (lcd_rd        ),
        .lcd_data_io    (lcd_data_io   ),
        .lcd_bl_ctr     (lcd_bl_ctr    ),
        .ct_int         (ct_int        ),
        .ct_sda         (ct_sda        ),
        .ct_scl         (ct_scl        ),
        .ct_rstn        (ct_rstn       )
    );
//---------------------{实例化触摸屏模块}end----------------------//

//-----{从触摸屏读取输入}begin
    // 操作码由拨码开关sw[3:0]直接控制，不再通过LCD输入

    always @(posedge clk)
    begin
        if (!resetn)
            alu_src1 <= 32'd0;
        else if (input_valid && input_sel==2'b10)
            alu_src1 <= input_value;
    end

    always @(posedge clk)
    begin
        if (!resetn)
            alu_src2 <= 32'd0;
        else if (input_valid && input_sel==2'b11)
            alu_src2 <= input_value;
    end
//-----{从触摸屏读取输入}end

//-----{向触摸屏输出显示}begin
// 显示条目编号1~4：
//   1: SRC_1  — 操作数1
//   2: SRC_2  — 操作数2
//   3: CONTR  — 控制信号（4位，来自拨码开关）
//   4: RESUL  — ALU结果（当前选中运算）
    always @(posedge clk)
    begin
        case(display_number)
            6'd1 :
            begin
                display_valid <= 1'b1;
                display_name  <= "SRC_1";
                display_value <= alu_src1;
            end
            6'd2 :
            begin
                display_valid <= 1'b1;
                display_name  <= "SRC_2";
                display_value <= alu_src2;
            end
            6'd3 :
            begin
                display_valid <= 1'b1;
                display_name  <= "CONTR";
                display_value <= {28'd0, alu_control};
            end
            6'd4 :
            begin
                display_valid <= 1'b1;
                display_name  <= "RESUL";
                display_value <= alu_result;
            end
            default :
            begin
                display_valid <= 1'b0;
                display_name  <= 40'd0;
                display_value <= 32'd0;
            end
        endcase
    end
//-----{向触摸屏输出显示}end
endmodule
