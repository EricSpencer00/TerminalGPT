"""Small CLI entrypoints for the TerminalGPT package.

Provides simple functions that map to existing scripts so `pip install .` will create console_scripts.
"""
from terminalgpt import gpt, gpt_or, exe, terminal

def chat():
    # Launch the terminal chat (default)
    return gpt.chat_with_streaming()

def chat_or():
    return gpt_or.chat_with_streaming()

def shell_assistant():
    if exe.main:
        return exe.main()
    raise SystemExit("Shell assistant not available")

def gui():
    # Launch the GUI if available
    # The GUI module will run when invoked as script; import wrapper provides access
    import runpy
    runpy.run_path(str(Path(__file__).parent / "terminal.py"), run_name="__main__")
