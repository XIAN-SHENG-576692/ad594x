# Analog signal chains

[AD5940/AD5941 Rev. G, pp. 25–27 and 30–88](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5940-5941.pdf) · [Register addresses and resets](../assets/registers.tsv) · [Bit fields](../assets/register-fields.tsv) · [ADC multiplexer](../assets/adc-mux.tsv) · [TIA resistor settings](../assets/tia-resistors.tsv)

## Low power DAC and potentiostat (pp. 30–36)

- The potentiostat drives CE0 until RE0 equals VBIAS0. LPTIA regulates SE0 around VZERO0. DC bias in the RE0-to-SE0 direction is `VBIAS0 - VZERO0`. For direct CE0 buffering, close potentiostat feedback switch SW10 instead of sensing RE0.
- Enable the 2.5 V reference and its buffer with `LPREFBUFCON[1:0]=0`. Set `LPDACCON0[1:0]=01` to power up the DAC and enable writes. The default reference is the internal 2.5 V source (`LPDACCON0[2]=0`). Setting the bit selects AVDD. Keep `LPDACCON0[4:3]` equal. The `00` setting assigns 6 bits to VZERO0 and 12 to VBIAS0. The `11` setting swaps them.
- Pack `LPDACDAT0 = (code6 << 12) | code12`. Nominal 12-bit range ≈0.2–2.4 V, step `s = 2.2 V / 4095 ≈ 537.2 µV`. Nominal 6-bit range ≈0.2–2.366 V, step `64*s ≈ 34.38 mV`. Compute `V6 = 0.2 V + code6*64*s`. The ideal 12-bit transfer before ladder interaction is `V12 = 0.2 V + code12*s`.
- **Rev. G inconsistency (p. 31):** Equation 7 subtracts one LSB from modeled V12 when the 12-bit level is at or above the 6-bit level. The example instead decrements the written code when `code12 > 64*code6` and claims equality at `code12 == 64*code6`. These statements do not define a consistent correction at the boundary or its direction. Confirm the mapping on hardware before depending on exact bias or equality.
- Allow at least 10 system clocks at 16 MHz or one at 32 kHz for the data register update before sequenced hibernation. For a ¼-to-¾-scale step the specified ±2 LSB12 settling time is 1.5 s with 0.1 µF, or 500 µs with no load. Leave at least 0.4 V DAC output headroom to AVDD, or 0.6 V when driving LPTIA or the potentiostat. For waveform-generator excitation set `LPDACCON0[6]=1`, use the 32 kHz system clock and budget DAC settling between changes.
- Automatic DAC switching uses `LPDACCON0[5]`: 0 closes SW2/SW3, 1 closes SW0/SW4. For manual control set `LPDACSW0[5]=1` and set bits 4:0 for closed switches. This register's SW4/SW3/SW2/SW1/SW0 routes are direct potentiostat input, VBIAS0 pin/filter, direct LPTIA positive input, VZERO0 pin/filter and HSTIA positive input respectively. The LPDAC and LPTIA switch numbers belong to separate groups.

## Low power current loop (pp. 37–42)

- Clear `LPTIACON0[1]` for the potentiostat and `[0]` for the LPTIA. `[2]` selects half power. Bits `[4:3]` selects output-stage boost (01), higher bandwidth/quiescent current (10) or both (11). The normal mode is 00.
- Choose RTIA for worst-case current and ADC/TIA headroom. At PGA 1 or 1.5, the low-power section uses `abs(Imax)*RTIA <= 0.9 V` as a sizing rule. Enforce the input, output and common-mode limits for the actual gain and bias. Use signed differential voltage divided by actual RTIA, with sign defined by electrode-current direction. Internal RTIA uses force/sense connections to remove switch voltage drop.
- `LPTIACON0[12:10]` selects RLOAD. For RTIA codes 2–26 in `[9:5]`, effective `RTIA = nominal_setting + 100 Ω - RLOAD`. Code 1 uses `RTIA = 210 Ω - RLOAD` (200 Ω at RLOAD = 10 Ω). RLOAD of 1.6 kΩ requires a nominal RTIA of at least 2 kΩ. The 3.1 kΩ and 3.6 kΩ require at least 4 kΩ. Prefer calibration where absolute current accuracy matters.
- Fit 100 nF between RC0_0 and RC0_1 for loop stability. For external RTIA fit it across the same pins, write `LPTIACON0[9:5]=0` to open internal RTIA and close `LPTIASW0[9]`. Keep SW9 open for internal RTIA. For DC output filtering use `LPTIACON0[15:13]=7` (1 MΩ) with 1 µF at AIN4/LPF0. Select the filtered ADC channel for DC or the direct output for faster measurements.
- SW0 enables antiparallel RTIA diodes for gain changes. Their leakage may exceed 1 nA at >200 mV across the pair or 1 µA at >500 mV. SW1 shorts SE0 to the LPTIA output for startup charging. Overcurrent clamping has duration and repetition limits in the electrical specifications.

| Measurement | `LPDACCON0[5]` | `LPDACSW0[5:0]` | `LPTIASW0[13:0]` |
|---|---:|---:|---:|
| Standard DC current | 0 | ignored with override clear | 0x302C |
| DC current with RTIA diode clamp | 0 | ignored with override clear | 0x302D |
| Startup charging with SW1 | 0 | ignored with override clear | 0x302E |
| Zero-bias sensor | 0 | ignored with override clear | 0x306C |
| Two-lead sensor, CE0–RE0 short | 0 | ignored with override clear | 0x342C |
| VBIAS pulse, LPTIA readout | 1 | 0x32 | 0x0014 |
| VBIAS pulse or voltammetry, HSTIA readout | 1 | 0x31 | 0x0094 |
| Unity-gain DAC check at CE0 and RC0_1 | 0 | ignored with override clear | 0x04A4 |

## High speed excitation and TIA (pp. 43–53)

- Set `AFECON[20,11,10,9,6]` for the HSDAC reference, HSTIA, instrumentation amplifier, excitation buffer and HSDAC respectively. Keep `AFECON[19]=1` and clear `[5]` for the high-power reference. Enable `[14]` for waveform-generator drive. Drive CE0 from the excitation amplifier, route RE0 to its P feedback node for a three-electrode cell and route SE0 to HSTIA. Disconnect the low-power potentiostat from CE0 and LPTIA from SE0. Pair HSDAC excitation with HSTIA to maintain stability.
- For biased AC impedance, transfer VZERO0 to the HSTIA positive input (`HSTIACON[1:0]=01` with the corresponding LPDAC switch closed) and set `AFECON[21]=1` for the DC buffers. The DC bias remains `VBIAS0 - VZERO0`. The alternative HSTIA common-mode source is internal 1.11 V (`HSTIACON[1:0]=00`).
- `HSDACDAT[11:0]` is centered at `0x800`. Use `Vdiff = (code - 2048) / 2048 * 0.4044 V * G * A` where `G` is 2 or 0.25 (`HSDACCON[12]=0/1`) and `A` is 1 or 0.2 (`HSDACCON[0]=0/1`). Nominal bipolar code limits are 0x200–0xE00. Typical spans for `(G,A)` are ±607 mV (2,1), ±75 mV (0.25,1), ±121.2 mV (2,0.2) and ±15.14 mV (0.25,0.2).
- For a generated sinusoid, `Vpp = WGAMPLITUDE / 2047 * 0.8088 V * G * A` (Eq. 11). Respect direct DAC limits, DC bias and amplifier headroom when selecting span, offset and drive topology.
- Use low power below 80 kHz (`PMBW[0]=0`, 16 MHz DAC/ADC clocks, `HSOSCCON[2]=1` for internal oscillator) and high power above 80 kHz through 200 kHz (`PMBW[0]=1`, 32 MHz DAC/ADC clocks, `HSOSCCON[2]=0` for internal oscillator). Rev. G p. 43 describes dividing the system clock by one, but pp. 133 and 135 limit the system clock to 16 MHz. For 32 MHz analog operation from the internal oscillator set the system divider to two before switching and retain a 32 MHz analog clock. Table 1 impedance tests list both modes at exactly 80 kHz. `PMBW[3:2]` sets both the DAC reconstruction and ADC antialias filters. Values 01, 10 and 11 correspond to 50, 100 and 250 kHz ranges respectively. Select a cutoff above the excitation frequency.
- For DFT, retain the Hann window (`DFTCON[0]=1`). P. 45 recommends `HSDACCON[8:1]=0x1B` at 16 MHz and `0x07` at 32 MHz. P. 45 also claims a divisor of seven in both modes, while the p. 47 register definition divides ACLK by the programmed field directly. Treat low-mode register and update-rate claims as conflicting and verify actual timing before hardcoding it.
- HSDAC offset is application-calibrated. With nominal zero code, route both HSDAC feedback and HSTIA through a precision RCAL between RCAL0 and RCAL1. Close DR0 and PR0 to RCAL0, and NR1 and TR1 to RCAL1, with main TIA feedback selected. Measure P/N differential ADC voltage (`MUXSELP=0x24`, `MUXSELN=0x14`) and trim to near zero. Use `DACOFFSET` or `DACOFFSETATTEN` for low power, `DACOFFSETHS` or `DACOFFSETATTENHS` for high power, selecting the attenuated register when attenuation is enabled. Recalibrate after changing excitation gain or attenuator mode. `DACGAIN` is an optional span correction shared among modes. Unlock these protected registers with `CALDATLOCK=0xDE87A5AF`. Lock again after writes with `0xDE87A5A0`.
- `AFECON[11]=1` powers HSTIA. Main RTIA uses `HSRTIACON` (200 Ω–160 kΩ). DE0 has its own `DE0RESCON` (50 Ω–160 kΩ nominal RTIA, 0/10/30/50/100 Ω RLOAD). Use T9 closed and T10 open for main RTIA, or T9 open and T10 closed for internal DE0 RTIA. T9/T10 are `SWCON[17]/[18]` in grouped mode and `TSWFULLCON[8]/[9]` in full-control mode. SE0 and AFE3 have nominal fixed 100 Ω load paths. `HSRTIACON` also controls the feedback capacitor and protection diode.
- For external HSTIA RTIA, connect a resistor from DE0 to one of AIN0/1/2/3, route that AIN pin through the T switches to HSTIA inverting input, set `DE0RESCON=0x97` to connect DE0 to HSTIA output and `HSRTIACON[3:0]=0xF` to open internal RTIA. Figure 29 shows T10 open for this loop.

DE0 resistance lookup. Each cell gives the hexadecimal `DE0RESCON[7:0]` code and effective RTIA in Ω, from Table 36. Code 0xFF disconnects both resistors.

| RLOAD Ω | Nominal 50 Ω | 100 Ω | 200 Ω | 1 kΩ | 5 kΩ | 10 kΩ | 20 kΩ | 40 kΩ | 80 kΩ | 160 kΩ |
|---:|---|---|---|---|---|---|---|---|---|---|
| 0 | 00 / 50 | 18 / 100 | 38 / 200 | 58 / 1100 | 60 / 5100 | 68 / 10100 | 70 / 20100 | 78 / 40100 | 80 / 80100 | 88 / 160100 |
| 10 | 09 / 50 | 21 / 100 | 39 / 190 | 59 / 1090 | 61 / 5090 | 69 / 10090 | 71 / 20090 | 79 / 40090 | 81 / 80090 | 89 / 160090 |
| 30 | 12 / 50 | 2A / 100 | 4A / 210 | 5A / 1070 | 62 / 5070 | 6A / 10070 | 72 / 20070 | 7A / 40070 | 82 / 80070 | 8A / 160070 |
| 50 | 1B / 50 | 33 / 100 | 4B / 190 | 5B / 1050 | 63 / 5050 | 6B / 10050 | 73 / 20050 | 7B / 40050 | 83 / 80050 | 8B / 160050 |
| 100 | 34 / 50 | 3C / 100 | 54 / 200 | 5C / 1000 | 64 / 5000 | 6C / 10000 | 74 / 20000 | 7C / 40000 | 84 / 80000 | 8C / 160000 |

## ADC measurement and postprocessing (pp. 54–73)

- Configure references, `ADCBUFCON` (0x005F3D04 low power or 0x005F3D0F high power), `ADCCON` input muxes/gain and `ADCFILTERCON`. Power the ADC (`AFECON[7]`), allow settling and start conversions (`AFECON[8]`). Gain `ADCCON[18:16]` codes 0–4 select 1, 1.5, 2, 4, 9. Keep ADC pins and common-mode voltage in 0.2–2.1 V. Maximum pseudo-differential swings from VBIAS_CAP are ±0.9/0.9/0.6/0.3/0.133 V at gains 1/1.5/2/4/9 respectively. Allow 20/40/60 µs after a channel switch for 250/100/50 kHz antialias cutoff, plus digital settling. With internal DC offset cancellation enabled (`ADCCON[15]`), PGA gain must be 4.
- `ADCDAT[15:0]` is unsigned offset binary and can carry raw or filtered samples. Convert the zero-centered differential input with `Vdiff = (code - 32768) * Vscale / (32768 * PGA)`. The scale is actual ADC VREF (1.82 V typical) for gain 1/2/4/9 and 1.835 V for gain 1.5. Add measured VBIAS_CAP (1.11 V typical) when `MUXSELN=0x08` to recover absolute single-ended voltage. The ADC selects a calibration pair by channel or auxiliary PGA setting. Offset is a signed 15-bit value in quarter ADC codes. Gain examples use `gain_code / 16384`. Code 0x4000 gives unity and zero is invalid. Tables describing the gain field as signed conflict with their positive example encodings. Unlock writes with CALDATLOCK as for HSDAC.
- `REPEATADCCNV[0]` enables finite repeated conversions. `NUM=0` is undefined. Table 52 states `NUM=1` gives one and `NUM=0xFF` gives 256. The intermediate count mapping is not specified.

| Measurement | `ADCCON[5:0]` positive | `ADCCON[12:8]` negative |
|---|---|---|
| Single-ended pin voltage | AINx, CE0, RE0, SE0 or DE0 per mux table | 0x08 VBIAS_CAP |
| Filtered low power DC current | 0x14 AIN4/LPF0 | 0x02 LPTIA_N |
| Direct low power current | 0x21 LPTIA_P | 0x02 LPTIA_N |
| High speed current / impedance | 0x01 HSTIA output | 0x01 HSTIA negative input |
| Die temperature | 0x0B TEMPSENS_P | 0x0B TEMPSENS_N |

- ADC rate `fs`: 800 kSPS on 16 MHz and `ADCFILTERCON[0]=1`, or 1.6 MSPS on 32 MHz and `[0]=0`. Clear bit 6 to use sinc3. Its output rate is `fs / SINC3_OSR`, then sinc2 output is divided again by `SINC2_OSR`. Include filter startup/group delay in sequencer waits. Sinc3 bypass enables the wideband DFT path for 200 kHz.
- Oversampling code order starts at zero. `SINC3OSR[13:12]`: 5, 4, 2, 5. `SINC2OSR[11:8]`: 22, 44, 89, 178, 267, 533, 640, 667, 800, 889, 1067, 1333. Higher sinc2 codes are not specified.
- For mains rejection set `AFECON[16]=1`, clear `ADCFILTERCON[4]` and keep sinc3 enabled. Read SINC2DAT. The notch adds no decimation. Rev. G Table 41 combinations for simultaneous 50/60 Hz rejection appear below. Settling is 37 ms for all listed combinations.

| `ADCFILTERCON[13:8]` | ADC clock | Sinc3 / sinc2 OSR | Output SPS (nominal) |
|---|---:|---:|---:|
| 0x03 | 16 MHz | 5 / 178 | 900 |
| 0x27 | 16 MHz | 2 / 667 | 600 |
| 0x2B | 16 MHz | 2 / 1333 | 300 |
| 0x2B | 32 MHz | 2 / 1333 | 600 |

- To enable DFT, set `AFECON[15]`, select `DFTCON[21:20]` (0/3 sinc2, 1 calibrated raw or sinc3 per bypass, 2 uncorrected raw at 800 kSPS only). The average path overrides this mux when `ADCFILTERCON[7]=1`. Bits `[15:14]` 0–3 average 2/4/8/16 samples. `DFTCON[7:4]=n` captures `2^(n+2)` samples for `0<=n<=12`. Sign-extend each result from 18-bit two's complement in DFTREAL and DFTIMAG. `hypot(real, imag)` and `atan2(imag, real)` yield the magnitude and angle in the returned complex representation.
- ADCMIN/ADCMAX compare thresholds (interrupt bits 4/5), ADCMINSM/ADCMAXSMEN set hysteresis and ADCDELTA detects an excessive change between consecutive codes (bit 6). Enable statistics with `STATSCON[0]=1`. Bits `[6:4]` 0–4 select 128/64/32/16/8 samples. Read 16-bit STATSMEAN and 31-bit STATSVAR. The encoding of `STATSCON[11:7]` is not specified.
- For die temperature, enable `AFECON[12]` and power ADC. Select the temperature mux pair and gain 1.5. Start `AFECON[13]` and `[8]`. For chopped operation set `TEMPSENS[3:1]=001` (6.25 kHz) and average an even number of successive conversions. `T_°C = sample / (PGA * 8.13) - 273.15`, with sample from TEMPSENSDAT or the chopped average. Temperature uses its dedicated gain and offset when selected as the positive mux input.

## Switch matrix and references (pp. 74–88)

Grouped switch encodings (Table 83). Each code closes only the listed switch or switches. T9 and T10 use their separate control bits.

| Grouped field | Codes 0x0 through 0xF (selected switches) |
|---|---|
| `TMUXCON[15:12]` | open, T1, T2, T3, T4, T5, T6, T7, TR1, all, open, open, open, open, open, open |
| `NMUXCON[11:8]` | NL, N1, N2, N3, N4, N5, N6, N7, reserved, N9, NR1, NL2, NL2, NL2, NL2, open |
| `PMUXCON[7:4]` | PL, PR0, P2, P3, P4, P5, P6, P7, P8, P9, reserved, P11, reserved, PL2, PL2, open |
| `DMUXCON[3:0]` | open, DR0, D2, D3, D4, D5, D6, D7, D8, all, open, open, open, open, open, open |

Full-control switch endpoints (Figure 36 and Tables 84–87). Tuples are `bit:switch:endpoint`. Endpoint directions follow the corresponding internal group node.

| Register | Internal node | Routes |
|---|---|---|
| DSWFULLCON | Excitation output | 0:DR0:RCAL0, 1:D2:AIN1, 2:D3:AIN2, 3:D4:AIN3, 4:D5:CE0, 6:D7:SE0, 7:D8:AFE3 |
| PSWFULLCON | Excitation P | 0:PR0:RCAL0, 1:P2:AIN1, 2:P3:AIN2, 3:P4:AIN3, 4:P5:RE0, 5:P6:AFE2, 6:P7:SE0, 7:P8:DE0, 8:P9:AFE3, 10:P11:CE0, 13:PL:excitation output, 14:PL2:1.82 V LDO through resistance |
| NSWFULLCON | Excitation N | 0:N1:AIN0, 1:N2:AIN1, 2:N3:AIN2, 3:N4:AIN3, 4:N5:SE0 through RLOAD, 5:N6:DE0 feedback/load junction per Figure 36, 6:N7:AFE3 through RLOAD, 8:N9:SE0 direct, 9:NR1:RCAL1, 10:NL:HSTIA inverting input, 11:NL2:1.82 V LDO through resistance |
| TSWFULLCON | HSTIA inverting input | 0:T1:AIN0, 1:T2:AIN1, 2:T3:AIN2, 3:T4:AIN3, 4:T5:SE0 through RLOAD, 5:T6:DE0 direct for calibration, 6:T7:AFE3 through RLOAD, 8:T9:main RTIA feedback, 9:T10:DE0 load and feedback junction, 11:TR1:RCAL1 |

Figure 36 also shows D6 and P12 connecting AFE1, but Tables 84 and 86 leave their control bits reserved. Their full-control encoding is not specified. Grouped mode exposes D6 via `SWCON[3:0]=0x6`. Table 85 describes N6 as SE0, which conflicts with the DE0 loop connection shown in Figures 28 and 36. The PR0 endpoint is shown at excitation P in Figure 36 and Table 86. P. 74 mistakenly calls it the negative input.

- Reset opens the switch matrix. For grouped mode clear `SWCON[16]` and select per-group mux codes in SWCON. For full control write `DSWFULLCON`, `NSWFULLCON`, `PSWFULLCON` and `TSWFULLCON` (1 closes), then write `SWCON[16]=1` to apply. Use DSWSTA, PSWSTA, NSWSTA and TSWSTA for readback. Account for low-power loop switches when routing CE0/RE0/SE0. AFE1/2/3 also support ADC inputs.
- For hibernation with DC bias retained, p. 74 recommends closing PL, PL2, NL and NL2 to the internal 1.82 V LDO to reduce high-speed-path leakage. Keep the required low-power reference/DAC/amplifiers active. `SWMUX[3]=1` connects AIN2 and AIN3 to the AIN4/LPF0 common-mode source through 10 MΩ paths.
- Decouple the low-power 2.5 V reference at VREF_2V5, the 1.82 V ADC reference at VREF_1V82 and the 1.11 V input bias at VBIAS_CAP. An external ADC reference connects across VREF_1V82 and AGND_REF. The internal ADC reference is used by default.
- For active sampling keep `BUFSENCON[4]` and `[0]` enabled for 1.11 V and 1.82 V high-power buffers, and `[1]` enabled for high-speed ADC input current limiting. Bits 5 and 2 enable the low-power buffers to keep the decoupling capacitors charged for quicker wake. Leave discharge controls [6] and [3] clear for normal operation. Bit 8 outputs buffered 1.82 V onto AIN3/BUF_VREF1V82.
