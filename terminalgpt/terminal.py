# package wrapper for terminal.py (GUI)
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location("terminalgpt.terminal_impl", str(Path(__file__).parent.parent / "terminal.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# expose GUI entry
run_gui = getattr(mod, '__main__', None)
