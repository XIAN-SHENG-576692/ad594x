# Check SPI register reads and writes

1. Connect the host SPI and active-low RESET and open the serial console. Hardware-reset the AD5940 and run the mandatory initialization. Reset through the pin also recovers configurations where the SPI timing is incompatible with the AFE system clock.
2. Read the 16-bit ADIID register and compare it with 0x4144. Print the returned ID and report pass or failure.
3. Seed the host pseudorandom number generator with 0x1234. Run 10,000 trials. In each trial form a 32-bit pattern from the low 16 bits of two draws, write it to the readable/writable 32-bit CALDATLOCK register, then read it back at the correct SPI width and compare. Report each mismatch and print progress and the last pattern every 1,000 trials.
4. Print completion and idle. The demo uses CALDATLOCK solely for transport readback and leaves it holding the final test pattern. Restore the documented lock value when integrating the test into a calibration flow.

[Upstream SPI example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_SPI) · [SPI framing and widths](../parsed-datasheet/docs/digital.md)
