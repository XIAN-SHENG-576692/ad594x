# Digital control and data acquisition

Source: [AD5940/AD5941 Rev. G](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5940-5941.pdf), pp. 17, 89–126. Addresses, field layouts, resets and access: [registers](../assets/registers.tsv), [fields](../assets/register-fields.tsv). SPI byte-order and burst details, sequencer encodings and wake timer polarity cross-checked against [Analog Devices ad5940lib](https://github.com/analogdevicesinc/ad5940lib).

## SPI and FIFO transfers

- Target, active-low CS, MSB first, whole octets, sample on rising SCLK and launch on falling SCLK (mode 0 framing). SCLK ≤12.5 MHz and below the device system clock. Minimum SCLK high/low 40 ns each, period 80 ns. CS assertion to first clock ≥5 ns, final falling clock to CS release ≥19 ns, CS high between frames ≥80 ns. MOSI setup and hold each ≥5 ns. MISO delay from falling SCLK ≤27 ns, CS assertion to MISO setup ≤190 ns. Typical wake-up time 22 µs.
- Register access uses two separately selected frames. First send `20 addr_hi addr_lo`. Then write with `2D value_be` or read with `6D 00` followed by clocks for the big-endian value. In the vendor driver, addresses in `0x1000..0x3014` transfer 32-bit values, other addresses transfer 16-bit values. Serialize the two frames as one logical operation because the device latches the address.
- Read `N` available FIFO words from `DATAFIFORD` (0x206C) with ordinary 32-bit register reads. If doing consecutive reads, the address stays latched until replaced. For a burst of `N ≥ 3`, keep CS low for `5F`, six dummy bytes, the first `N−2` words clocked with zero MOSI words, then the last two words clocked with `0x44444444` on MOSI. The nonzero read offset drains the prefetch pipeline without requesting extra FIFO words. Clock exactly the planned number of words, then release CS. Ordinary register reads also work for three words.

## Sequencer instructions and execution

Four descriptors (SEQ0–SEQ3), one running sequence at a time. Instructions run in SRAM order. No reads, branches, or conditional instructions. Register writes carry an entire 24-bit literal payload, so compute any read/modify/write result on the host before encoding.

| Instruction | 32-bit word | Timing |
|---|---|---|
| WRITE | `0x80000000 \| (((addr >> 2) & 0x7F) << 24) \| (value & 0xFFFFFF)` | One write cycle, then `SEQWRTMR` ACLK cycles before the next fetch |
| WAIT | `ticks & 0x3FFFFFFF` | Countdown stalls fetch. The vendor driver uses WAIT(0) as a one-clock no-op |
| TIMEOUT | `0x40000000 \| (ticks & 0x3FFFFFFF)` | Independent watchdog countdown, execution continues |

- WRITE uses aligned 32-bit AFE registers. Use `0x2000..0x21FC` when selecting AFE destinations. The seven encoded address bits cannot distinguish other banks, and the host SPI address map includes addresses outside that window. Payload writes only bits 23:0, regardless of host register width.
- WAIT and TIMEOUT use ACLK periods, with maximum 30-bit count (62.5 ns/tick and about 67.1 s full scale at 16 MHz). `SEQWRTMR` applies only after WRITE. Read `SEQTIMEOUT` for the watchdog count. Expiry produces interrupt 16 if execution ended or 17 if still executing. A sequencer STOP preserves the timeout countdown, whereas a host clear of `SEQEN` resets it.
- Configure `CMDDATACON.CMDMEMMDE=1` (memory mode). CMDDATACON size fields select 2/4/6 KiB with codes 1/2/3 respectively. Keep command and data allocations disjoint within a single 6 KiB SRAM. A 2 KiB partition holds 512 words. When both are used, allocate 2 KiB/4 KiB or 4 KiB/2 KiB.
- For each word, write its SRAM word index to `CMDFIFOWADDR`, then opcode to `CMDFIFOWRITE`. Set `SEQxINFO=(length << 16) | start_word` with 11-bit length and 11-bit start. Check descriptor bounds and overlap in software. Full command FIFO ignores incoming writes.
- Enable with `SEQCON.SEQEN=1`. Trigger with `TRIGSEQ=1 << seq_id` (host), wake timer ordering, or GPIO. Another trigger while active is dropped and sets IRQ 31. Reads may proceed during execution. Defer ordinary host register writes until idle, because concurrent writes can silently lose to the sequencer. Host writes to `SEQCON` provide stop and halt control. Debug HALT also pauses the DSP, FIFO and internal timers.
- Clear `SEQCON.SEQEN` in the sequence's final instruction to explicitly raise end-of-sequence IRQ 15. Re-enable before the next trigger if the sequence disabled itself. For repeated sequences use the configured descriptor length, a custom interrupt if notification is required, and a final sleep trigger if needed.
- Read executed word count from `SEQCNT`. Writing it resets count and seeds `SEQCRC=0x01`. CRC-8 over executed 32-bit instructions uses polynomial `0x07` (excluding the implicit x⁸ term), accumulated and readable after every instruction. CRC byte/bit order: not specified.

## FIFO configuration and results

1. Clear `FIFOCON.DATAFIFOEN` to reset pointers. Select `CMDDATACON.DATAMEMMDE=2` for FIFO (drop new on full) or `3` for stream (drop oldest on full) and configure size.
2. Select `FIFOCON.DATAFIFOSRCSEL`: `0, 1, 6, 7` calibrated ADC through sinc3, `2` DFT, `3` sinc2, `4` variance, `5` mean. Enable the corresponding producer separately. Set threshold in words at `DATAFIFOTHRES[26:16]`, then enable FIFO.
3. Read word count from `FIFOCNTSTA[26:16]` and drain at most that many words. Empty reads return zero and set underflow (IRQ 27). Overflow and underflow indications from FIFO are single-clock events. Full/empty/threshold are IRQs 23/24/25 and overflow is IRQ 26.

| Result | ECC | Sequence ID | Channel tag | Payload |
|---|---|---|---|---|
| ADC and other non-DFT words | [31:25] | [24:23] | [22:16] | [15:0] |
| DFT | [31:25] | [24:23] | [22:18] = 31 | [17:0] signed two's complement |

Non-DFT tags: `0xxxxxx` sinc3, `1xxxxxx` sinc2 (low six bits = `ADCCON[5:0]`), `11110xx` mean, `11101xx` variance. Use configured source to disambiguate tag patterns. DFT produces separate 18-bit real and imaginary values (two fractional bits). Variance is 30 bits and uses two addresses. The FIFO part order is not specified.

ECC is computed over bits 24:0, including tag and sequence ID. XOR the data bits selected for each of the seven parities, then compare the packed result to `word >> 25`. In ECC bit order 0–6, the masks from Tables 128–129 are `0x14840FF`, `0x124FF90`, `0x0FF0808`, `0x101A444`, `0x0F092A6`, `0x01F7161`, `0x0820F1B`. Compute each bit as `popcount(word & mask) & 1`.

## Waveform generator

- Program shape before starting. `WGCON.TYPESEL[2:1]`: `0` direct `HSDACDAT`, `2` sinusoid, `3` trapezoid or square. Set `AFECON.WAVEGENEN=1` to start looping. On disable, the DAC holds the last output until a source change or reset. WGCON bits 5 and 4 enable gain and offset corrections.
- Sinusoid: `fout = fACLK × WGFCW / 2^30` with a 24-bit unsigned `WGFCW`. Compute nearest code and reject out-of-range values. At 16 MHz this is ~0.0149 Hz/LSB. Use `WGPHASE[19:0] = phase_deg / 360 × 2^20` modulo one phase turn, `WGOFFSET[11:0]` for signed DC offset and `WGAMPLITUDE[10:0]` for unsigned amplitude. Analog scale also depends on HSDAC attenuation and gain. Equation 15 prose mislabels the phase register as WGOFFSET and suggests a wider frequency word. Register Tables 122–124 resolve both. The vendor driver distinguishes older CHIPID `0x5500` (denominator `2^26`, max code `0xFFFFF`) from `0x5501`/`0x5502` (use the Rev. G formula).
- Coherent DFT: choose an integer `k = fout × N / f_DFT_in`. Derive `f_DFT_in` from `DFTCON.DFTINSEL` and the enabled decimators. Sinc3 path is `f_ADC / OSR3`. Sinc2 path additionally divides by `OSR2`. Use the effective rate when sinc3 is bypassed.
- Trapezoid: set `WGDCLEVEL1/2`, `WGDELAY1/2`, `WGSLOPE1/2`. One period is hold level 1, ramp to level 2, hold level 2, ramp to level 1. Times are DAC update periods (320 kHz in the documented high-speed setup). Both slopes zero gives a square wave. Write `WGCON.TRAPRSTEN=1` to restart at level 1 with delay 1.
- For LPDAC waveforms use `LPDACCON0[6]=1` and the low-frequency internal oscillator as the system clock.

## Sleep and wake scheduling

- Separate 20-bit timer clocked from internal LFOSC (nominal 32.768 kHz in electrical specifications). Each sequence has distinct `SEQxWUPH/L` and `SEQxSLEEPH/L` counts. For a requested count interval use `code ≈ f_LFOSC × seconds`, split low 16 and high 4 bits, range `0..0xFFFFF` (~32 s full scale). Use actual LFOSC frequency when timing matters. At startup the timer loads the selected wake count. When it expires, the device wakes, the sequencer receives a trigger and the timer loads the sleep count.
- `SEQORDER` packs eight 2-bit IDs in slots A through H, A in bits 1:0. Set `CON.ENDSEQ[3:1]` to the last slot index 0–7 before wrap to A. Example A/B/C/D = 1/2/3/1 uses `SEQORDER=0x0079`, `ENDSEQ=3`.
- For sequencer-controlled hibernate, clear `PWRMOD.TMRSLPEN` (bit 2), set `PWRMOD.SEQSLPEN` (bit 3) and `TMRCON.TMRINTEN=1`, unlock `SEQTRGSLP` with `SEQSLPLOCK=0xA47E5`, and end the sequence by writing `SEQTRGSLP.TRGSLP=1`. Schedule the next trigger with room for execution and settling. If automatic timer sleep is enabled instead, the sleep interval must cover the entire sequence or the remaining instructions can be lost.
- Enable scheduling last with wake timer `CON.EN=1` and keep `CON.MSKTRG=0`. Rev. G Table 131 reverses the EN descriptions relative to the procedure and the vendor driver, which both use 1 to enable.

## Interrupts and GPIO

- Map INT0 or INT1 onto an available GPIO output using `GP0CON` and enable the pin with `GP0OEN`. Set event masks `INTCSEL0/1`, observe `INTCFLAG0/1`. `INTCCLR` acknowledges selected bits by writing ones and is shared. `INTCPOL.INTPOL` applies to both outputs. Table 140 gives `0` negative-edge and `1` positive-edge interrupt, while the GPIO narrative describes active-high assertion. Confirm physical polarity when configuring the host interrupt.
- IRQ indices: ADC 0, DFT 1, sinc2 2, temperature 3, ADC min/max/delta failures 4/5/6, mean 7, variance 8, custom 0–3 at 9–12, boot 13, sequencer end 15, timeout finished/error 16/17, FIFO full/empty/threshold/overflow/underflow 23–27, outlier 29, rejected sequence trigger 31. Trigger custom index `i` with a sequencer WRITE of `1 << i` to `AFEGENINTSTA`. Custom interrupt generation requires a sequencer write.
- For external inputs GPIO0–7 (GPIO0–2 on AD5941), disable output, enable input, select an alternate function for sequence triggers if needed, set `EIxCON.IRQxEN` to allow detection/wake and program `IRQxMDE` (0 rising, 1 falling, 2 both, 3 high level, 4 low level, and 5/6/7 alias 1/2/3). Acknowledge with `EICLR` bit `x`. An asserted level persists until the external source deasserts.
- For ordinary GPIO, `GP0IEN` enables inputs and `GP0IN` reads them. Preset `GP0OUT` before enabling the corresponding output with `GP0OEN`. Use `GP0SET`, `GP0CLR`, `GP0TGL` with bit masks for individual output changes. Disable unused pulls in `GP0PE`. GPIO2 lacks the pull-up listed for other pins.
- For synchronized outputs use mux code 2 and output-enable, then WRITE the desired bits to `SYNCEXTDEVICE` from the sequence.

| GPIO | Mux 0 | Mux 1 | Mux 2 | Mux 3 |
|---|---|---|---|---|
| 0 | INT0 | SEQ0 trigger | SYNC0 | GPIO |
| 1 | GPIO | SEQ1 trigger | SYNC1 | Deep sleep |
| 2 | POR | SEQ2 trigger | SYNC2 | EXTCLK |
| 3 | GPIO | SEQ3 trigger | SYNC3 | INT0 |
| 4 | GPIO | SEQ0 trigger | SYNC4 | INT1 |
| 5 | GPIO | SEQ1 trigger | SYNC5 | EXTCLK |
| 6 | GPIO | SEQ2 trigger | SYNC6 | INT0 |
| 7 | GPIO | SEQ3 trigger | SYNC7 | INT1 |
