# ad594x

C99 register definitions and pure numeric functions for AD5940 and AD5941, generated from the local Rev. G parsed datasheet.

- Generate, build, test, and package: [C library guide](../c-lib/docs/library.md)

## Documentation layout

- `README.md` routes project readers. `AGENTS.md` routes contributors.
- `docs/` holds project context and decisions.
- `c-lib/` holds the C99 Jinja2 generator, templates, CLI setup, tests, and library guide. Build output goes to `c-lib/generated/`.
- `references/parsed-datasheet/` holds the AD5940/AD5941 Rev. G implementation reference, with topic guides in `docs/` and lookup tables in `assets/`. [Parsed datasheet index](../references/parsed-datasheet/README.md)
