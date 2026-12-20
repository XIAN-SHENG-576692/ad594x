# Calibrate high-speed DAC offset

Run after hardware reset and AFE initialization. Select low-power mode with 250 kHz analog bandwidth. Supply the ADC and system clocks from internal HFOSC, enable LFOSC and leave the crystal disabled. The demo sets 32 MHz HFOSC with both dividers at 1 while passing a 16 MHz ADC clock to PGA calibration and leaving that calibration's system clock field unset. Use validated clocks and supply their actual frequencies to the calibration driver when reproducing the procedure.

1. Calibrate unity-gain PGA offset with SINC3 OSR 4, SINC2 OSR 1333, references 1.11 V and 1.82 V and a 10 ms timeout. Run HSDAC offset calibration at excitation-buffer gain 2 and HSDAC gain 1, with the same OSRs.
2. Calibrate PGA offset at gain 4. Repeat HSDAC offset calibration for the other three gain pairs in the order below.
3. The driver calibrates through the board’s RCAL path. It applies a midscale DAC code, biases HSTIA from LPDAC VZERO, routes D and P to RCAL0 and N and T to RCAL1, then measures the P-to-N error at unity or 4× gain. It clears the applicable offset register before measuring, scales the difference from ADC midscale to DAC offset units and writes the result under the calibration unlock.
4. Check return values to verify calibration. The demo prints progress and completion and discards those return values.

| Excitation buffer gain | HSDAC gain | Nominal bipolar range listed in the demo |
| --- | --- | --- |
| 2 | 1 | ±607 mV |
| 2 | 0.2 | ±121.2 mV, printed as 125 mV |
| 0.25 | 1 | ±75 mV |
| 0.25 | 0.2 | ±15.14 mV |

HSDAC calibration is specific to the gain pair and the AFE power mode. This demo performs all four calls in low-power mode. High-power mode has separate offset registers and requires its own calibration.

[Upstream HSDAC calibration](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_HSDACCal) · [DAC calibration reference](../parsed-datasheet/docs/analog.md)
