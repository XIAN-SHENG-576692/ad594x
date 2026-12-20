# AD5940_SqrWaveVoltammetry

Step a low-power potentiostat through a square-wave bias scan and report the individual current samples in pulse order. The default scans from −400 mV toward 0 mV and back, with 1.3 V VZERO, 750 Hz nominal pulse frequency, a 150 mV pulse excursion, and a 5 mV staircase increment.

[Upstream source](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_SqrWaveVoltammetry)

## Setup

- Connect CE0, RE0, and SE0 to counter, reference, and sense. Fit 10 kΩ RCAL. Reset and initialize the AFE. Run the ADC and system at 16 MHz and measure LFOSC against the system clock over 1 s. Reserve the first 16 command words for that measurement. Assign 2 KiB to commands and 4 KiB to the sinc3 FIFO, with a threshold of 1023 words.
- Use the 2.5 V LPDAC reference, 12-bit VBIAS to the potentiostat, and 6-bit VZERO to the LPTIA. Use LPAMP0 boost level 3, 1 kΩ internal RTIA, 20 kΩ filter resistor, shorted load, and switches 2 and 4. For external RTIA, open the internal resistor, use switches 2, 4, 5, 9, and 13, and enter the external resistance. Calibrate internal RTIA against RCAL with a Hann-windowed 2048-point DFT on sinc2/notch, OSRs 4 and 22, and the approximately 266 Hz programmed tone. UART prints the resulting magnitude and phase.
- Use LPTIA0 P/N as ADC inputs, PGA gain 1.5, raw rate 800 kSPS, and sinc3 OSR 4. Select low-power mode and 250 kHz analog bandwidth. Route FIFO threshold, end-of-sequence, and custom interrupt 0 through INTC0 to GP0. GP1 is configured as sleep status and GP2 marks ADC acquisition.

## Run and interpret

1. Run sequence 3 to initialize the bias loop at the starting voltage and wait 1 s for equilibration. Sequence 2 captures one sinc3 result. Sequences 0 and 1 alternate four-command DAC steps, updating the alternate sequence's SRAM pointer after every write. The two SRAM blocks are refilled from the host on custom interrupt 0. A final stop command ends the scan.
2. Schedule 0, 2, 1, 2 on the LFOSC wake timer. Sequence 2 starts nominally 0.2 ms after the DAC update. It powers the ADC, waits 100 µs, converts, waits for the first filtered result, and powers down. Each DAC half-period is nominally 500 divided by the frequency in milliseconds. Leave room in that interval for settling and acquisition when changing settings. Sleep commands are emitted, but the example leaves sleep-key unlock commented out.
3. Alternate high and low DAC codes and shift the baseline by one increment per pair in the selected sweep direction. Compute the single-direction update count as twice the voltage span divided by the increment, truncated to an integer. For the default bidirectional scan, double that count and subtract two, yielding 318 updates. The implementation halts if the count exceeds 1020.
4. Drain the FIFO at threshold or end-of-sequence. Mask each word to 16 bits, subtract midscale, and convert with the configured 1.820 V reference, PGA gain, and 1.835/1.82 correction. Divide by calibrated RTIA magnitude. The source multiplies the result by 1000 and prints it with an index and no unit. With a reference expressed in volts, that scale gives mA even though the conversion comment labels it µA. The host performs no forward-minus-reverse subtraction.
5. On sequence completion, drain the remaining words and stop the wake timer. The default executes one scan.
