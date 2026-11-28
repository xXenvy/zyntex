from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

from .bindings import ErrorReport, PyTranslationUnit, get_native_library
from .syntax import (
    INodeElement,
    FunctionDeclaration,
    VariableDeclaration,
    TestDeclaration,
    ComptimeBlock,
)

if TYPE_CHECKING:
    from .source_module import SourceModule


class Source(ABC):
    """Shared parsing and cached declarations for source text and files.

    .. versionadded:: 0.4.3
    """

    def __init__(self, lazy_parsing: bool = False, parent: Optional[SourceModule] = None) -> None:
        self._parent: Optional[SourceModule] = parent
        self._unit: Optional[PyTranslationUnit] = None
        self._content: Optional[list[INodeElement]] = None
        self._errors: Optional[list[ErrorReport]] = None

        if not lazy_parsing:
            self._unit = self._create_unit()

    @abstractmethod
    def _create_unit(self) -> PyTranslationUnit:
        raise NotImplementedError

    @property
    def source(self) -> str:
        """The original source text parsed by the translation unit.

        .. versionadded:: 0.4.3
        """
        return self.unit.source

    @property
    def parent(self) -> Optional[SourceModule]:
        """The owning module, or None for standalone source text or files. Read-only.

        .. versionadded:: 0.4.3
        """
        return self._parent

    @property
    def content(self) -> list[INodeElement]:
        """A list of top-level elements parsed from this source."""
        if self._content is None:
            self._content = []
            for node in self.unit.root_nodes():
                for node_type in self.types:
                    if node_type.is_node_valid(node):
                        self._content.append(node_type.from_node(node, parent=self))
        return self._content

    @property
    def errors(self) -> list[ErrorReport]:
        """A list of error reports that occurred while parsing this source."""
        if self._errors is None:
            self._errors = self.unit.errors()
        return self._errors

    @property
    def unit(self) -> PyTranslationUnit:
        """The parsed translation unit for this source.

        .. versionadded:: 0.1.3
        """
        if self._unit is None:
            self._unit = self._create_unit()
        return self._unit

    @property
    def types(self) -> tuple[type[INodeElement], ...]:
        """Supported top-level node element types."""
        return FunctionDeclaration, VariableDeclaration, TestDeclaration, ComptimeBlock


class SourceCode(Source):
    """Represents a parsed source code.

    Parses the given source text into a translation unit and provides
    access to recognized top-level node elements.

    Parameters
    ----------
    source:
        Source text to be parsed.
    lazy_parsing:
        If True, the underlying `PyTranslationUnit` will **not** be created
        during construction. Instead, parsing is deferred until the translation
        unit or other derived properties (like `.content`) are first accessed.

        .. versionadded:: 0.1.3
    """

    def __init__(self, source: str, lazy_parsing: bool = False) -> None:
        self._source = source
        super().__init__(lazy_parsing=lazy_parsing)

    def __repr__(self) -> str:
        return f"SourceCode(size={len(self._source)})"

    def _create_unit(self) -> PyTranslationUnit:
        return PyTranslationUnit.from_source(lib=get_native_library(), source=self._source)


class SourceFile(Source):
    """Represents a parsed source file.

    Parses the given file into a translation unit and provides
    access to recognized top-level node elements.

    Parameters
    ----------
    file_path:
        Path to the Zig source file to parse.
    lazy_parsing:
        If True, the underlying `PyTranslationUnit` will **not** be created
        during construction. Instead, parsing is deferred until the translation
        unit or other derived properties (like `.content`) are first accessed.

        .. versionadded:: 0.1.3
    parent:
        Owning module, or None for a standalone file.

        .. versionadded:: 0.4.3
    """

    def __init__(
            self,
            file_path: str,
            lazy_parsing: bool = False,
            parent: Optional[SourceModule] = None,
    ) -> None:
        self._file_path = file_path
        super().__init__(lazy_parsing=lazy_parsing, parent=parent)

    def __repr__(self) -> str:
        return f"SourceFile(path={self.path})"

    @property
    def path(self) -> str:
        """The parsed file path."""
        return self._file_path

    def _create_unit(self) -> PyTranslationUnit:
        return PyTranslationUnit.from_path(lib=get_native_library(), path=self._file_path)
