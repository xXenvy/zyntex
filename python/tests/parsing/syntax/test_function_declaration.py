from typing import cast

from zyntex.parsing.syntax import FunctionDeclaration
from zyntex.parsing import SourceCode


class TestFunctionDeclaration:

    def test_public_function(self):
        code = SourceCode("pub fn testFunc() usize { return 10; }")
        assert len(code.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testFunc"
        assert function_decl.is_public is True
        assert function_decl.is_extern is False
        assert function_decl.is_export is False
        assert function_decl.body == "{ return 10; }"
        assert function_decl.params == []
        assert function_decl.return_type == "usize"

    def test_private_function(self):
        code = SourceCode("fn testFunc() void { const a = 10;\n_ = a; }")
        assert len(code.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testFunc"
        assert function_decl.is_public is False
        assert function_decl.is_extern is False
        assert function_decl.is_export is False
        assert function_decl.body == "{ const a = 10;\n_ = a; }"
        assert function_decl.params == []
        assert function_decl.return_type == "void"

    def test_function_params(self):
        code = SourceCode("""
fn testFunc(
    a: [:0]const u8,
    b: *const [2]u16,
    comptime c: struct { offset: usize },
) error{OutOfBounds}!?u16 {
    return if (c.offset < a.len) b.*[0] else error.OutOfBounds;
}
""".strip())
        assert code.errors == []
        assert len(code.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testFunc"
        assert function_decl.is_public is False
        assert function_decl.is_extern is False
        assert function_decl.is_export is False
        assert function_decl.body == (
            "{\n    return if (c.offset < a.len) b.*[0] else error.OutOfBounds;\n}"
        )

        assert function_decl.return_type == "error{OutOfBounds}!?u16"

        assert len(function_decl.params) == 3
        assert function_decl.params[0].name == "a"
        assert function_decl.params[1].name == "b"
        assert function_decl.params[2].name == "c"

        assert function_decl.params[0].is_comptime is False
        assert function_decl.params[0].type == "[:0]const u8"

        assert function_decl.params[1].is_comptime is False
        assert function_decl.params[1].type == "*const [2]u16"

        assert function_decl.params[2].is_comptime
        assert function_decl.params[2].type == "struct { offset: usize }"

    def test_function_extern(self):
        code = SourceCode("pub extern fn testing(a: *const u32) ?void;")
        assert len(code.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testing"
        assert function_decl.is_public is True
        assert function_decl.body is None
        assert function_decl.is_extern is True
        assert function_decl.is_export is False

        assert function_decl.return_type == "?void"

        assert len(function_decl.params) == 1
        assert function_decl.params[0].type == "*const u32"

    def test_function_export(self):
        code = SourceCode("pub export fn testExport() *void {}")
        assert len(code.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testExport"
        assert function_decl.is_public is True
        assert function_decl.body == "{}"
        assert function_decl.is_extern is False
        assert function_decl.is_export is True
        assert function_decl.return_type == "*void"
        assert len(function_decl.params) == 0
