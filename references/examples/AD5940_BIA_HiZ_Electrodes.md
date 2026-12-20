# AD5940_BIA_HiZ_Electrodes

Estimate four electrode impedances and the body-equivalent impedance from six high-speed current measurements. Use a four-terminal fixture on CE0 and AIN1/2/3 and a 10 kΩ calibration resistor between RCAL0 and RCAL1.

1. Hardware-reset and initialize the AFE. Run HFOSC at 32 MHz, with ADC clock undivided and system clock divided by two. The source also enables HFXTAL and LFOSC and uses LFOSC for the 2.5 Hz wake-up schedule. Configure high-power AFE mode with 250 kHz bandwidth, 1 kΩ high-speed RTIA, ADC PGA ×1.5, SINC3 OSR 2 and a Hann-windowed 16,384-point DFT fed by SINC3. The waveform uses an 800 mVpp amplitude scale, buffer gain ×2, HSDAC gain ×1 and a fixed 50 kHz tone.
2. Allocate 4 KiB to the DFT FIFO and 2 KiB to sequence SRAM. Route the 12-word FIFO threshold through INTC0 to GP0 and enable INTC1 flags for polling. GP2 is a trigger input and GP1/4/5/6 are synchronization outputs. Build the sequences at SRAM word 0 with a 512-word host buffer. Initialization also runs a separate RTIA calibration. Start continuous wake-up timer sequence 0.
3. Pulse GP6 during a measurement. For each routing below, sample the HSTIA differential output, allow 50 µs for the enabled waveform and ADC to settle, and wait for the DFT. Include the internal RTIA in every T selection. Open the drive and current return paths and enter hibernate after the sixth capture.

   | Capture | D and P connections | N and T connections |
   | --- | --- | --- |
   | RCAL | RCAL0 | RCAL1 |
   | 1 | CE0 | AIN1, AIN2, AIN3 |
   | 2 | CE0, AIN1, AIN3 | AIN2 |
   | 3 | CE0, AIN1, AIN2 | AIN3 |
   | 4 | CE0, AIN2, AIN3 | AIN1 |
   | 5 | CE0, AIN2 | AIN1, AIN3 |

4. Drain 12 FIFO words per frame. Sign-extend each 18-bit word. For this example's phasor convention, use the negative of the stored real component and the stored imaginary component. Multiply the RCAL phasor by RCAL and divide it by each fixture phasor in capture order to get A1 through A5.
5. To recover E1 and E2, use a, b and c as the reciprocals of A1, A2 and A5. Form the denominator as the sum of the three squares minus twice the sum of the three pairwise products. Divide negative twice the sum of c and b minus a by this denominator to obtain E1. Exchange a and b for E2. Repeat with A3, A4 and A5 for E3 and E4. Subtract the parallel equivalents of E1/E2 and E3/E4 from A5 to obtain body impedance. The calculation assumes nonzero divisors throughout.
6. Stream E1, E2, E3, E4 and body impedance after the frequency header. The default format prints each magnitude in Ω and phase in degrees. The alternate format prints real and imaginary parts in Ω. The optional 100-point logarithmic sweep from 10 kHz to 150 kHz is disabled. Its calibration branch reads the table at the post-loop index and assigns one destination twice, so the shipped fixed-frequency configuration is the reproducible path.

- [Upstream example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_BIA_HiZ_Electrodes)
- [Analog front end](../parsed-datasheet/docs/analog.md)
