# ADC conversion and filtering

These three independent demonstrations start with a hardware reset and the required AFE initialization. Each uses low-power AFE mode and the 250 kHz analog filter setting. Both Keil projects and the ADICUP3029 IAR project select polling. To run either alternative, select its source in place of the polling source because each defines the same application entry point. The FIFO variants require an MCU interrupt input connected to AFE GP0.

## Poll SINC2 for the DAC reference

1. Calibrate 1.5× PGA offset and gain using 16 MHz ADC and system clocks, SINC3 OSR 4, SINC2 OSR 178, 1.11 V and 1.82 V reference values, and a 10 ms timeout. Report calibration errors and continue.
2. Enable the DAC reference and HSDAC to make the 1.82 V DAC reference available. Measure it against VSET1P1 with 1.5× PGA gain. Use an 800 kSPS ADC, SINC3 OSR 4 and SINC2 OSR 1333. Keep SINC3 and the SINC2/notch block enabled and bypass the notch.
3. Enable interrupt sources on AFE interrupt controller 1 for register polling. Power the ADC and start continuous conversions. For each SINC2-ready flag, clear the flag and read the SINC2 result.
4. The filter outputs about 150.04 results/s. Every 150 results, print the last ADC code, its differential voltage using the driver conversion with 1.5× PGA and 1.82 V reference with the driver’s 1.835/1.82 correction factor, and the voltage relative to ground by adding 1.11 V.

## Read block means from FIFO

1. Select AVDD/2 against VSET1P1 at unity gain. Use the 800 kSPS → SINC3 OSR 4 → SINC2 OSR 1333 path with the notch bypassed.
2. Enable statistics for 128 SINC2 results per mean. Set the 4 KiB FIFO to source mean results and interrupt at two words. Enable all sources on interrupt controller 1 and the FIFO threshold on controller 0. Clear the AFE and MCU interrupt flags.
3. Start the ADC and SINC2 block. On an MCU interrupt, clear the MCU flag, confirm FIFO threshold on controller 0, drain the reported FIFO count and clear the threshold flag. The example reports the word count and low 16 bits of the first word. The mean payload is already zero-centered, so interpret it as a signed 16-bit value and scale by VREF/32768 at unity gain. The 256-word host buffer assumes prompt servicing.

## Exercise notch timing across filter settings

1. Run all 72 cases across both ADC rates, SINC3 OSRs 5, 4 and 2, and SINC2 OSRs 22, 44, 89, 178, 267, 533, 640, 667, 800, 889, 1067 and 1333. Reset and initialize before each case. Use 16 MHz system clock in both cases and 16 MHz or 32 MHz ADC clock for 800 kSPS or 1.6 MSPS respectively.
2. Measure the powered DAC reference against VSET1P1 at 1.5× gain through SINC3 and SINC2 with the notch enabled. Report each supported 50/60 Hz notch delay length and its rounded frequency, derived by dividing the SINC2 output rate by that delay length.
3. Allocate 4 KiB of SRAM to the FIFO and 2 KiB to sequence commands. Enable SINC2/notch FIFO data with a one-word threshold on controller 0. Route its interrupt through GP0 and use GP1 as a timing marker.
4. Generate sequence 0 at SRAM word 0. Raise GP1, power the ADC, wait 250 µs, start conversions and enable the SINC2/notch block. Wait the calculated first-notch-result latency for the chosen settings, using system/ADC clock ratio 1 or 0.5. The wait includes SINC3 and SINC2 startup, plus one extra SINC2 sample interval per notch delay stage beyond the first. Turn off conversions, ADC power and the SINC2/notch block, then lower GP1.
5. Clear interrupt flags, enable the sequencer and trigger sequence 0 from the host. Expect exactly one FIFO word on the MCU interrupt. Extract its low 16 bits, convert with 1.5× gain and 1.82 V reference, add 1.11 V and compare with 1.82 V. Pass when the absolute error is at most 0.5 mV. Report each case and the aggregate status. The source waits indefinitely for the IRQ in each case.

[Upstream ADC examples](https://github.com/analogdevicesinc/ad5940-examples/tree/ae917b69b4f71214c7f19ae3eef563b9c547d48f/examples/AD5940_ADC) · [ADC and digital filtering reference](../parsed-datasheet/docs/analog.md)
