module fifo #(
    parameter int DATA_WIDTH = 32,
    parameter int DEPTH = 4
)(
    input  logic                  clk,
    input  logic                  rst_n,

    input  logic [DATA_WIDTH-1:0] wr_data,
    input  logic                  wr_en,

    output logic [DATA_WIDTH-1:0] rd_data,
    output logic [DATA_WIDTH-1:0] head_data,
    input  logic                  rd_en,

    output logic                  full,
    output logic                  empty
);

logic [DATA_WIDTH-1:0] mem [0:DEPTH-1];
logic [$clog2(DEPTH)-1:0] wr_ptr;
logic [$clog2(DEPTH)-1:0] rd_ptr;

localparam int COUNT_WIDTH = $clog2(DEPTH + 1);
logic [COUNT_WIDTH-1:0] count;
assign empty = (count == 0);
assign full = (count == COUNT_WIDTH'(DEPTH));
assign head_data = empty ? '0 : mem[rd_ptr];
always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        wr_ptr  <= '0;
        rd_ptr  <= '0;
        count   <= '0;
        rd_data <= '0;
    end
    else begin
        if (wr_en && !full) begin
            mem[wr_ptr] <= wr_data;
            wr_ptr <= wr_ptr + 1'b1;
        end
       
        if (rd_en && !empty) begin
        rd_data <= mem[rd_ptr];
        rd_ptr <= rd_ptr + 1'b1;
        
        end
    
    case ({wr_en && !full, rd_en && !empty})
    2'b10: count <= count + 1'b1;
    2'b01: count <= count - 1'b1;
    default: ;
    endcase 
    
   end
end
endmodule 
