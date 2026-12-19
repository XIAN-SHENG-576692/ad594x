# Reset, initialization, clocks, and power

[AD5940/AD5941 Rev. G, pp. 25–29 and 127–136](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5940-5941.pdf) · [Register map](../assets/registers.tsv) · [Bitfield map](../assets/register-fields.tsv)

## Host bring-up

1. Apply the [board-level supply, pin, and timing requirements](hardware.md). Connect active-low RESET to a host GPIO for deterministic reset. At power-on or after a hardware or software reset, replay the ten writes in [reset-init.tsv](../assets/reset-init.tsv) in order. Several addresses are initialization-only in Rev. G. Keep the two writes to `0x0A04` adjacent and issue `0x0A00` immediately after them.
2. Use the [SPI address and data frames](digital.md). Access widths in the initialization table reflect the SPI address ranges. Serialize address/data pairs and key-protected sequences across host callers.
3. Read `ADIID` (`0x0400`) and require `0x4144`. Split `CHIPID` (`0x0404`) into part ID (bits 15:4) and silicon revision (bits 3:0). Rev. G gives part ID `0x550`, a whole-register reset of `0x5502`, and a revision-field reset of `0x3`. Record the actual nibble and avoid a whole-word comparison. A per-variant ID mapping is not specified.
4. Set clocks, references, routing, and measurement controls before starting acquisition. For an ADC run, set `AFECON.ADCEN` to power up the ADC, allow settling, then set `ADCCONVEN`. Preserve `AFECON[19]=1`. `HSREFDIS=1` disables the high-speed reference. Temperature conversion has separate enable and start bits (12 and 13).
5. Read `RSTSTA` (`0x0A40`) for POR (bit 0), external reset (1), and register-triggered reset (3). Clear observed flags by writing ones to the corresponding bits. Restore or recalibrate volatile ADC coefficients after reset when using custom calibration.

## Reset command

Rev. G p. 127 conflicts internally. The prose calls for clearing `SWRSTCON[0]`, while Table 163 puts `0xA158` under a one-bit field and calls it the reset trigger. Prefer the hardware RESET path where available. The detailed software sequence gives `RSTCONKEY (0x0A5C) = 0x12EA` immediately followed by a 16-bit write `SWRSTCON (0x0424) = 0xA158`. Confirm the reset via `RSTSTA.MMRSWRST` on the target before relying on software reset. Analog bias and switch settings can be configured to survive software reset. Reestablish the intended measurement state explicitly after reset.

## Clock and bandwidth configuration

| Path | Normal active | High-bandwidth active |
| --- | --- | --- |
| Excitation band | Below 80 kHz | Above 80 kHz, up to 200 kHz |
| HF source | 16 MHz | 32 MHz |
| System clock | 16 MHz, divisor 1 | 16 MHz, divisor 2 |
| ADC clock | 16 MHz, divisor 1 | 32 MHz, divisor 1 |
| `ADCFILTERCON[0]` | 1, 800 kSPS | 0, 1.6 MSPS |
| `PMBW` | `SYSHS=0` | `0x000D` per p. 129 |

- Transition to high bandwidth by programming `PMBW=0x000D`, setting `CLKCON0.SYSCLKDIV=2` and `ADCCLKDIV=1`, switching to 32 MHz, then clearing `ADCFILTERCON[0]` for 1.6 MSPS. Table 43 and the Analog Devices driver agree on this bit polarity. P. 129 gives the opposite setting in its high-power procedure. On the return path, switch the source back to 16 MHz before restoring system divisor 1. Rev. G pp. 129, 132, 133, and 135 limit the system clock to 16 MHz. The system divisor-1 instruction under high-speed DAC on p. 43 conflicts with that limit. Selection at exactly 80 kHz is not specified in the power-mode prose.
- Set `CLKSEL[1:0]` for the system and `[3:2]` for the ADC independently. Values 0/1/2/3 select internal HFOSC, crystal, internal LFOSC (discouraged as a general clock), or external input. External input is on GPIO2 or on GPIO5 (AD5940 only). Crystal options are 16 MHz and 32 MHz. The internal LFOSC nominally runs at 32 kHz and clocks the wake timer.
- For internal HFOSC, `HSOSCCON[2]=1` selects 16 MHz and `0` selects 32 MHz. `CLKCON0.SYSCLKDIV` values 0 and 1 divide by 1, values 2–32 divide by the encoded value, and larger values saturate at 32. The datasheet validates system performance at 16 MHz.
- Write `OSCKEY=0xCB14` immediately before changing `OSCCON`. Enable the selected oscillator and wait for its corresponding ready bit before switching. `OSCCON[10:8]` report crystal, HFOSC, and LFOSC startup readiness respectively. These bits report initial readiness and do not track later loss of stability.
- `PMBW.SYSBW[3:2]` values `01/10/11` explicitly set 50/100/250 kHz cutoff for both the DAC reconstruction and ADC antialias filters. Value `00` selects automatic control. Table 10 lists a 5 kHz cutoff at a 50 kHz waveform boundary, while the filter prose describes a 50 kHz filter for lower frequencies. Use an explicit cutoff where this distinction matters.

## Hibernate and low-power controls

- `PWRMOD[1:0]=1` selects active, `2` hibernate. Unlock with `PWRKEY=0x4859` then `0xF27B` and immediately write `PWRMOD`. Use bit 15 for SRAM retention, bit 14 for ADC switch retention, bit 3 for sequencer autosleep, and bit 2 for timer autosleep. The recommended hibernate setting leaves bit 14 clear. `PWRMOD[1:0]` reads the last requested value.
- Hibernate stops the high-speed clock and most analog/digital blocks, with LFOSC and watchdog remaining active. Keep the low-power DAC, low-power reference, and potentiostat/TIA enabled only when sensor bias must be maintained. Shutdown uses the hibernate mechanism with the low-power analog blocks powered off. See [switch routing](analog.md) for retained paths.
- `LPMODEKEY=0xC59D6` unlocks `LPMODECON` and `LPMODECLKSEL`. With sequencer control, `LPMODECLKSEL[0]=1` selects 32 kHz and `0` selects 16 MHz. Check `LPMODECON` polarity per field. Bits 8, 1, and 0 power down the analog LDO, high-speed reference, and HFOSC respectively. Bits 7 and 6 enable common-mode and 1.82 V buffers. Bits 3 and 2 enable repeated conversions and ADC conversions respectively.
