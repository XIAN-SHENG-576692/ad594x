# Source and table conventions

Primary source: [Analog Devices AD5940/AD5941 datasheet, Rev. G, February 2026, 142 pages](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5940-5941.pdf). Page and table numbers are the printed Rev. G identifiers. Rev. G changed SPI timing Table 4 (p. 17) and the SCLK description (p. 104).

## TSV data

- `registers.tsv`: one row per documented byte address. `spi_bits` specifies the data phase width. For listed addresses this agrees with the [Analog Devices reference driver](https://github.com/analogdevicesinc/ad5940lib/blob/master/ad5940.c), which uses 32-bit transfers at addresses `0x1000..0x3014` and 16-bit transfers elsewhere. `summary_pages` and `detail_pages` locate register definitions. Additional addresses used by the initialization sequence are in `reset-init.tsv`.
- `register-fields.tsv`: inclusive `msb` and `lsb`, unshifted reset values. Build an unsigned field mask as `((1 << (msb - lsb + 1)) - 1) << lsb` in a type wider than 32 bits. `R` = read, `W` = write, `R/W` = read and write, `R/W1C` = read and write one to clear, `R/WS` = read and write-to-set as used by the trigger register. Apply the documented register semantics to side effects and protection keys. For example, an interrupt clear register takes a mask of the pending flags to clear.
- `reset-init.tsv`: apply rows in ascending order on each reset before measurement setup. The listed width is the write's SPI data payload width.
- `adc-mux.tsv`: unshifted `ADCCON` codes. `MUXSELN` is bits 12:8 and `MUXSELP` bits 5:0. `not specified` marks options absent from the source. `reserved` reproduces an explicit reservation.
- `tia-resistors.tsv`: unshifted field code, nominal resistance in Ω, and applicable constraint. An empty resistance accompanies an open or unspecified selection. Use the [analog guide](analog.md) for DE0 resistor pairings, compensation, and effective resistance.
- `pins.tsv`: signal rows with comma-separated ball/lead designators where the package has multiple contacts for that signal.

## Datasheet discrepancies

- A vertical bar in a reset cell separates multiple reported reset values. For `CALDATLOCK`, pp. 47–48 report `0xDE87A5A0`, while pp. 64–65 report zero. Use the explicit unlock value and relock after calibration writes.
- Whole-register resets and their constituent bitfield resets are independent transcriptions of the source. Some disagree, including `CHIPID`, `LPDACSW0`, and `ADCFILTERCON`. The tables encode power-on/reset descriptions, while [required initialization](bring-up.md) writes a separate set of values.
- Unspecified bits or metadata are marked `not specified`. Access for ADCFILTERCON bits 18:16 is blank in Table 43. ADCCON bits 28:19, NSWFULLCON bit 7, and INTCCLR bits 21:18 are absent from the respective field tables. Leave undocumented bits alone unless a required full-register value is specified.
- Operational discrepancies and the conditions that qualify values are recorded at the corresponding [board](hardware.md), [system](bring-up.md), [analog](analog.md), or [digital](digital.md) procedure.
