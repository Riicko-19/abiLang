"""
AbiLang CLI entry point.

Supports two modes:
  1. File execution:   python main.py examples/hello.abi
  2. Interactive REPL: python main.py

The `abi` console-script (defined in setup.py) also points here.
"""
# Ensure UTF-8 output on Windows (handles box-drawing chars, emoji, etc.)
import sys
import io
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import argparse


from abilang import __version__
from abilang.errors import FahError
from abilang.lexer import Lexer
from abilang.parser import Parser
from abilang.interpreter import Interpreter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

BANNER = (
    "  ___   __    _   _\n"
    " / _ \\ |  | |_| | |     AbiLang v" + __version__ + "\n"
    "|  _  || _ | _  | |__   The Gen-Z programming language.\n"
    "|_| |_||___||_| |____|  Type 'exit' or Ctrl-C to quit.\n"
)

PROMPT = ">> "


def _run_source(source: str, interpreter: Interpreter) -> None:
    """Lex, parse, and interpret a source string using the given interpreter."""
    tokens = Lexer(source).tokenize()
    ast    = Parser(tokens).parse()
    interpreter.interpret(ast)


# ---------------------------------------------------------------------------
# REPL
# ---------------------------------------------------------------------------

def run_repl() -> None:
    """Launch the interactive Read-Eval-Print Loop."""
    print(BANNER)

    interpreter = Interpreter()  # shared state persists across lines

    while True:
        try:
            line = input(PROMPT).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGG — peace out! 👋")
            sys.exit(0)

        if not line:
            continue

        if line.lower() in ("exit", "quit", "gg"):
            print("GG — peace out! 👋")
            sys.exit(0)

        try:
            _run_source(line, interpreter)
        except FahError as err:
            print(err, file=sys.stderr)
        except Exception as err:          # unexpected Python errors
            print(f"FAH: Internal error — {err}", file=sys.stderr)


# ---------------------------------------------------------------------------
# File runner
# ---------------------------------------------------------------------------

def run_file(path: str) -> None:
    """Read and execute an .abi file."""
    import os

    if not os.path.isfile(path):
        print(f"FAH: File not found: {path!r}", file=sys.stderr)
        sys.exit(1)

    if not path.endswith(".abi"):
        print(
            f"FAH: Expected a .abi file, got {path!r}\n"
            "     Tip: AbiLang source files must end with .abi",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        with open(path, encoding="utf-8") as fh:
            source = fh.read()
    except OSError as err:
        print(f"FAH: Could not read file — {err}", file=sys.stderr)
        sys.exit(1)

    try:
        _run_source(source, Interpreter())
    except FahError as err:
        print(err, file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="abi",
        description="AbiLang — The Gen-Z programming language interpreter.",
        epilog=(
            "Examples:\n"
            "  abi                         launch the interactive REPL\n"
            "  abi examples/hello.abi      run a script\n"
            "  abi --version               print version\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        "file",
        nargs="?",
        metavar="FILE.abi",
        help="path to an .abi script to execute (omit to start the REPL)",
    )
    ap.add_argument(
        "--version", "-v",
        action="version",
        version=f"AbiLang v{__version__}",
    )
    return ap


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    ap   = build_arg_parser()
    args = ap.parse_args()

    if args.file:
        run_file(args.file)
    else:
        run_repl()


if __name__ == "__main__":
    main()
