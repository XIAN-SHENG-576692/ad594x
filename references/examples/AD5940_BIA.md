# AD5940_BIA

Measure four-terminal body-equivalent impedance on an EVAL-AD5940BIOZ fixture. Drive the load through CE0 and return current through AIN1 into the high-speed TIA. Sense voltage between AIN3 (positive) and AIN2 (negative) with a separate pair of connections. Use the board's 10 kΩ RCAL to calibrate the nominal 1 kΩ RTIA.

1. Hardware-reset and initialize the AFE. Run the ADC and system from 16 MHz HFOSC and enable LFOSC for wake-up timing. Allocate 4 KiB to the DFT FIFO and 2 KiB to sequence SRAM. Enable INTC1 flags for polling and route the FIFO threshold through INTC0 to GP0. Configure GP2 as a trigger input and GP1/4/5/6 for synchronization. The measurement sequence pulses GP6.
2. Use low-power AFE mode with 250 kHz bandwidth, ADC PGA ×1, SINC3 OSR 2 and a Hann-windowed 8,192-point DFT fed by SINC3. Set the DAC amplitude scale to 800 mVpp, excitation-buffer gain to ×2 and HSDAC gain to ×1. Start at a fixed 50 kHz. The optional logarithmic sweep has 100 points from 10 kHz to 150 kHz. Calibration measures RTIA magnitude and phase at the active frequency or for each sweep point. The sweep changes the waveform while keeping the configured AFE mode and capture settings.
3. Store the initialization and measurement sequences at SRAM word 0 using a 512-word host buffer. Trigger sequence 0 periodically with the wake-up timer. The firmware requests 20 Hz and caps this rate using the generated sequence duration. Acquisition repeats until stopped.
4. After a 250 µs wake delay, set D and P to CE0, N to AIN1 and T to AIN1 plus internal RTIA. Capture the differential HSTIA output, then AIN3 minus AIN2. Allow 50 µs to settle before each DFT. Release the drive path and hibernate after both captures.
5. On each GP0 interrupt, drain four FIFO words per record in order of current-sense DFT, then voltage DFT. Sign-extend the 18-bit words and reverse the stored imaginary sign. Multiply the voltage/current-sense magnitude ratio by calibrated RTIA magnitude. Subtract current-sense phase from voltage phase and add calibrated RTIA phase. Print the completed excitation frequency in Hz, impedance magnitude in Ω and phase in degrees over UART.

- [Upstream example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_BIA)
- [Analog front end](../parsed-datasheet/docs/analog.md)
