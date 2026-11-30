const GenericSlice = @import("../src/c_api.zig").GenericSlice;

pub const ErrorReport = extern struct {
    tag_index: u32,
    is_note: bool,
    token_is_prev: bool,
    token_index: u32,
};

pub const ASTNode = extern struct {
    index: u32,
    tag_index: u32,
    main_token: u32,
};

pub const ASTToken = extern struct {
    tag_index: u32,
    start: u32,
};

pub const NodeLocation = extern struct {
    start_line: usize,
    end_line: usize,
    start_column: usize,
    end_column: usize,
};

pub const NodeParam = extern struct {
    name: GenericSlice,
    type: GenericSlice,
    is_comptime: bool,
    is_noalias: bool,
};
