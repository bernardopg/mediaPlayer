"""Shared by the Python harnesses: loading the scripts under test and limits."""

# The scripts are data in the ClusterFuzzLite bundle, so PyInstaller does not see what
# they import. Every standard module they use must be named here.
import argparse  # noqa: F401
import json  # noqa: F401
import os  # noqa: F401
import re  # noqa: F401
import shutil  # noqa: F401
import struct  # noqa: F401
import subprocess  # noqa: F401
import sys
import tempfile  # noqa: F401
import time
import types
import zlib  # noqa: F401
from contextlib import contextmanager
from pathlib import Path

import atheris

# A ClusterFuzzLite bundle unpacks the scripts beside the harness.
ROOT = Path(sys._MEIPASS) / "repository" if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[2]
# An input is at most a few kilobytes, repeated to 64 KiB. Linear code needs
# milliseconds of processor time for it, so this only stops runaway patterns.
CPU_SECONDS = 5


class ContractViolation(Exception):
    pass


def load(name):
    """Import scripts/<name>, with or without a .py suffix, instrumented for coverage."""
    path = ROOT / "scripts" / name
    module = types.ModuleType(name.removesuffix(".py").replace("-", "_"))
    module.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), vars(module))
    for value in list(vars(module).values()):
        if isinstance(value, types.FunctionType) and value.__module__ == module.__name__:
            atheris.instrument_func(value)
    return module


@contextmanager
def cpu_limit(what):
    start = time.process_time()
    yield
    used = time.process_time() - start
    if used > CPU_SECONDS:
        raise ContractViolation(f"{what} took {used:.1f} s of processor time")


def pick(data, items):
    return items[data.ConsumeIntInRange(0, len(items) - 1)]


def repeated(data, pieces, size=65536):
    """Text with one piece repeated: what makes a pattern backtrack."""
    # Mostly short, because long inputs are slow even in good code.
    room = data.ConsumeIntInRange(0, 512 if data.ConsumeIntInRange(0, 3) else size)
    before, piece, after = (pick(data, pieces) for _ in range(3))
    if data.ConsumeBool():
        before, after = before + data.ConsumeUnicodeNoSurrogates(8), after + data.ConsumeUnicodeNoSurrogates(8)
    return before + piece * (room // len(piece)) + after


def fuzz(test_one_input):
    # Follow comparisons inside regular expressions too.
    atheris.enabled_hooks.add("RegEx")
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()
