#!/usr/bin/env python3
"""Set the C symbol and file prefix in a prefix-only AD594x release."""

import argparse
import shutil
from pathlib import Path
import re


def prefix_parts(prefix):
    if prefix and not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", prefix):
        raise ValueError("Prefix must be empty or a C identifier beginning with a letter")
    return (prefix.lower() + "_", prefix.upper() + "_") if prefix else ("", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prefix", default="ad594x")
    args = parser.parse_args()
    try:
        lower, upper = prefix_parts(args.prefix)
    except ValueError as error:
        parser.error(str(error))
    if (args.template / "LICENSE").is_file():
        args.output.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.template / "LICENSE", args.output / "LICENSE")
    for directory in ("include", "src", "tests"):
        for source in sorted((args.template / directory).glob("*")):
            target = args.output / directory / source.name.replace("@p@", lower)
            target.parent.mkdir(parents=True, exist_ok=True)
            contents = source.read_text(encoding="utf-8")
            target.write_text(contents.replace("@p@", lower).replace("@P@", upper), encoding="utf-8")


if __name__ == "__main__":
    main()
