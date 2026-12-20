# Identify power-on, external and software resets

Connect the host SPI, serial console and active-low AFE RESET. Start from a fresh AFE power cycle to observe the power-on flag before applying any additional reset.

1. Wait five seconds, read RSTSTA and report all set reset causes. Bit 0 records power-on, bit 1 external RESET and bit 3 software reset. After a clean power cycle, only bit 0 is expected. The flags are sticky across resets. A write of 0x000F clears the test flags by writing ones.
2. Pulse RESET low using the hardware-reset routine. Read and report RSTSTA again, expecting bit 1, then clear the flags.
3. Issue the software reset through the driver and report RSTSTA, expecting bit 3. Perform the mandatory post-reset initialization and clear the reset flags again.

The demo reads status through the reset stages and deliberately postpones normal AFE initialization until the end. Normal application bring-up requires initialization after any reset before configuring measurement blocks.

[Upstream reset example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_Reset) · [Reset commands and initialization](../parsed-datasheet/docs/bring-up.md)
