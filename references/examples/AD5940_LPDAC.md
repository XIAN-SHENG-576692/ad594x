# Drive static LPDAC outputs and enable the low-power loop

1. Hardware-reset and initialize the AD5940. Enable the low-power bandgap and reference buffer for the internal 2.5 V DAC reference.
2. Power LPDAC0, release its data reset and select register-fed DAC codes. Assign the 12-bit DAC to VBIAS at code 0x800 (nominal 1.3 V) and the 6-bit DAC to VZERO at code 0 (nominal 0.2 V). Route VBIAS both to its pin and to the low-power potentiostat. Route VZERO both to its pin and to the low-power TIA.
3. Select normal power for LPAMP0 and enable both the potentiostat and LPTIA. The actual TIA enable is true despite a contradictory inline comment. Close LPTIA switches 2, 5, 9, 10, 12 and 13. Short the feedback filter resistor and set RTIA to 200 Ω and RLOAD to 100 Ω.
4. Leave the outputs running. Observe the two DC levels on the VBIAS and VZERO pins. The demo has no ADC acquisition or serial result.

[Upstream LPDAC example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_LPDAC) · [LPDAC and switch routing](../parsed-datasheet/docs/analog.md)
