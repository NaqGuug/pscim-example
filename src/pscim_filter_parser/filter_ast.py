from dataclasses import dataclass
from typing import NamedTuple

from pyparsing import ParseResults

type Filter = AttrExp | ValuePath | LogExp | NotExp


class AttrPath(NamedTuple):
    name: str
    sub_attr: str | None = None
    urn: str | None = None

    def __str__(self):
        urn = self.urn + ":" if self.urn else ""
        sub_attr = "." + self.sub_attr if self.sub_attr else ""
        return urn + self.name + sub_attr

    @staticmethod
    def from_group(group: ParseResults) -> AttrPath:
        return AttrPath(
            name=group["attrName"],
            sub_attr=group.get("subAttr"),
            urn=group.get("URN"),
        )


@dataclass(frozen=True, slots=True)
class ValuePath:
    attr_path: AttrPath
    sub_filter: Filter | None = None

    @staticmethod
    def parse(tokens: ParseResults) -> ValuePath:
        group = tokens[0]
        return ValuePath(
            attr_path=AttrPath.from_group(group),
            sub_filter=group.get("subFilter")
        )


@dataclass(frozen=True, slots=True)
class AttrExp:
    target: ValuePath
    op: str
    value: object | None = None

    @staticmethod
    def parse(tokens: ParseResults) -> AttrExp:
        group = tokens[0]
        target: ValuePath = group.get("valuePath") or ValuePath(
            attr_path=AttrPath.from_group(group),
            sub_filter=None
        )
        return AttrExp(
            target=target,
            op=group["op"],
            value=group.get("value")
        )


@dataclass(frozen=True, slots=True)
class LogExp:
    op: str
    left: Filter
    right: Filter

    @staticmethod
    def parse(tokens: ParseResults) -> Filter:
        flat = tokens[0]
        items = iter(flat)
        node: Filter = next(items)
        for op in items:
            rhs = next(items)
            node = LogExp(op=op, left=node, right=rhs)
        return node


@dataclass(frozen=True, slots=True)
class NotExp:
    operand: Filter

    @staticmethod
    def parse(tokens: ParseResults) -> NotExp:
        _, operand = tokens[0]
        return NotExp(operand=operand)
