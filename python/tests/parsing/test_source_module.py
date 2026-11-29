from zyntex.parsing import SourceFile, SourceModule
from pathlib import Path


class TestSourceModule:

    def test_basic_usage(self):
        module = SourceModule(dir_path=str(self.path_to_test_sources / "test_module"))
        assert not hasattr(module, "parent")
        files = module.files
        assert isinstance(files, list)
        assert len(files) == 2
        assert files[0].path == str(self.path_to_test_sources / "test_module" / "src.zig")
        assert files[1].path == str(self.path_to_test_sources / "test_module" / "inside" / "src2.zig")
        assert isinstance(files[0].parent, SourceModule)
        assert isinstance(files[1].parent, SourceModule)
        assert len(files[0].content) == 1
        assert isinstance(files[0].content[0].parent, SourceFile)
        assert isinstance(files[0].content[0].parent.parent, SourceModule)

    def test_threading_usage(self):
        module = SourceModule(
            dir_path=str(self.path_to_test_sources / "test_module"), use_threading=True
        )
        files = module.files
        assert isinstance(files, list)
        assert len(files) == 2
        assert files[0].path == str(self.path_to_test_sources / "test_module" / "src.zig")
        assert files[1].path == str(self.path_to_test_sources / "test_module" / "inside" / "src2.zig")
        assert isinstance(files[0].parent, SourceModule)
        assert isinstance(files[1].parent, SourceModule)
        assert len(files[1].content) == 1
        assert isinstance(files[1].content[0].parent, SourceFile)
        assert isinstance(files[1].content[0].parent.parent, SourceModule)

    @property
    def path_to_test_sources(self) -> Path:
        return Path(__file__).resolve().parent / "test_sources"
