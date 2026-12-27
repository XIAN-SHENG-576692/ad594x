#!/usr/bin/env python3
"""Generate concrete C99 sources or a prefix-only template."""

import argparse
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from analog_functions import analog_functions
from digital_functions import digital_functions
from materialize import prefix_parts
from registers import register_blocks

LIBRARY = Path(__file__).resolve().parents[1]


def substitute_prefix(source, lower, upper):
    return source.replace("@p@", lower).replace("@P@", upper)


def hex32(value):
    return f"UINT32_C(0x{value:08X})"


def write(output, relative, content):
    target = output / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def generate(output, lower, upper, reference):
    env = Environment(
        loader=FileSystemLoader(LIBRARY / "templates"), undefined=StrictUndefined,
        keep_trailing_newline=True, trim_blocks=True, lstrip_blocks=True,
    )
    env.filters.update(hex32=hex32, prefix=substitute_prefix)
    blocks = register_blocks(reference)
    constants, functions = digital_functions(reference)
    for block, analog in analog_functions(reference).items():
        functions.setdefault(block, []).extend(analog)
    for block in sorted(blocks.keys() | functions.keys() | constants.keys()):
        block_functions = functions.get(block, ())
        names = [function["name"] for function in block_functions]
        if len(set(names)) != len(names):
            raise ValueError(f"Duplicate functions in {block}")
        dependencies = sorted({
            header for function in block_functions for header in function.get("headers", ())
            if header != block
        })
        context = dict(
            p=lower, P=upper, block=block, registers=blocks.get(block, ()),
            constants=constants.get(block, {}), functions=block_functions, dependencies=dependencies,
        )
        write(output, f"include/{lower}{block}.h", env.get_template("include/block.h.j2").render(context))
        if block_functions:
            write(output, f"src/{lower}{block}.c", env.get_template("src/block.c.j2").render(context))
    for template in env.list_templates(filter_func=lambda name: name.startswith("tests/")):
        path = f"tests/{lower}{Path(template).stem}"
        write(output, path, env.get_template(template).render(p=lower, P=upper))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--reference", type=Path, default=LIBRARY.parent / "references/parsed-datasheet")
    release = parser.add_mutually_exclusive_group()
    release.add_argument("--prefix", default="ad594x")
    release.add_argument("--prefix-template", action="store_true")
    args = parser.parse_args()
    if args.prefix_template:
        lower, upper = "@p@", "@P@"
        output = args.output or LIBRARY / "generated/prefix-template"
    else:
        try:
            lower, upper = prefix_parts(args.prefix)
        except ValueError as error:
            parser.error(str(error))
        output = args.output or LIBRARY / "generated/concrete"
    generate(output, lower, upper, args.reference)
    shutil.copyfile(LIBRARY.parent / "LICENSE", output / "LICENSE")


if __name__ == "__main__":
    main()
