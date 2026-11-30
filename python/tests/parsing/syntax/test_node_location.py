from typing import cast

from zyntex.parsing import SourceCode
from zyntex.parsing.bindings import NodeLocation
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
  pub const count = 42; // Trailing comment.

/// Function documentation.
    pub fn testing() void {
        const text = "hello";
    }
test "example" {}
 comptime {}
""", lazy_parsing=True)
        assert code.errors == []
        assert len(code.content) == 4

        expected_ranges = (
            ((3, 3), (3, 23)),
            ((6, 5), (8, 6)),
            ((9, 1), (9, 18)),
            ((10, 2), (10, 13)),
        )
        for declaration, (start, end) in zip(code.content, expected_ranges):
            location = declaration.location
            assert isinstance(location, NodeLocation)
            assert location.start_line == start[0]
            assert location.start_column == start[1]
            assert location.end_line == end[0]
            assert location.end_column == end[1]
            assert declaration.location is location

    def test_utf8_columns_and_windows_line_endings(self):
        code = SourceCode('const text = "\u0105"; test {}\r\n\tcomptime {}')
        assert code.errors == []
        assert len(code.content) == 3

        expected_ranges = (((1, 1), (1, 18)), ((1, 20), (1, 27)), ((2, 2), (2, 13)))
        for declaration, (start, end) in zip(code.content, expected_ranges):
            location = declaration.location
            assert location.start_line == start[0]
            assert location.start_column == start[1]
            assert location.end_line == end[0]
            assert location.end_column == end[1]

    def test_from_node_keeps_original_location_after_editing(self):
        code = SourceCode("\n  const count = 42;")
        node = code.unit.root_nodes()[0]
        declaration = VariableDeclaration.from_node(node)
        assert declaration.parent is None
        declaration.name = "longer_name"
        declaration.is_public = True

        parsed = cast(VariableDeclaration, code.content[0])
        for location in (node.location, declaration.location, parsed.location):
            assert location.start_line == 2
            assert location.start_column == 3
            assert location.end_line == 2
            assert location.end_column == 19

    def test_manually_constructed_declarations_have_no_location(self):
        assert VariableDeclaration(name="count", value="42", type_hint=None).location is None
        assert FunctionDeclaration(name="testing", body="{}", return_type="void").location is None
        assert TestDeclaration(name=None, body="{}").location is None
        assert ComptimeBlock(body="{}").location is None

    def test_location_can_be_provided_in_constructor(self):
        location = NodeLocation(start_line=2, end_line=2, start_column=3, end_column=19)
        declarations = (
            VariableDeclaration(name="count", value="42", type_hint=None, location=location),
            FunctionDeclaration(name="testing", body="{}", return_type="void", location=location),
            TestDeclaration(name=None, body="{}", location=location),
            ComptimeBlock("{}", location, None),
        )

        for declaration in declarations:
            assert declaration.location is location
