module router #(
    parameter int DATA_WIDTH = 32
)(
    input  logic clk,
    input  logic rst_n,

    input  logic [DATA_WIDTH-1:0] in_data [4],
    input  logic [3:0]            in_valid,
    output logic [3:0]            in_ready,

    output logic [DATA_WIDTH-1:0] out_data [4],
    output logic [3:0]            out_valid,
    input  logic [3:0]            out_ready
);


logic [DATA_WIDTH-1:0] fifo_rd_data [4];
logic [DATA_WIDTH-1:0] fifo_head_data [4];
logic [3:0] fifo_full;
logic [3:0] fifo_empty;
logic [3:0] fifo_rd_en;
logic [1:0] fifo_dest [4];
logic [3:0] out_req [4];
logic [3:0] out_grant [4];
logic [3:0] out_advance;

genvar d;

generate
    for (d = 0; d < 4; d++) begin : gen_dest
      assign fifo_dest[d] = fifo_head_data[d][DATA_WIDTH-1 -: 2];        
    end
endgenerate

genvar i;

generate
    for (i = 0; i < 4; i++) begin : gen_input_fifo
        fifo #(
            .DATA_WIDTH(DATA_WIDTH),
            .DEPTH(4)
        ) input_fifo (
            .clk     (clk),
            .rst_n   (rst_n),
            .wr_data (in_data[i]),
            .wr_en   (in_valid[i] && in_ready[i]),
            .rd_data (fifo_rd_data[i]),
            .head_data (fifo_head_data[i]),            
            .rd_en   (fifo_rd_en[i]),
            .full    (fifo_full[i]),
            .empty   (fifo_empty[i])
        );
    end
endgenerate
assign in_ready = ~fifo_full;

integer o;
integer j;
integer k;

always_comb begin
    for (o = 0; o < 4; o++) begin
        out_req[o] = 4'b0000;

        for (j = 0; j < 4; j++) begin
            if (!fifo_empty[j] && fifo_dest[j] == o[1:0]) begin
                out_req[o][j] = 1'b1;
            end
        end
    end
end

genvar a;

generate
    for (a = 0; a < 4; a++) begin : gen_output_arbiter
        arbiter output_arbiter (
            .clk     (clk),
            .rst_n   (rst_n),
            .req     (out_req[a]),
            .advance (out_advance[a]),
            .grant   (out_grant[a])
        );
    end
endgenerate

always_comb begin
    out_valid   = 4'b0000;
    out_advance = 4'b0000;
    fifo_rd_en  = 4'b0000;

    for (k = 0; k < 4; k++) begin
        out_data[k] = '0;
    case (out_grant[k])
    4'b0001: begin
        out_data[k]  = fifo_head_data[0];
        out_valid[k] = 1'b1;
    end

    4'b0010: begin
        out_data[k]  = fifo_head_data[1];
        out_valid[k] = 1'b1;
    end

    4'b0100: begin
        out_data[k]  = fifo_head_data[2];
        out_valid[k] = 1'b1;
    end

    4'b1000: begin
        out_data[k]  = fifo_head_data[3];
        out_valid[k] = 1'b1;
    end

    default: begin
        out_data[k]  = '0;
        out_valid[k] = 1'b0;
    end
endcase

if (out_valid[k] && out_ready[k]) begin
    out_advance[k] = 1'b1;

    case (out_grant[k])
        4'b0001: fifo_rd_en[0] = 1'b1;
        4'b0010: fifo_rd_en[1] = 1'b1;
        4'b0100: fifo_rd_en[2] = 1'b1;
        4'b1000: fifo_rd_en[3] = 1'b1;
        default: ;
    endcase
end
    end

end
endmodule
