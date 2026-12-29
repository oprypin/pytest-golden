from __future__ import annotations

from collections.abc import Callable, MutableMapping, MutableSequence
from typing import Any

import ruamel.yaml
from ruamel.yaml import scalarstring

UserType = Any
YamlType = Any

_safe = ruamel.yaml.YAML(typ="safe", pure=True)
_rt = ruamel.yaml.YAML(typ="rt", pure=True)


def register_class(cls: type) -> None:
    _safe.register_class(cls)
    _rt.register_class(cls)


def add_representer(
    data_type: type, representer: Callable[[ruamel.yaml.BaseRepresenter, UserType], YamlType]
) -> None:
    _safe.representer.add_representer(data_type, representer)
    _rt.representer.add_representer(data_type, representer)


def add_multi_representer(
    base_data_type: type,
    multi_representer: Callable[[ruamel.yaml.BaseRepresenter, UserType], YamlType],
) -> None:
    _safe.representer.add_multi_representer(base_data_type, multi_representer)
    _rt.representer.add_multi_representer(base_data_type, multi_representer)


def add_constructor(
    tag: str, constructor: Callable[[ruamel.yaml.BaseConstructor, YamlType], UserType]
) -> None:
    _safe.constructor.add_constructor(tag, constructor)
    _rt.constructor.add_constructor(tag, constructor)


def add_multi_constructor(
    tag_prefix: str,
    multi_constructor: Callable[[ruamel.yaml.BaseConstructor, str, YamlType], UserType],
) -> None:
    _safe.constructor.add_multi_constructor(tag_prefix, multi_constructor)
    _rt.constructor.add_multi_constructor(tag_prefix, multi_constructor)


def _prepare_for_output(d: MutableMapping | MutableSequence) -> None:
    # Older ruamel.yaml versions drop the custom scalar rules when walk_tree recurses.
    items = d.items() if isinstance(d, MutableMapping) else enumerate(d)
    for key, value in items:
        if isinstance(value, str):
            # Literal blocks normalize line endings, so escape carriage returns instead.
            if "\r" in value:
                d[key] = scalarstring.DoubleQuotedScalarString(value)
            elif "\n" in value:
                d[key] = scalarstring.LiteralScalarString(value)
        elif isinstance(value, (MutableMapping, MutableSequence)):
            _prepare_for_output(value)
