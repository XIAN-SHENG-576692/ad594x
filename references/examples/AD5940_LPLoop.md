# Set low-power DAC pin voltages with the potentiostat enabled

1. Hardware-reset and initialize the AD5940. Enable the low-power bandgap and 2.5 V reference buffer.
2. Power LPDAC0, release its data reset and select register-fed values. Assign 12-bit VBIAS code 0x800 and 6-bit VZERO code 0. Enable only the direct DAC-to-pin switches for VBIAS and VZERO.
3. Select normal power for LPAMP0, enable the potentiostat and leave the LPTIA off. Set LPTIASW0 bits 4, 12 and 15. The register names bit 15 RECAL. The LPDAC-to-potentiostat switch is open in the programmed route.
4. Update the DAC pair to VBIAS code 0x800 and VZERO code 31. Leave both pin voltages active. The nominal VBIAS is 1.3 V and VZERO is about 1.27 V. The demo has no ADC acquisition or serial result.

[Upstream low-power loop example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_LPLoop) · [LPDAC and switch routing](../parsed-datasheet/docs/analog.md)
