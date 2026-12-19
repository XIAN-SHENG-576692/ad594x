# AD5940 / AD5941 hardware

Source: [Analog Devices AD5940/AD5941 datasheet Rev. G](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5940-5941.pdf), pp. 1–24, 104, 137–142. Package assignments in [pins.tsv](../assets/pins.tsv) follow Table 7 and the exposed-pad note in Figure 5. Comma-separated pin cells list all contacts for that signal. AD5940 ball coordinates use the top view with balls down.

## Board connections

- AVDD and DVDD each operate at 2.8–3.6 V. Keep their difference within 0.3 V. Apply DVDD before enabling IOVDD. IOVDD supports 2.8–3.6 V or 1.62–1.98 V.
- Join both AVDD contacts and both AGND contacts. Route AGND_REF as the analog reference return. Ground the AD5941 exposed pad. Leave all DNC contacts open.
- AD5940 exposes GPIO0–GPIO7 and AIN6. AD5941 exposes GPIO0–GPIO2 and omits AIN6. Check the package before assigning sequencer or external-interrupt GPIOs.
- Place a precision RCAL resistor between RCAL0 and RCAL1 for impedance/excitation calibration. Select its value for the intended measurement range and allowable drive. Route CE0 for counter-electrode drive, RE0 for reference feedback, and SE0 for sense-electrode current. Use DE0 or other matrix nodes when called for by the high speed topology.
- Active-low RESET pulse width ≥1 µs. POR monitors DVDD. Table 1 gives power-on threshold 1.59/1.62/1.72 V min/typ/max, power-down threshold 1.799/1.800/1.801 V min/typ/max, and 110 ms for the interval during which DVDD must stay above the power-down threshold after passing the power-on threshold.
- XTALI/XTALO are the crystal pair, labeled 16 MHz in Table 7. Table 1 lists 16 MHz and 32 MHz for the external oscillator and 1.1 V low / 1.7 V high input levels for XTALI. XTALI/XTALO capacitance is listed as 10 pF in the digital-input subsection and 8 pF in the oscillator subsection.

| Pin | Bypass or connection |
|---|---|
| VREF_1V82 | 4.7 µF recommended in Table 7. Table 1 reference characterization uses 470 nF to AGND. |
| VREF_2V5 | 470 nF to AGND |
| VBIAS_CAP | 470 nF to AGND. Internal ADC bias near 1.11 V. Reserve this node for internal biasing and decoupling. |
| DVDD_REG_1V8 | 470 nF |
| AVDD_REG | Analog regulator bypass. Capacitance not specified in Table 7. |
| VBIAS0, VZERO0 | 100 nF each per Table 7 |
| RC0_0, RC0_1, RC0_2, AIN4/LPF0 | Populate for the chosen LPTIA feedback/filter topology. RC0_2 may be left open when unused. |

## Interface electrical limits

| Signal level | IOVDD = 2.8–3.6 V | IOVDD = 1.62–1.98 V |
|---|---:|---:|
| Input low max | 0.25 × IOVDD | 0.30 × IOVDD |
| Input high min | 0.57 × IOVDD | 0.70 × IOVDD |
| Output low max | 0.35 V at 2 mA sink | 0.45 V at 1 mA sink |
| Output high min | IOVDD − 0.4 V at 2 mA source | IOVDD − 0.5 V at 1 mA source |

Stress limits from Table 5: AVDD, DVDD, IOVDD −0.3–3.9 V relative to their grounds. Analog inputs −0.3 V to AVDD + 0.3 V. Digital pins −0.3 V to DVDD + 0.3 V. AGND relative to DGND ±0.3 V. Total GPIO current limit ±30 mA, junction limit 150°C, storage −65°C to +150°C. Operating limits appear separately above and in the package table.

### SPI timing

Host drives CS, SCLK, MOSI. Target drives MISO. Sample MOSI at the target and MISO at the host on SCLK rising edges. Launch on falling edges. Keep SCLK below the device system clock and ≤12.5 MHz. Frame complete bytes under active-low CS with most significant bit first.

| Table 4 symbol | Interval | Bound |
|---|---|---:|
| t1 | CS assertion to MISO valid | ≤190 ns |
| t2 | CS assertion to first SCLK edge | ≥5 ns |
| t3 | SCLK high | ≥40 ns |
| t4 | SCLK low | ≥40 ns |
| t5 | SCLK period | ≥80 ns |
| t6 | SCLK falling to MISO valid | ≤27 ns |
| t7 | MOSI setup before rising SCLK | ≥5 ns |
| t8 | MOSI hold after rising SCLK | ≥5 ns |
| t9 | Final SCLK falling edge to CS rising | ≥19 ns |
| t10 | CS deselected interval | ≥80 ns |
| tWK | Device wake | 22 µs typical |

Table 1 separately lists 30 ms typical for AFE startup and SPI communication at a 16 MHz processor clock, and 80 µs typical / 180 µs maximum for ADC wake after hibernation. The relationship between the 30 ms entry and SPI tWK is not specified.

## Measurement limits and reference loads

- ADC: 16 bits, raw 800 kSPS at 16 MHz and 1.6 MSPS at 32 MHz. Decimation by 4 yields 200/400 kSPS respectively. Externally applied ADC input range 0.2–2.1 V. For gains 1, 1.5, 2, 4, 9, apply respective pseudo-differential limits ±0.9, ±0.9, ±0.6, ±0.3, ±0.133 V relative to ADC bias.
- ADC mux change settling before sinc3: 20 µs with 250 kHz antialias cutoff, 40 µs with 100 kHz, 60 µs with 50 kHz. Add digital filter settling.
- Select TIA feedback gain to keep the output and ADC within headroom, including DC bias and AC excursion. Maximum characterized HSTIA sink/source is ±3 mA with output excursion <±900 mV at ADC PGA gain 1. LPTIA/potentiostat input common-mode window is 0.3 V to AVDD − 0.6 V. Potentiostat normal/high-current output limits are ±0.75/±3 mA.
- Switch resistance is material in current paths. Typical/max: T/TR1 40/80 Ω (T5,T7 30/52 Ω), D/DR0 35/70 Ω, P/N voltage-sense switches 1/5 kΩ. Use the voltage-sense paths to avoid counting current-path drops in measured impedance.
- High speed reference test (Figure 17): three-resistor star with excitation from D, feedback via P/N, current measurement at T/HSTIA, and parasitic capacitances C1/C2 to ground. Table 1 permits 100 pF for R2 + R3 ≤100 Ω and R1 ≤100 Ω, 50 pF for R2 + R3 ≤500 Ω and R1 ≤100 Ω, and 40 pF for R2 + R3 ≤1600 Ω and R1 ≤800 Ω at ≥1 kHz. Table 1 also lists excitation-stage external capacitance on SE0, DE0, AINx, and RCAL0/1 as 100 pF below 80 kHz in low power mode and 80 pF above 80 kHz in high power mode. Apply the tighter relevant limit.
- Both on-chip references (1.82 V high power, 2.5 V low power) are specified ±5 mV at 25°C. Temperature coefficient min/typ/max: −20/±5/+20 ppm/°C for 1.82 V, −25/±10/+25 ppm/°C for 2.5 V.

| Output rate (Hz) | Sinc3 OSR | Sinc2 OSR | RMS noise (µV) at gains 1 / 1.5 / 2 / 4 / 9 | Settling without / with mains notches |
|---:|---:|---:|---|---|
| 200000 | 4 | bypassed | 72.43 / 49.732 / 37.83 / 18.93 / 8.62 | 16.25 / 16.25 µs |
| 9090 | 4 | 22 | 29.29 / 19.59 / 10.4 / 6.687 / 4.42 | 236.25 / 236.25 µs |
| 900 | 5 | 178 | 24.0 / 17.11 / 12.832 / 6.416 / 1.018 | 2.245 / 37 ms |

Effective bits = log₂(full input span / RMS noise). Peak-to-peak effective bits = log₂(full input span / (6.6 × RMS noise)).

## Application topology

| Use | Signal path and constraints |
|---|---|
| Low bandwidth two-wire EDA | LPDAC → low power potentiostat/sensor → LPTIA → ADC → DFT. Example 100 Hz excitation, 4 Hz output data rate, 300 Hz loop maximum. Table 1 example: 65 µA at DFT length 16 with the receive chain duty cycled. |
| Four-wire body impedance | High speed DAC/excitation amplifier drives outer electrodes, separate inner voltage-sense electrodes feed measurement nodes, HSTIA senses return current, ADC/DFT produces complex results. Characterization example at 50 kHz uses 0.6 Vpp excitation, RTIA = 1 kΩ, CTIA = 32 pF, RLIMIT = 1 kΩ, coupling capacitors 15 nF (CISO1) and 470 nF (CISO2–CISO4). Maximum loop frequency 200 kHz. |
| Potentiostat | Choose low or high bandwidth and wire 2, 3, or 4 electrodes through the switch matrix. Low bandwidth supports one reference electrode. High bandwidth supports one or two. Set the DC bias with the LPDAC when superimposing high speed AC excitation. |
| Shared bioimpedance and ECG electrodes | AD594x GPIO controls shutdown of the external AD8232/AD8233 ECG front end. For impedance, isolate the ECG front end and connect the AD594x excitation/receive loop. For ECG, switch electrodes to the ECG front end and route its output to AD594x AINx for ADC/FIFO acquisition. |
| Liquid analysis | Measure two-wire conductivity with the high power excitation loop. Buffer the pH signal externally before the ADC. Figure 57 uses separate analog inputs for pH and oxidation/reduction. Schedule acquisition and FIFO reporting with the sequencer. |

## Package and ordering

| Model | Package | Ambient | Ordering |
|---|---|---|---|
| AD5940 | CB-56-3, 56-ball WLCSP, 4.16 × 3.56 mm | −40°C to +85°C | AD5940BCBZ-RL (5000), AD5940BCBZ-RL7 (1500) |
| AD5941 | CP-48-4, 48-lead LFCSP with EP, 7 × 7 × 0.75 mm | −40°C to +85°C | AD5941BCPZ, AD5941BCPZ-RL7 (750) |
| AD5941W | CP-48-4, 48-lead LFCSP with EP, 7 × 7 × 0.75 mm | −40°C to +105°C | AD5941WBCPZ-RL7 (750), automotive qualified |

Thermal θJA/θJC (JEDEC 2S2P board): CB-56-3 33.0702/0.0642 °C/W, CP-48-4 32.03/2.85 °C/W. MSL 3. ESD ratings: 4 kV HBM, 750 V FICDM, and 100 V MM. Evaluation boards: EVAL-AD5940BIOZ for bioelectric work, EVAL-AD5940ELCZ and EVAL-AD5941ELCZ for electrochemistry.
