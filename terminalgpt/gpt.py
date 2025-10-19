# package wrapper for gpt.py
from .. import __name__
# Import original top-level module content
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location("terminalgpt.gpt_impl", str(Path(__file__).parent.parent / "gpt.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Re-export chat function
chat_with_streaming = mod.chat_with_streaming
