"""Command line entry point: python -m ashtadhyayi program.ash"""

import argparse
import sys
from pathlib import Path

from . import __version__
from .errors import AshError
from .interpreter import run_source


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # Windows consoles may not be UTF-8
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(prog="ashtadhyayi", description="Run an .ash program.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--version", action="version", version=__version__)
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

    try:
        run_source(source)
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
