# package wrapper for exe.py
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location("terminalgpt.exe_impl", str(Path(__file__).parent.parent / "exe.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# expose main function
main = getattr(mod, 'main', None)
