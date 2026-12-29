module arbiter (
    input  logic       clk,
    input  logic       rst_n,

    input  logic [3:0] req,
    input  logic       advance,

    output logic [3:0] grant
);

logic [1:0] rr_ptr;
logic       locked;
logic [3:0] locked_grant;
always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        rr_ptr <= 2'd0;
    end
 else if (advance) begin
        case (grant)
            4'b0001: rr_ptr <= 2'd1;
            4'b0010: rr_ptr <= 2'd2;
            4'b0100: rr_ptr <= 2'd3;
            4'b1000: rr_ptr <= 2'd0;
            default: rr_ptr <= rr_ptr;
        endcase
    end
end
always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        locked       <= 1'b0;
        locked_grant <= 4'b0000;
    end
    else if (advance) begin
        locked       <= 1'b0;
        locked_grant <= 4'b0000;
    end
    else if (!locked && (grant != 4'b0000)) begin
        locked       <= 1'b1;
        locked_grant <= grant;
    end
end
always_comb begin
    grant = 4'b0000;
 if (locked) begin
        grant = locked_grant;
    end
    else begin
case (rr_ptr)
    2'd0: begin
        if      (req[0]) grant = 4'b0001;
        else if (req[1]) grant = 4'b0010;
        else if (req[2]) grant = 4'b0100;
        else if (req[3]) grant = 4'b1000;
    end

    2'd1: begin
        if      (req[1]) grant = 4'b0010;
        else if (req[2]) grant = 4'b0100;
        else if (req[3]) grant = 4'b1000;
        else if (req[0]) grant = 4'b0001;
    end

    2'd2: begin
        if      (req[2]) grant = 4'b0100;
        else if (req[3]) grant = 4'b1000;
        else if (req[0]) grant = 4'b0001;
        else if (req[1]) grant = 4'b0010;
    end

    2'd3: begin
        if      (req[3]) grant = 4'b1000;
        else if (req[0]) grant = 4'b0001;
        else if (req[1]) grant = 4'b0010;
        else if (req[2]) grant = 4'b0100;
    end
endcase
end
end
endmodule
