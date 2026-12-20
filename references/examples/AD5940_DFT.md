# Poll the on-chip DFT

1. Hardware-reset and initialize the AD5940. Select low-power AFE mode and 250 kHz analog bandwidth. Select CE0 versus VSET1P1 at unity PGA gain.
2. Configure 800 kSPS ADC data with SINC3 OSR 4. Enable the SINC2/notch block with SINC2 OSR 1333 and notch bypass, then select SINC3 as the DFT input. Process 16,384 SINC3 samples per result, with the Hann window disabled by the zero-initialized configuration.
3. Set the on-chip waveform generator to sinusoid mode at 1 kHz using a 16 MHz system clock. The frequency argument is 1 kHz even though its source comment says 10 kHz. This example configures the waveform generator as the DFT frequency reference. Supply the signal at CE0 relative to VSET1P1, since the demo omits configuration of the excitation path.
4. Enable all sources on interrupt controller 1 for polling. Power the ADC, enable the filter block and waveform generator, then enable DFT and start conversions.
5. Poll DFT-ready, clear it, and read DFTREAL and DFTIMAG. Sign-extend each 18-bit two's-complement result from bit 17. Report both raw components and the square root of the sum of their squares. At the nominal 200 kSPS SINC3 rate this 1 kHz tone does not land on an integer DFT bin. Choose a coherent test frequency if comparing absolute magnitudes.

[Upstream DFT example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_DFT) · [DFT reference](../parsed-datasheet/docs/analog.md)
