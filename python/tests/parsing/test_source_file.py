from typing import cast
from pathlib import Path

from zyntex.parsing.syntax import FunctionDeclaration
from zyntex.parsing.source import Source, SourceFile


class TestSourceFile:

    def test_basic_usage(self):
        file = SourceFile(file_path=str(self.path_to_test_sources / "basic.zig"))
        assert isinstance(file, Source)
        assert isinstance(file.source, str)
        assert file.source == Path(file.path).read_bytes().decode("utf-8")
        assert file.parent is None
        assert file.path == str(self.path_to_test_sources / "basic.zig")
        assert len(file.content) == 1
        function_decl: FunctionDeclaration = cast(FunctionDeclaration, file.content[0])
        assert isinstance(function_decl.parent, SourceFile)
        assert function_decl.name == "testing"
        assert function_decl.is_public is False
        assert function_decl.body == "{}"

        assert function_decl.return_type == "void"

    @property
    def path_to_test_sources(self) -> Path:
        return Path(__file__).resolve().parent / "test_sources"
