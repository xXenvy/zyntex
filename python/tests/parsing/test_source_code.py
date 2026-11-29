from typing import cast

import pytest

from zyntex.parsing.syntax import FunctionDeclaration
from zyntex.parsing.source import Source, SourceCode


class TestSourceCode:

    def test_basic_usage(self):
        code = SourceCode("fn testing() void {}")
        assert isinstance(code, Source)
        assert isinstance(code.source, str)
        assert code.source == "fn testing() void {}"
        assert code.parent is None
        assert len(code.content) == 1
        assert isinstance(code.content, list)
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])
        assert isinstance(function_decl.parent, SourceCode)
        assert function_decl.name == "testing"
        assert function_decl.is_public is False
        assert function_decl.body == "{}"

        assert function_decl.return_type == "void"

    def test_parent_is_read_only(self):
        code = SourceCode("fn testing() void {}")
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, code.content[0])

        with pytest.raises(AttributeError):
            code.parent = None
        with pytest.raises(AttributeError):
            function_decl.parent = None

        assert code.parent is None
        assert isinstance(function_decl.parent, SourceCode)
