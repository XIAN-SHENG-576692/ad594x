# AD5940_Ramp

Run a repeating triangular electrochemical bias scan and read one current sample per step. The defaults sweep VBIAS − VZERO from −1 V toward +1 V and back in 800 steps over 24 s. VZERO stays at 1.3 V.

[Upstream source](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_Ramp)

## Setup

- Connect CE0, RE0, and SE0 to the counter, reference, and sense electrodes. Fit 10 kΩ RCAL. Reset and initialize the AFE. Run system and ADC clocks at 16 MHz and measure LFOSC against the system clock over 1 s. Leave the first 16 command words for that measurement. Use 4 KiB command SRAM, 2 KiB FIFO, and a sinc3 FIFO threshold of 480 words.
- Enable INTC0 for FIFO threshold, custom interrupt 0, and sequence completion on GP0. Use GP1 to observe sleep, GP2 to observe ADC power and conversion, and INTC1 to poll initialization completion.
- Use 2.5 V as the LPDAC reference. Route the 12-bit VBIAS output to the low-power potentiostat and the 6-bit VZERO output to the LPTIA. Set LPAMP0 to boost level 3 with 4 kΩ internal RTIA, 20 kΩ filter resistor, shorted load, and switches 2, 4, and 5. The external RTIA option opens internal RTIA, closes switch 9, and takes the configured resistor value and zero phase.
- Use differential LPTIA0 P/N, PGA gain 1.5, 800 kSPS raw ADC, and sinc3 OSR 2. Set low-power mode with 250 kHz analog bandwidth. Calibrate internal RTIA against RCAL with a Hann-windowed 2048-point DFT on sinc2/notch, OSRs 4 and 22, and a programmed tone of about 266 Hz.

## Run and interpret

1. Put one-shot initialization in sequence 3 at word 16 and ADC control in sequence 2 immediately after it. Divide remaining command SRAM between two DAC blocks. Each four-command DAC step writes the packed VZERO/VBIAS code, waits 10 clocks, points the alternate DAC sequence to the next command, and normally hibernates. At a block boundary issue custom interrupt 0 so the host can refill the block just consumed. Append a sequencer stop after the last update.
2. Start the calibrated wake timer in the repeating order 0, 2, 1, 2. Run each ADC sequence 7 ms after a DAC update and schedule the next DAC update to give a nominal 30 ms per step. The ADC sequence powers up, waits 250 µs, captures one sinc3 result, powers down, and hibernates.
3. Generate about 5 mV per step with fractional DAC-code accumulation and reverse direction halfway. The first update advances one increment from the configured start. Convert VZERO to a coarse code using a 200 mV offset and a step of 64 × 2.2 V/4095. Form the fine code by adding the bias offset in units of 2.2 V/4095 to 64 times the coarse code, then apply the one-code correction below the coarse crossover. With distinct VZERO endpoints, the triangular scan uses the peak VZERO from the first to the third quarter. The optional single-direction mode uses the entire step count in one direction and switches VZERO halfway.
4. Service custom interrupt 0 before FIFO work. On threshold and sequence completion, drain the pending data. Keep each word's low 16 bits. Convert the centered ADC code using a reference of 1820 mV, PGA gain, and the library scale correction 1.835/1.82. Negate the voltage in mV, divide by RTIA magnitude, and multiply by 1000 to yield µA. UART prints a continuous index and current with three decimal places.
5. At sequence completion, stop the wake timer, rebuild initial DAC blocks, wait 2 s, re-enable the sequencer, and start again. Service refill interrupts within the available block time. The FIFO read path assumes the destination can hold all pending words.
