from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional, Union

from ..bindings import NodeLocation
from .lazy_init import LazyInit, lazy_invoke

if TYPE_CHECKING:
    from ..source import Source
    from ..bindings import PyASTNode


class INodeElement(ABC):
    """Base class for all Zig AST node wrappers."""

    @abstractmethod
    def __init__(
            self,
            location: Union[NodeLocation, None, LazyInit] = None,
            parent: Optional[Source] = None,
    ) -> None:
        self._location = location
        self._parent = parent

    def __repr__(self) -> str:
        return f"INodeElement.{self.__class__.__name__}"

    @property
    def parent(self) -> Optional[Source]:
        """The owning source, or None for a standalone declaration.

        .. versionadded:: 0.4.3
        """
        return self._parent

    @property
    @lazy_invoke
    def location(self) -> Optional[NodeLocation]:
        """The source range of the declaration, as a `NodeLocation`.

        ``start_line`` and ``start_column`` are inclusive; ``end_line`` and
        ``end_column`` are exclusive. Lines and UTF-8 byte columns are 1-based.
        Defaults to None for declarations constructed manually unless supplied
        in the constructor. Editing a declaration does not change its location.

        .. versionadded:: 0.4.3
        """
        assert isinstance(self._location, LazyInit)
        self._location = self._location.node.location
        return self._location

    @classmethod
    @abstractmethod
    def from_node(cls, node: PyASTNode, parent: Optional[Source] = None) -> INodeElement:
        raise NotImplementedError

    @staticmethod
    @abstractmethod
    def is_node_valid(node) -> bool:
        raise NotImplementedError
