# AD5940_Amperometric

Measure low-power potentiostat current at a fixed sensor bias, waking the ADC for one reading per second while keeping the bias loop powered.

[Upstream source](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_Amperometric)

## Setup

- Connect the electrochemical test cell to CE0 (counter), RE0 (reference), and SE0 (sense). Fit 10 kΩ between RCAL0 and RCAL1. The ADC reads the filtered TIA output at AIN4/LPF0 against VZERO0. Use the board's LPTIA filter network. [Analog paths](../parsed-datasheet/docs/analog.md)
- Hardware-reset and initialize the AFE. Run system and ADC clocks from the 16 MHz internal oscillator. Measure LFOSC over 1 s against the system clock, then use the measured frequency for wake scheduling. Use low-power mode with 250 kHz analog bandwidth.
- Set VZERO to 1100 mV and sensor bias to 0 mV. Drive the potentiostat from the 12-bit VBIAS output and the TIA common mode from the 6-bit VZERO output. Use the 2.5 V LPDAC reference, normal-power LPAMP0, 1 kΩ internal RTIA, 10 Ω load, and 1 MΩ LPF resistance. Close LPTIA switches 2, 4, 5, 12, and 13. The external RTIA option opens the internal RTIA, adds switch 9, and uses the configured external resistance.
- Set PGA to 1.5, raw ADC rate to 800 kSPS, sinc3 OSR to 4, and sinc2 OSR to 22. Enable the sinc2/notch path and select it as the FIFO source. Allocate 2 KiB to sequence commands and 4 KiB to FIFO. Route the four-word FIFO threshold through INTC0 and GP0. GP1 exposes sleep state and GP2 marks acquisition.

## Run and interpret

1. Calibrate internal RTIA against RCAL on the first run or when recalibration is requested. Use a 2048-point Hann-windowed DFT from sinc2/notch with OSRs 4 and 22. The frequency expression uses the 16 MHz ADC clock and evaluates to about 266 Hz. The source comment quotes 13.3 Hz, which corresponds to three cycles at the decimated sample rate.
2. Run sequence 1 once to configure references, the bias loop, and the ADC. Enable the sequencer again after that sequence stops. Start LFOSC wake scheduling for sequence 0 with a one-second interval.
3. Each wake raises GP2, powers the ADC and filter, waits 250 µs, begins conversion, and waits for the calculated first sinc2 result plus 15 additional system clocks. Turn off conversion and the acquisition path, lower GP2, and hibernate.
4. At the FIFO interrupt, wake by SPI, lock sleep, read the pending words and clear the threshold, then unlock sleep. Take the low 16 bits of each word. Subtract 32768 and scale by measured ADC reference (1.82 V in the example), divided by 32768 and the PGA gain, then multiply by 1.835/1.82. Divide the resulting voltage by calibrated RTIA magnitude and multiply by −10⁶ to report µA. UART prints an index starting at zero within each batch.
5. The default runs indefinitely. Synchronized stop takes effect while servicing a FIFO batch. Immediate stop disables the wake timer twice to account for a sleep race. Shutdown also powers down the bias loop and references. The optional finite count increments by FIFO words divided by four, so it counts groups rather than individual ADC samples. On reinitialization with recalibration disabled, the source overwrites the saved RTIA magnitude with the external resistance field even when internal RTIA is selected.
