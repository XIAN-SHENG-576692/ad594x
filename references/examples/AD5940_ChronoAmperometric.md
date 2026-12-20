# AD5940_ChronoAmperometric

Apply a single bias step to an electrochemical cell, capture its current transient, restore the original bias, and continue with periodic amperometry.

[Upstream source](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_ChronoAmperometric)

## Setup

- Connect CE0 to the counter electrode, RE0 to reference, and SE0 to sense. Fit 10 kΩ RCAL between RCAL0 and RCAL1. Reset and initialize the AFE, run the system and ADC at 16 MHz, and measure LFOSC against the system clock over 1 s for the periodic wake timer. Use low-power mode with 250 kHz analog bandwidth. [Analog paths](../parsed-datasheet/docs/analog.md)
- Use LPDAC0 with 2.5 V reference, 12-bit VBIAS to the potentiostat, 6-bit VZERO to the LPTIA and VZERO pin, and baseline bias of 0 mV at VZERO = 1100 mV. Set normal-power LPAMP0, 1 kΩ internal RTIA, shorted load, 1 MΩ LPF resistor, and switches 2, 4, 5, and 13. The optional external RTIA branch opens the internal resistor and adds switch 9. The source skips internal calibration on that branch and leaves the conversion magnitude unset unless supplied separately.
- Feed LPTIA0 P/N into the ADC with 1.5× PGA, 800 kSPS raw rate, sinc3 OSR 4, sinc2 OSR 44, and notch bypass. Use 2 KiB of command SRAM and 4 KiB of sinc2/notch FIFO. Route FIFO threshold and end-of-sequence through INTC0 to GP0. GP1 marks acquisition. GP2 is set up as a trigger input, while the demo triggers the pulse through SPI.
- Calibrate internal RTIA against RCAL before acquisition with sinc3/sinc2 OSRs 4/22 and a 2048-point Hann-windowed DFT. The code programs roughly 266 Hz from the 16 MHz ADC clock expression. Use the magnitude for current conversion.

## Run and interpret

1. Install initialization sequence 1, periodic sequence 0, and transient sequence 2 consecutively in SRAM from address 0. Trigger initialization once and wait for its completion, then re-enable the sequencer.
2. Stop wake scheduling, reset the FIFO with a 1000-word threshold, and trigger sequence 2 by register write. Power the ADC, wait 250 µs, start converting, and then raise VBIAS by 500 mV. This order captures the beginning of the response. Hold the step for the calculated sinc2 sample window (500 ms target, 2272 samples by integer division at 800 kSPS with OSRs 4 and 44). Stop conversion, restore the baseline DAC code, lower GP1, and stop the sequence.
3. On each FIFO threshold event, drain and convert the data into the next of three 1000-word host buffers. On sequence end, drain the tail, print the captured batches, and restore the normal five-word threshold. The source reads the full pending FIFO count without capping each read to the host buffer size. Keep up with interrupts and size the buffer and batch count for the chosen transient.
4. Start sequence 0 once per second using measured LFOSC. Each wake waits 250 µs after ADC power-up, acquires one sinc2 reading, powers off the ADC, and hibernates. The host prints a new batch at each threshold and keeps measuring until stopped.
5. For either mode, take the low 16 bits of each word, subtract 32768, and scale by 1.82 V × (1.835/1.82) divided by 32768 and PGA gain. Divide the resulting voltage by RTIA magnitude and multiply by −10⁶ for µA. UART numbering restarts for each printed block. The control switch falls through from shutdown to pulse test, so use that branch with care when adapting it.
