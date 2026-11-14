#!/usr/bin/env python3
"""spectrum_digitize: moved to irspec (irspec spectrum); this file only forwards.

The spectroscopy tools now live in the irspec package (~/dev/py/irspec). Every old command
line, HOWTO recipe and `import spectrum_digitize` keeps working through this file:

  - irspec installed (`pip install irspec`, or `pip install -e ~/dev/py/irspec`):
    runs irspec's copy, with the same arguments, output and exit code;
  - irspec not installed: runs the previous copy in _superseded/ (identical code,
    byte for byte, to the original in nulabreport) and says so once on stderr.

The usage text and the long documentation are in the module's own docstring, now
in irspec: `python3 -c "import irspec.spectrum_digitize as m; help(m)"`, or `irspec spectrum --help`.
"""
import importlib
import importlib.util
import os
import runpy
import sys

_NAME = "spectrum_digitize"
_ORIGINAL = "spectrum_digitize"


def _superseded():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "_superseded", _ORIGINAL + ".py")


def _irspec_has_it():
    try:
        return importlib.util.find_spec("irspec." + _NAME) is not None
    except ImportError:
        return False


if __name__ == "__main__":
    if _irspec_has_it():
        importlib.import_module("irspec." + _NAME).main()   # what the original's main guard does
    else:
        print("note: irspec is not installed; running tools/_superseded/" + _ORIGINAL + ".py", file=sys.stderr)
        sys.argv[0] = _superseded()
        runpy.run_path(_superseded(), run_name="__main__")
elif _irspec_has_it():
    # `import spectrum_digitize` hands back irspec's module itself, private names included.
    sys.modules[__name__] = importlib.import_module("irspec." + _NAME)
else:
    print("note: irspec is not installed; running tools/_superseded/" + _ORIGINAL + ".py", file=sys.stderr)
    sys.path.insert(0, os.path.dirname(_superseded()))   # the old copies import their siblings
    _spec = importlib.util.spec_from_file_location(__name__, _superseded())
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[__name__] = _mod
    _spec.loader.exec_module(_mod)
