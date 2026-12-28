"""Tests that the CLI imports and its annotations resolve on every Python version."""

import sys
import types
import typing
import unittest

for _name in ("usb", "usb.core", "usb.util"):
    if _name not in sys.modules:
        try:
            __import__(_name)
        except ImportError:
            sys.modules[_name] = types.ModuleType(_name)
if not hasattr(sys.modules["usb"], "core"):
    sys.modules["usb"].core = sys.modules["usb.core"]
    sys.modules["usb"].util = sys.modules["usb.util"]

_util = sys.modules["usb.util"]
for _c in ("CTRL_OUT", "CTRL_IN", "CTRL_TYPE_CLASS", "CTRL_RECIPIENT_INTERFACE"):
    if not hasattr(_util, _c):
        setattr(_util, _c, 0)

import click  # noqa: E402

from numworks.cli import cli  # noqa: E402


def commands(command):
    yield command
    if isinstance(command, click.Group):
        for sub in command.commands.values():
            yield from commands(sub)


class TestCli(unittest.TestCase):
    def test_command_annotations_resolve(self):
        # Python 3.14 evaluates annotations lazily, so force it here.
        for command in commands(cli):
            with self.subTest(command=command.name):
                typing.get_type_hints(command.callback)


if __name__ == "__main__":
    unittest.main()
