from dataclasses import dataclass


class Node:
    """The parent of all parts."""


@dataclass
class Number(Node):
    value: float


@dataclass
class Name(Node):
    name: str


@dataclass
class BinOp(Node):
    left: Node
    operator: str
    right: Node
