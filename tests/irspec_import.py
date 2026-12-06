"""Import an irspec test dependency or skip the module at discovery."""

from importlib import import_module
from unittest import SkipTest


def import_irspec(module):
    try:
        return import_module(f"irspec.{module}")
    except ModuleNotFoundError as error:
        if error.name != "irspec":
            raise
        raise SkipTest(
            "irspec is unavailable. Run PYTHONPATH=<irspec>/src "
            "python3 -m unittest discover -s tests -p 'test_*.py'"
        ) from None
