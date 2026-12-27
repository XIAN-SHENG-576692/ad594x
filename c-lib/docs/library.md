# AD594x C99 library

## Build and use

| Context | Command |
| --- | --- |
| Repository, Ubuntu with Python ≥3.10, venv, make and C toolchain | `c-lib/setup/init-dev-ubuntu.sh` |
| Generate and build in the repository | `make -C c-lib PYTHON=.venv/bin/python` |
| Run tests, including standalone header and function override checks | `c-lib/setup/init-test-ubuntu.sh CC=clang` |
| Test with debug symbols and undefined-behavior sanitizer | `c-lib/setup/init-debug-ubuntu.sh` |
| Build and verify both source archives | `c-lib/setup/init-ci-ubuntu.sh` |
| Extracted concrete source archive | `make` or `make test` |
| Extracted prefix-only archive, Python ≥3.10 | `python3 materialize.py . ../concrete --prefix sensor`, then `make -C ../concrete -f "$PWD/Makefile" test` |

Repository output goes to `c-lib/generated/`. Include the relevant headers from `generated/concrete/include` and link `generated/concrete/build/libad594x.a` followed by `-lm`. An extracted concrete archive has `include/`, `src/`, `tests/`, and a standalone Makefile. Its output is `build/libad594x.a`. Use `--prefix ""` to omit the prefix and separator.

## Register definitions

| Header suffix | Scope |
| --- | --- |
| `system.h`, `wake_timer.h` | Identification, reset, clocks, power, wake scheduling |
| `gpio.h`, `interrupt.h` | GPIO, external interrupts, AFE interrupts |
| `sequencer.h`, `fifo.h`, `spi.h` | Command words, SRAM partitions, FIFO tags/ECC, SPI bytes |
| `adc.h`, `waveform.h` | Sampling, DFT, statistics, waveform control |
| `reference.h`, `switch_matrix.h` | References, buffers, grouped and full-control switches |
| `low_power.h`, `high_speed.h`, `calibration.h` | DAC, TIA and ADC/DAC calibration |
| `register.h` | Unsigned field extraction, packing, replacement, and register updates |

- Register suffixes are `REG_ADDR`, `REG_RESET_VALUE`, `WRITABLE_MASK`, `READABLE_MASK`, `W1C_MASK`, and `RESERVED_MASK`. Field suffixes are `POSITION`, `WIDTH`, `MASK`, `RESET_VALUE`, and `ENUM_<MEANING>` where defined. Field resets and enums are unshifted.
- Masks cover the register's SPI width. Explicitly reserved or unnamed bits stay out of access masks. Named fields with unspecified or inapplicable access retain bit ranges. Fields with unspecified reset omit that reset macro.
- Register and field resets follow their separate source rows. `CALDATLOCK` preserves both reported resets using `*_RESET_VALUE_ALTERNATE`. Initialization values are available separately from the one-based reset sequence functions.
- W1C includes documented clear operations through `INTCCLR` and `EICLR[7:0]`. `AFEGENINTSTA` retains the field-table W1C annotation. Sequencer custom interrupts use the distinct write behavior documented in the source.
- Respect required reserved-bit values, protection keys, and side effects when constructing writes. `register_update_u32` suppresses W1C bits during ordinary read-modify-write. Supply a separate write for acknowledgments and device-defined full-register commands.

## Numeric APIs

Declarations document units, code widths, input domains and sentinels. The caller owns chip select, bus transfers, timing, validation of measurement ranges, and device state. SPI helpers return a byte at a caller-selected index or decode explicit payload bytes. FIFO DFT results have two fractional bits. Use the configured filter path and clock rate for DFT timing, one as the OSR of a bypassed stage, and actual reference and feedback values for measurements.

LPDAC voltages use the nominal transfer before the ladder interaction. The parsed reference leaves the exact LPDAC correction, intermediate repeated-ADC conversion counts, sequencer CRC byte order, and variance FIFO part order unresolved. The API leaves those calculations to the application.

## Compile-time overrides

1. Define a block's `AD594X_<BLOCK>_MY_FUNC_HEAD_INC` as a quoted header path in builds of both the library and its callers.
2. In that header, map the lowercase function name to a replacement with `#define ad594x_field_encode_u32 board_field_encode_u32` and declare the replacement. The macro suppresses the default declaration and definition.
3. Optionally define `AD594X_<BLOCK>_MY_FUNC_TAIL_INC` to include a header after the default declarations.

Both source archives include the MIT license in `LICENSE`. Retain it when redistributing the library.

Version tags beginning with `v` trigger the GitHub Actions build and publish `ad594x-concrete.tar.gz` and `ad594x-prefix-template.tar.gz`.
