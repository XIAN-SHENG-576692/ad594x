# Trigger sequences with the wake timer, SPI and GPIO

Hardware-reset and initialize the AFE with 16 MHz internal system and ADC clocks and LFOSC enabled. Wire GP0 to the MCU interrupt input and jumper AFE GP1 to GP2 for the pin-trigger test. GP1 is a general-purpose output and GP2 is the trigger input. GP4 is a sequencer-sync output.

1. Reserve 2 KiB for sequence SRAM and 4 KiB for FIFO. The example resets the FIFO and leaves it enabled on SINC3 with threshold four, though no measurements use it. Enable all sources for polling on interrupt controller 1 and forward end-of-sequence and custom interrupts 0–3 on controller 0. Clear flags and enable the sequencer with counter/CRC reset, competing triggers ignored and write timer zero.
2. Load the four short sequences below. Each writes SWCON and asserts the custom interrupt matching its sequence ID. Sequence 1 then stops the sequencer, which generates end-of-sequence.

| Sequence ID | Start SRAM word | SWCON value | Custom interrupt |
| --- | ---: | --- | ---: |
| 0 | 0 | 0x0000 | 0 |
| 1 | 16 | 0x1111 | 1 |
| 2 | 32 | 0x2222 | 2 |
| 3 | 48 | 0x3333 | 3 |

3. Assign wake timer slots A, B and C to sequences 0, 3 and 1 respectively, and end the slot cycle at C. For each slot use sleep count 10 and wake counts 15,988, 31,988 and 63,988 respectively, corresponding to target intervals of 0.5, 1 and 2 seconds at 32 kHz. Start the timer. In the host MCU interrupt loop, clear asserted custom flags, print their IDs and SWCON, and clear and record end-of-sequence. Once sequence 1 stops execution, disable the wake timer and reenable the sequencer.
4. Trigger sequence 2 by register write. Poll custom interrupt 2 on controller 1, clear it and report SWCON (0x2222). Clear AFE flags before the pin test.
5. After a two-second delay, enable the GP2 falling-edge trigger. Drive the connected GP1 high and then low. Poll for custom interrupt 2 again to confirm that GP2 triggered sequence 2. The source enables both input and output on GP2 in platform setup, and the trigger function and jumper must provide a working input path. The source waits indefinitely for the expected interrupts.

GPIO pins GP0–GP3 map to sequences 0–3 respectively when configured as triggers. GP4–GP7 alias the same four trigger IDs. The actual timer order and pin-triggered sequence above follow the commands in the demo.

[Upstream sequencer example](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_Sequencer) · [Sequencer and GPIO reference](../parsed-datasheet/docs/digital.md)
