# AD5940_Impedance_Adjustable_with_frequency

Sweep a two- or four-terminal impedance while adjusting excitation gain, RTIA, ADC rate and DFT timing by frequency. Use the EVAL-AD5940ELCZ dummy-sensor routing with CE0 on D, RE0 on P, SE0 on N and SE0LOAD plus internal RTIA on T. Set RCAL to the physical reference value, 10 kΩ by default.

1. Hardware-reset and initialize the AFE. Start with 16 MHz HFOSC for the system and ADC clocks and enable LFOSC. Set a 4 KiB DFT FIFO with a four-word threshold, 2 KiB sequencer SRAM, INTC1 flags for polling and INTC0 threshold output on GP0. GP1 indicates sleep and GP2 marks acquisition.
2. Load initialization and measurement sequences at SRAM word 0 using a 512-word host buffer. Use ADC PGA ×4, zero DC bias and Hann windowing. Set the waveform amplitude scale to 800 mVpp before the path gains. The active sweep has 101 logarithmic points from 1 Hz to 200 kHz. Disabling it selects 60 kHz.
3. Apply frequency settings before the first measurement and after each FIFO event. Bypass the notch. Calculate the corresponding DFT wait from the system/ADC clock ratio, then replace each of the two acquisition waits in SRAM with two half-length waits.

   | Excitation frequency | Excitation buffer / HSDAC gains | RTIA | ADC clock / raw sample rate | HSDAC update code |
   | --- | --- | --- | --- | --- |
   | Below 5 Hz | ×2 / ×1 | 40 kΩ | 16 MHz / 800 kSPS | 0x1B |
   | 5 Hz to below 80 kHz | ×0.25 / ×0.2 | 5 kΩ | 16 MHz / 800 kSPS | 0x1B |
   | 80 kHz and above | ×0.25 / ×0.2 | 5 kΩ | 32 MHz / 1.6 MSPS | 0x07 |

   At 20 kHz and above, use SINC3 OSR 2 and an 8192-point DFT on SINC3. Below 0.51 Hz the helper selects SINC3 OSR 4, SINC2 OSR 640, and an 8192-point DFT on the SINC2/notch path.

   From 0.51 Hz to below 20 kHz, fix SINC3 OSR at 4. Try SINC2 bypass, then OSRs 22, 44, 89, 178, 267, 533, 640, 667, 800, 889, 1067, and 1333 in that order. The effective rate is 800,000 divided by the product of OSRs, treating bypass as 1. Skip any rate below ten times the excitation frequency. For each remaining rate, try DFT lengths 1024, 2048, 4096, 8192, and 16,384 in order. Use the first combination whose window spans at least eight excitation cycles. When bypass is selected, take the DFT input from SINC3. Otherwise use the SINC2/notch path.

4. Trigger sequence 0 with the wake-up timer. The source requests 0.0001 trigger/s, which at the configured 32 kHz requires approximately 320 million wake ticks. The 20-bit wake field tops out at 1,048,575 ticks. Choose a representable interval that leaves time for two captures and FIFO service, or schedule triggers on the host when the interval exceeds the timer range.
5. At each point, acquire an HSTIA DFT through RCAL, then through the unknown, and enter hibernate. Drain complete four-word records after GP0 asserts. Sign-extend the 18-bit DFT values and negate the stored imaginary components. Multiply the complex RCAL-to-unknown DFT ratio by RCAL. Report the completed frequency in Hz, magnitude in Ω and phase in degrees. The FIFO service updates the waveform and timing for the next point.

- [Upstream example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_Impedance_Adjustable_with_frequency)
- [Sleep and wake scheduling](../parsed-datasheet/docs/digital.md#sleep-and-wake-scheduling)
