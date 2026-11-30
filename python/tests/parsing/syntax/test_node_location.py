from typing import cast

from zyntex.parsing import NodeLocation, SourceCode
from zyntex.parsing.syntax import (
    ComptimeBlock,
    FunctionDeclaration,
    TestDeclaration,
    VariableDeclaration,
)


class TestNodeLocation:

    def test_parsed_declaration_locations(self):
        code = SourceCode("""
// Leading comment.
  pub const count = 42;

/// Function documentation.
    pub extern fn testing() void;
test "example" {}
 comptime {}
""", lazy_parsing=True)
        assert code.errors == []
        assert len(code.content) == 4

        for declaration, expected in zip(code.content, ((3, 3), (6, 5), (7, 1), (8, 2))):
            location = declaration.location
            assert isinstance(location, NodeLocation)
            assert location.line == expected[0]
            assert location.column == expected[1]
            assert declaration.location is location

    def test_utf8_columns_and_windows_line_endings(self):
        code = SourceCode('const text = "\u0105"; test {}\r\n\tcomptime {}')
        assert code.errors == []
        assert len(code.content) == 3

        for declaration, expected in zip(code.content, ((1, 1), (1, 20), (2, 2))):
            location = declaration.location
            assert location.line == expected[0]
            assert location.column == expected[1]

    def test_from_node_keeps_original_location_after_editing(self):
        code = SourceCode("\n  const count = 42;")
        node = code.unit.root_nodes()[0]
        declaration = VariableDeclaration.from_node(node)
        assert declaration.parent is None
        declaration.name = "longer_name"
        declaration.is_public = True

        assert node.location.line == 2
        assert node.location.column == 3
        assert declaration.location.line == 2
        assert declaration.location.column == 3

        parsed = cast(VariableDeclaration, code.content[0])
        assert parsed.location.line == declaration.location.line
        assert parsed.location.column == declaration.location.column

    def test_manually_constructed_declarations_have_no_location(self):
        assert VariableDeclaration(name="count", value="42", type_hint=None).location is None
        assert FunctionDeclaration(name="testing", body="{}", return_type="void").location is None
        assert TestDeclaration(name=None, body="{}").location is None
        assert ComptimeBlock(body="{}").location is None

    def test_location_can_be_provided_in_constructor(self):
        location = NodeLocation(line=2, column=3)
        declarations = (
            VariableDeclaration(name="count", value="42", type_hint=None, location=location),
            FunctionDeclaration(name="testing", body="{}", return_type="void", location=location),
            TestDeclaration(name=None, body="{}", location=location),
            ComptimeBlock("{}", location, None),
        )

        for declaration in declarations:
            assert declaration.location is location
