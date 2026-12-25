"""Command line entry point: python -m ashtadhyayi program.ash"""

import argparse
import sys
from pathlib import Path

from . import __version__
from .errors import AshError, AshSemanticError
from .interpreter import MAX_CALL_DEPTH, MAX_STEPS, run_source


def _count(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # Windows consoles may not be UTF-8
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(prog="ashtadhyayi", description="Run an .ash program.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--strict", action="store_true",
                        help="treat semantic warnings as errors and do not run")
    parser.add_argument("--max-steps", type=_count, default=MAX_STEPS,
                        help="stop after this many steps; 0 = no limit (default: %(default)s)")
    parser.add_argument("--max-depth", type=_count, default=MAX_CALL_DEPTH,
                        help="maximum function call depth (default: %(default)s)")
    args = parser.parse_args(argv)

    if args.file.suffix != ".ash":
        print("error: source files must end in .ash", file=sys.stderr)
        return 2
    try:
        source = args.file.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print(f"error: {args.file} is not valid UTF-8", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"error: cannot read {args.file}: {error.strerror}", file=sys.stderr)
        return 2

    def report(warning) -> None:
        kind = "semantic error" if args.strict else "warning"
        print(f"{args.file}:{warning.line}:{warning.column}: {kind}: {warning.message}",
              file=sys.stderr, flush=True)

    try:
        run_source(source, strict=args.strict, on_warning=report,
                   max_steps=args.max_steps, max_depth=args.max_depth)
    except AshSemanticError:
        return 1  # every problem has already been reported
    except AshError as error:
        print(f"{args.file}:{error.line}:{error.column}: {error.kind}: {error.message}",
              file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
