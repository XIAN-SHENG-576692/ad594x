# ad594x

C99 register definitions and pure numeric functions for AD5940 and AD5941, generated from the local Rev. G parsed datasheet. The repository also documents Analog Devices' upstream AD5940 firmware examples.

## Getting started

- **Build the C99 library.** On Ubuntu with Python ≥3.10, venv, make, and a C toolchain, run `c-lib/setup/init-dev-ubuntu.sh` and `make -C c-lib PYTHON=.venv/bin/python` from the repository root. Firmware using the generated library supplies SPI transfers, timing, and device state. See the [C library guide](../c-lib/docs/library.md#build-and-use) for link paths, tests, and source archives.
- **Bring up a board with upstream firmware.** Follow the [example setup](../references/examples/getting-started.md) for the pinned firmware and driver, host wiring, and serial console. Confirm communication with the [SPI example](../references/examples/AD5940_SPI.md), then choose a [measurement example](../references/examples/README.md).
- **Bring up a board with direct register access.** Follow the [host bring-up sequence](../references/parsed-datasheet/docs/bring-up.md#host-bring-up) for SPI, device identification, reset, and initialization.

## License

The project uses the [MIT License](../LICENSE). Keep the copyright and permission notices with copies or substantial portions of the software. Consult Analog Devices’ terms for its datasheet and upstream firmware.

## Documentation layout

- `README.md` routes project readers. `AGENTS.md` routes contributors.
- `docs/` holds project context and decisions.
- `c-lib/` holds the C99 Jinja2 generator, templates, CLI setup, tests, and library guide. Build output goes to `c-lib/generated/`.
- `references/parsed-datasheet/` holds the AD5940/AD5941 Rev. G implementation reference, with topic guides in `docs/` and lookup tables in `assets/`. [Parsed datasheet index](../references/parsed-datasheet/README.md)
- `references/examples/` holds standalone guides to the upstream AD5940 examples, with shared host setup and a task-based entry point. [Example guides](../references/examples/README.md)
