# package wrapper for gpt-or.py
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location("terminalgpt.gpt_or_impl", str(Path(__file__).parent.parent / "gpt-or.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

chat_with_streaming = mod.chat_with_streaming
