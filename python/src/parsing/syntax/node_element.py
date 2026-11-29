from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..source import Source
    from ..bindings import PyASTNode


class INodeElement(ABC):
    """Base class for all Zig AST node wrappers."""

    @abstractmethod
    def __init__(self, parent: Optional[Source] = None) -> None:
        self._parent = parent

    def __repr__(self) -> str:
        return f"INodeElement.{self.__class__.__name__}"

    @property
    def parent(self) -> Optional[Source]:
        """The owning source, or None for a standalone declaration.

        .. versionadded:: 0.4.3
        """
        return self._parent

    @classmethod
    @abstractmethod
    def from_node(cls, node: PyASTNode, parent: Optional[Source] = None) -> INodeElement:
        raise NotImplementedError

    @staticmethod
    @abstractmethod
    def is_node_valid(node) -> bool:
        raise NotImplementedError
