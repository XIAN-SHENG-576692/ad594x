"""Numeric operations from the parsed digital and bring-up guides."""

from registers import rows


def function(name, returns, args, doc, body, *, headers=()):
    return dict(name=name, returns=returns, args=args, doc=doc,
                body=body.strip("\n"), headers=headers)


def digital_functions(reference):
    constants = {
        "spi": {
            "SPI_SET_ADDRESS": 0x20,
            "SPI_WRITE_REGISTER": 0x2D,
            "SPI_READ_REGISTER": 0x6D,
            "SPI_READ_FIFO": 0x5F,
            "SPI_FIFO_DRAIN_BYTE": 0x44,
            "SPI_32_BIT_ADDR_FIRST": 0x1000,
            "SPI_32_BIT_ADDR_LAST": 0x3014,
        },
        "sequencer": {
            "SEQUENCER_WRITE_OPCODE": 0x80000000,
            "SEQUENCER_TIMEOUT_OPCODE": 0x40000000,
            "SEQUENCER_TICKS_MASK": 0x3FFFFFFF,
            "SEQUENCER_WRITE_ADDRESS_MASK": 0x7F,
            "SEQUENCER_WRITE_VALUE_MASK": 0xFFFFFF,
            "SEQUENCER_WRITE_ADDR_FIRST": 0x2000,
            "SEQUENCER_WRITE_ADDR_LAST": 0x21FC,
        },
        "fifo": {
            "FIFO_ECC_MASK": 0xFE000000,
            "FIFO_SEQUENCE_ID_MASK": 0x01800000,
            "FIFO_ADC_TAG_MASK": 0x007F0000,
            "FIFO_ADC_PAYLOAD_MASK": 0xFFFF,
            "FIFO_DFT_TAG_MASK": 0x007C0000,
            "FIFO_DFT_PAYLOAD_MASK": 0x3FFFF,
        },
        "waveform": {
            "WAVEFORM_LEGACY_CHIP_ID": 0x5500,
            "WAVEFORM_LEGACY_FCW_MAX": 0xFFFFF,
            "WAVEFORM_LEGACY_FCW_SCALE": 1 << 26,
            "WAVEFORM_FCW_SCALE": 1 << 30,
        },
        "wake_timer": {"WAKE_TIMER_COUNT_MAX": 0xFFFFF},
    }
    ecc_masks = (0x14840FF, 0x124FF90, 0x0FF0808, 0x101A444, 0x0F092A6, 0x01F7161, 0x0820F1B)
    constants["fifo"].update({f"FIFO_ECC_BIT_{i}_MASK": mask for i, mask in enumerate(ecc_masks)})
    functions = {
        "register": [
            function("field_extract_u32", "uint32_t", "uint32_t word, uint32_t mask, unsigned int position",
                     "Extract an unshifted field. Positions outside a 32-bit word return zero.", """
    return position < 32U ? (word & mask) >> position : 0U;
"""),
            function("field_encode_u32", "uint32_t", "uint32_t value, uint32_t mask, unsigned int position",
                     "Shift an unshifted field into place and discard bits outside the mask.", """
    return position < 32U ? (value << position) & mask : 0U;
"""),
            function("field_replace_u32", "uint32_t",
                     "uint32_t word, uint32_t value, uint32_t mask, unsigned int position",
                     "Replace a masked field. An invalid position returns the original word.", """
    return position < 32U ? (word & ~mask) | @p@field_encode_u32(value, mask, position) : word;
"""),
            function("register_update_u32", "uint32_t",
                     "uint32_t word, uint32_t value, uint32_t update_mask, uint32_t writable_mask, uint32_t w1c_mask",
                     "Merge selected writable bits and force all W1C bits low. Supply a full-register value when required.", """
    const uint32_t update = update_mask & writable_mask;
    return ((word & ~update) | (value & update)) & ~w1c_mask;
"""),
        ],
        "spi": [
            function("spi_value_width_u8", "uint8_t", "uint16_t address",
                     "Return the SPI register data width in bits for an address.", """
    return address >= @P@SPI_32_BIT_ADDR_FIRST && address <= @P@SPI_32_BIT_ADDR_LAST ? 32U : 16U;
"""),
            function("spi_address_byte_u8", "uint8_t", "uint16_t address, unsigned int index",
                     "Return byte 0 through 2 of the set-address frame, or zero outside it.", """
    switch (index) {
    case 0U: return @P@SPI_SET_ADDRESS;
    case 1U: return (uint8_t)(address >> 8U);
    case 2U: return (uint8_t)address;
    default: return 0U;
    }
"""),
            function("spi_write_byte_u8", "uint8_t", "uint16_t address, uint32_t value, unsigned int index",
                     "Return opcode then big-endian data bytes of the register write frame. Other indices return zero.", """
    const unsigned int value_bytes = @p@spi_value_width_u8(address) / 8U;
    if (index == 0U) {
        return @P@SPI_WRITE_REGISTER;
    }
    return index <= value_bytes ? (uint8_t)(value >> (8U * (value_bytes - index))) : 0U;
"""),
            function("spi_read_byte_u8", "uint8_t", "unsigned int index",
                     "Return the MOSI byte for the register read frame. Clock one dummy byte before the big-endian data.", """
    return index == 0U ? @P@SPI_READ_REGISTER : 0U;
"""),
            function("spi_fifo_burst_size_u64", "uint64_t", "uint32_t words",
                     "Return the FIFO burst length in bytes, or zero for fewer than three words.", """
    const uint64_t preamble_bytes = 7U;
    const uint64_t word_bytes = 4U;
    return words >= 3U ? preamble_bytes + word_bytes * words : 0U;
"""),
            function("spi_fifo_burst_byte_u8", "uint8_t", "uint32_t words, uint64_t index",
                     "Return an indexed MOSI byte for a FIFO burst, or zero for an invalid word count or index.", """
    const uint64_t length = @p@spi_fifo_burst_size_u64(words);
    const uint64_t drain_bytes = 8U;
    if (index >= length) {
        return 0U;
    }
    if (index == 0U) {
        return @P@SPI_READ_FIFO;
    }
    return index >= length - drain_bytes ? @P@SPI_FIFO_DRAIN_BYTE : 0U;
"""),
            function("spi_decode_be_u16", "uint16_t", "uint8_t high, uint8_t low",
                     "Decode two big-endian payload bytes.", """
    return (uint16_t)(((uint32_t)high << 8U) | low);
"""),
            function("spi_decode_be_u32", "uint32_t", "uint8_t b0, uint8_t b1, uint8_t b2, uint8_t b3",
                     "Decode four big-endian payload bytes with the most significant byte first.", """
    return ((uint32_t)b0 << 24U) | ((uint32_t)b1 << 16U) | ((uint32_t)b2 << 8U) | b3;
"""),
        ],
        "system": [
            function("system_clock_divisor_u8", "uint8_t", "uint8_t code",
                     "Decode the system clock divisor from an unshifted SYSCLKDIV code.", """
    if (code <= 1U) {
        return 1U;
    }
    return code >= 32U ? 32U : code;
"""),
            function("system_clock_hz_u32", "uint32_t", "uint32_t source_hz, uint8_t sysclkdiv",
                     "Return the divided system clock in whole hertz, rounded down.", """
    return source_hz / @p@system_clock_divisor_u8(sysclkdiv);
"""),
        ],
        "sequencer": [
            function("sequencer_write_address_valid_bool", "bool", "uint16_t address",
                     "Check whether an address is an aligned sequencer WRITE destination.", """
    return address >= @P@SEQUENCER_WRITE_ADDR_FIRST && address <= @P@SEQUENCER_WRITE_ADDR_LAST
           && (address & 3U) == 0U;
"""),
            function("sequencer_write_u32", "uint32_t", "uint16_t address, uint32_t value",
                     "Encode WRITE using the low seven word-address bits and low 24 payload bits.", """
    const unsigned int word_address_position = 24U;
    const uint32_t word_address = (address >> 2U) & @P@SEQUENCER_WRITE_ADDRESS_MASK;
    return @P@SEQUENCER_WRITE_OPCODE | (word_address << word_address_position)
           | (value & @P@SEQUENCER_WRITE_VALUE_MASK);
"""),
            function("sequencer_wait_u32", "uint32_t", "uint32_t ticks",
                     "Encode WAIT with a 30-bit ACLK count.", """
    return ticks & @P@SEQUENCER_TICKS_MASK;
"""),
            function("sequencer_timeout_u32", "uint32_t", "uint32_t ticks",
                     "Encode TIMEOUT with a 30-bit ACLK count.", """
    return @P@SEQUENCER_TIMEOUT_OPCODE | (ticks & @P@SEQUENCER_TICKS_MASK);
"""),
            function("sequencer_wait_seconds_f64", "double", "uint32_t ticks, double aclk_hz",
                     "Convert a WAIT count to seconds. WAIT(0) occupies one clock. Invalid input returns -1.", """
    if (ticks > @P@SEQUENCER_TICKS_MASK || !(aclk_hz > 0.0)) {
        return -1.0;
    }
    return (ticks == 0U ? 1U : ticks) / aclk_hz;
"""),
            function("sequencer_info_u32", "uint32_t", "uint16_t length, uint16_t start_word",
                     "Pack an 11-bit instruction count and 11-bit start word into a descriptor.", """
    return (((uint32_t)length << @P@SEQ0INFO_SEQ0INSTNUM_POSITION) & @P@SEQ0INFO_SEQ0INSTNUM_MASK)
           | (start_word & @P@SEQ0INFO_SEQ0STARTADDR_MASK);
"""),
            function("sequencer_trigger_u16", "uint16_t", "uint8_t sequence",
                     "Return the trigger bit for sequence 0 through 3, or zero for an invalid ID.", """
    return sequence < 4U ? (uint16_t)(UINT32_C(1) << sequence) : 0U;
"""),
        ],
        "fifo": [
            function("fifo_memory_words_u16", "uint16_t", "uint8_t size_code",
                     "Return the number of SRAM words represented by a partition size code, or zero.", """
    const uint16_t words_per_partition_unit = 512U;
    return size_code >= 1U && size_code <= 3U ? (uint16_t)(size_code * words_per_partition_unit) : 0U;
"""),
            function("fifo_sequence_id_u8", "uint8_t", "uint32_t word",
                     "Extract the sequence ID from an ADC or DFT FIFO word.", """
    return (uint8_t)((word & @P@FIFO_SEQUENCE_ID_MASK) >> 23U);
"""),
            function("fifo_adc_tag_u8", "uint8_t", "uint32_t word",
                     "Extract the seven-bit channel tag from a non-DFT FIFO word.", """
    return (uint8_t)((word & @P@FIFO_ADC_TAG_MASK) >> 16U);
"""),
            function("fifo_dft_tag_u8", "uint8_t", "uint32_t word",
                     "Extract the five-bit tag from a DFT FIFO word.", """
    return (uint8_t)((word & @P@FIFO_DFT_TAG_MASK) >> 18U);
"""),
            function("fifo_adc_payload_u16", "uint16_t", "uint32_t word",
                     "Extract the unsigned payload from a non-DFT FIFO word.", """
    return (uint16_t)(word & @P@FIFO_ADC_PAYLOAD_MASK);
"""),
            function("fifo_ecc_parity_u8", "uint8_t", "uint32_t bits",
                     "Return the XOR parity of a 32-bit word.", """
    bits ^= bits >> 16U;
    bits ^= bits >> 8U;
    bits ^= bits >> 4U;
    bits ^= bits >> 2U;
    bits ^= bits >> 1U;
    return (uint8_t)(bits & 1U);
"""),
            function("fifo_ecc_u8", "uint8_t", "uint32_t word",
                     "Compute the seven ECC bits over the low 25 bits of a FIFO word.",
                     "\n".join(
                         ["    return (uint8_t)("]
                         + [f"        ((uint32_t)@p@fifo_ecc_parity_u8(word & @P@FIFO_ECC_BIT_{i}_MASK) << {i}U)"
                            + (" |" if i < len(ecc_masks) - 1 else ");") for i in range(len(ecc_masks))]
                     )),
            function("fifo_ecc_valid_bool", "bool", "uint32_t word",
                     "Compare computed and stored ECC bits.", """
    return @p@fifo_ecc_u8(word) == (word & @P@FIFO_ECC_MASK) >> 25U;
"""),
            function("fifo_dft_payload_i32", "int32_t", "uint32_t word",
                     "Extract the signed 18-bit DFT payload in quarter-unit counts.", """
    return @p@dft_signed_i32(word);
""", headers=("adc",)),
        ],
        "adc": [
            function("dft_signed_i32", "int32_t", "uint32_t word",
                     "Sign-extend an 18-bit DFT result, ignoring upper bits.", """
    const uint32_t sign_bit = UINT32_C(1) << (@P@DFTREAL_DATA_WIDTH - 1U);
    const uint32_t data = word & @P@DFTREAL_DATA_MASK;
    return (int32_t)(data ^ sign_bit) - (int32_t)sign_bit;
"""),
            function("dft_value_f64", "double", "uint32_t word",
                     "Decode DFTREAL, DFTIMAG or a FIFO DFT payload with two fractional bits.", """
    const double fractional_scale = 4.0;
    return @p@dft_signed_i32(word) / fractional_scale;
"""),
        ],
        "waveform": [
            function("waveform_fcw_u32", "uint32_t", "double frequency_hz, double aclk_hz, uint16_t chip_id",
                     "Return the nearest frequency code. UINT32_MAX signals an invalid or out-of-range input.", """
    const bool legacy = chip_id == @P@WAVEFORM_LEGACY_CHIP_ID;
    const uint32_t scale = legacy ? @P@WAVEFORM_LEGACY_FCW_SCALE : @P@WAVEFORM_FCW_SCALE;
    const uint32_t max_code = legacy ? @P@WAVEFORM_LEGACY_FCW_MAX : @P@WGFCW_SINEFCW_MASK;
    if (!(aclk_hz > 0.0) || aclk_hz > (double)UINT32_MAX) {
        return UINT32_MAX;
    }
    const double code = frequency_hz / aclk_hz * scale;
    if (!(code >= 0.0 && code < (double)max_code + 0.5)) {
        return UINT32_MAX;
    }
    return (uint32_t)(code + 0.5);
"""),
            function("waveform_frequency_f64", "double", "uint32_t code, double aclk_hz, uint16_t chip_id",
                     "Decode a waveform frequency code in hertz. Invalid input returns -1.", """
    const bool legacy = chip_id == @P@WAVEFORM_LEGACY_CHIP_ID;
    const uint32_t scale = legacy ? @P@WAVEFORM_LEGACY_FCW_SCALE : @P@WAVEFORM_FCW_SCALE;
    const uint32_t max_code = legacy ? @P@WAVEFORM_LEGACY_FCW_MAX : @P@WGFCW_SINEFCW_MASK;
    if (code > max_code || !(aclk_hz > 0.0) || aclk_hz > (double)UINT32_MAX) {
        return -1.0;
    }
    return (double)code / scale * aclk_hz;
"""),
            function("waveform_phase_u32", "uint32_t", "double degrees",
                     "Return the nearest 20-bit phase code modulo one turn. UINT32_MAX signals nonfinite input.", """
    extern double fmod(double, double);
    const double turn_degrees = 360.0;
    const uint32_t scale = UINT32_C(1) << @P@WGPHASE_SINEOFFSET_WIDTH;
    if (degrees != 0.0 && !(degrees / 2.0 < degrees || degrees / 2.0 > degrees)) {
        return UINT32_MAX;
    }
    double phase = fmod(degrees, turn_degrees);
    if (phase < 0.0) {
        phase += turn_degrees;
    }
    return (uint32_t)(phase / turn_degrees * scale + 0.5) & @P@WGPHASE_SINEOFFSET_MASK;
"""),
            function("waveform_phase_f64", "double", "uint32_t code",
                     "Decode the low 20 phase bits in degrees.", """
    const double turn_degrees = 360.0;
    const uint32_t scale = UINT32_C(1) << @P@WGPHASE_SINEOFFSET_WIDTH;
    return (code & @P@WGPHASE_SINEOFFSET_MASK) * turn_degrees / scale;
"""),
            function("waveform_trapezoid_period_f64", "double",
                     "uint16_t delay1, uint16_t slope1, uint16_t delay2, uint16_t slope2, double update_hz",
                     "Return the period in seconds from four durations in DAC update periods, or -1 for an invalid rate.", """
    if (!(update_hz > 0.0) || update_hz > (double)UINT32_MAX) {
        return -1.0;
    }
    return ((uint32_t)delay1 + slope1 + delay2 + slope2) / update_hz;
"""),
        ],
        "wake_timer": [
            function("wake_timer_count_u32", "uint32_t", "double seconds, double lfosc_hz",
                     "Return the nearest 20-bit interval count. UINT32_MAX signals an invalid or out-of-range input.", """
    if (!(lfosc_hz > 0.0) || lfosc_hz > (double)UINT32_MAX) {
        return UINT32_MAX;
    }
    const double count = seconds * lfosc_hz;
    if (!(count >= 0.0 && count < (double)@P@WAKE_TIMER_COUNT_MAX + 0.5)) {
        return UINT32_MAX;
    }
    return (uint32_t)(count + 0.5);
"""),
            function("wake_timer_seconds_f64", "double", "uint32_t count, double lfosc_hz",
                     "Return the interval represented by a count in seconds. Invalid input returns -1.", """
    if (count > @P@WAKE_TIMER_COUNT_MAX || !(lfosc_hz > 0.0) || lfosc_hz > (double)UINT32_MAX) {
        return -1.0;
    }
    return count / lfosc_hz;
"""),
            function("wake_timer_split_low_u16", "uint16_t", "uint32_t count",
                     "Extract the low sixteen bits of a wake or sleep count.", """
    return (uint16_t)count;
"""),
            function("wake_timer_split_high_u8", "uint8_t", "uint32_t count",
                     "Extract the high four bits of a wake or sleep count.", """
    return (uint8_t)((count & @P@WAKE_TIMER_COUNT_MAX) >> 16U);
"""),
            function("wake_timer_join_u32", "uint32_t", "uint16_t low, uint8_t high",
                     "Join the low sixteen and high four bits of a wake or sleep count.", """
    return (((uint32_t)high << 16U) | low) & @P@WAKE_TIMER_COUNT_MAX;
"""),
            function("wake_timer_order_slot_u16", "uint16_t", "uint16_t order, uint8_t slot, uint8_t sequence",
                     "Replace one SEQORDER slot. Invalid slot or sequence leaves the order unchanged.", """
    const unsigned int slot_width = 2U;
    const uint32_t sequence_mask = UINT32_C(3);
    if (slot >= 8U || sequence > sequence_mask) {
        return order;
    }
    const unsigned int shift = slot_width * slot;
    return (uint16_t)((order & ~(sequence_mask << shift)) | ((uint32_t)sequence << shift));
"""),
        ],
    }
    initialization = rows(reference, "reset-init.tsv")
    constants["system"] = {"RESET_INIT_COUNT": len(initialization), "SWRSTCON_COMMAND_VALUE": 0xA158}
    for member, ctype, suffix, digits, base in (
        ("address", "uint16_t", "u16", 4, 16),
        ("write_bits", "uint8_t", "u8", 0, 10),
        ("value", "uint32_t", "u32", 8, 16),
    ):
        cases = []
        for row in initialization:
            value = int(row[member], base)
            literal = f"UINT32_C(0x{value:0{digits}X})" if digits else f"{value}U"
            cases.append(f"    case {row['order']}U: return {literal};")
        functions["system"].append(function(
            f"reset_init_{member}_{suffix}",
            ctype, "unsigned int step",
            f"Return reset initialization {member.replace('_', ' ')} for a one-based step, or zero.",
            "\n".join(["    switch (step) {", *cases, "    default: return 0U;", "    }"]),
        ))
    return constants, functions
