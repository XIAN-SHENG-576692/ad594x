"""Numeric functions for the analog signal chains in the parsed Rev. G datasheet."""

import csv
import re
from pathlib import Path


def de0_resistors(reference: Path):
    """Return (code, effective ohms, load ohms, nominal RTIA ohms) for Table 36."""
    analog = (reference / "docs" / "analog.md").read_text(encoding="utf-8")
    table = analog.split("| RLOAD Ω | Nominal ", 1)[1].split("\n\n", 1)[0]
    header, _, *data = table.splitlines()
    nominal = [
        int(re.search(r"\d+", value).group()) * (1000 if "kΩ" in value else 1)
        for value in header.strip().strip("|").split("|")
    ]
    rows = []
    for line in data:
        load, *cells = line.strip().strip("|").split("|")
        for nominal_ohm, cell in zip(nominal, cells, strict=True):
            code, effective = cell.split("/")
            rows.append((int(code, 16), int(effective), int(load), nominal_ohm))
    if len(rows) != 50 or len({row[0] for row in rows}) != 50:
        raise ValueError("Expected 50 distinct DE0 resistor pairings")
    return rows


def add(functions, name, returns, args, doc, body):
    functions.append(dict(name=name, returns=returns, args=args, doc=doc, body=body))


def add_lookup(functions, name, returns, doc, values):
    entries = [
        "        " + ", ".join(f"{v}U" for v in values[i : i + 8]) + ","
        for i in range(0, len(values), 8)
    ]
    body = "\n".join(
        [f"    const {returns} values[] = {{", *entries, "    };",
         f"    return code < {len(values)}U ? values[code] : 0U;"]
    )
    add(functions, name, returns, "uint8_t code", doc, body)


def add_real(functions, precision, name, args, doc, body):
    real_type, suffix, literal = precision
    add(
        functions, name + suffix, real_type, args.replace("REAL", real_type), doc,
        body.replace("REAL", real_type).replace("@lit@", literal),
    )


def low_power_functions(functions, resistors):
    add(functions, "lpdac_pack_u32", "uint32_t", "uint8_t code6, uint16_t code12",
        "Pack the low six and twelve bits into LPDACDAT0.",
        """    const uint32_t code6_mask = UINT32_C(0x3F);
    const uint32_t code12_mask = UINT32_C(0xFFF);
    const unsigned int code6_position = 12U;
    return (((uint32_t)code6 & code6_mask) << code6_position) |
           ((uint32_t)code12 & code12_mask);""")
    add_lookup(functions, "lptia_nominal_ohm_u32", "uint32_t",
               "Nominal TIAGAIN resistance in ohms. Zero denotes an open or unspecified code.",
               resistors["LPTIACON0", "TIAGAIN"])
    add_lookup(functions, "lptia_rload_ohm_u16", "uint16_t",
               "TIARL resistance in ohms. Code zero selects zero ohms. Codes above seven return zero.",
               resistors["LPTIACON0", "TIARL"])
    add_lookup(functions, "lptia_rf_ohm_u32", "uint32_t",
               "TIARF resistance in ohms. Zero denotes open, bypass, or an invalid code.",
               resistors["LPTIACON0", "TIARF"])
    add(functions, "lptia_effective_ohm_u32", "uint32_t",
        "uint8_t rtia_code, uint8_t rload_code",
        "Effective low-power RTIA in ohms. Zero denotes an open path or unsupported pairing.",
        """    const uint32_t nominal = @p@lptia_nominal_ohm_u32(rtia_code);
    const uint16_t load = @p@lptia_rload_ohm_u16(rload_code);
    const uint16_t mid_load = 1600U;
    const uint16_t high_load = 3100U;
    const uint32_t mid_load_min_rtia = 2000U;
    const uint32_t high_load_min_rtia = 4000U;
    const uint32_t lowest_gain_sum = 210U;
    const uint32_t series_ohms = 100U;
    if (nominal == 0U || rload_code > 7U ||
        (load >= mid_load && nominal < mid_load_min_rtia) ||
        (load >= high_load && nominal < high_load_min_rtia)) {
        return 0U;
    }
    return (rtia_code == 1U ? lowest_gain_sum : nominal + series_ohms) - load;""")


def high_speed_functions(functions, resistors, de0_rows):
    add_lookup(functions, "hstia_nominal_ohm_u32", "uint32_t",
               "Main HSTIA RTIACON resistance in ohms. Zero denotes open or invalid.",
               resistors["HSRTIACON", "RTIACON"])
    effective = {code: ohms for code, ohms, _, _ in de0_rows}
    add_lookup(functions, "de0_effective_ohm_u32", "uint32_t",
               "Table 36 effective DE0 RTIA in ohms. Zero denotes no documented effective resistance.",
               [effective.get(i, 0) for i in range(max(effective) + 1)])
    # Table 36 has combination-specific encodings, so use the documented pairs.
    load_values = list(dict.fromkeys(load for _, _, load, _ in de0_rows))
    nominal_values = list(dict.fromkeys(nominal for _, _, _, nominal in de0_rows))
    code_for_pair = {(load, nominal): code for code, _, load, nominal in de0_rows}
    add(functions, "de0_code_i16", "int16_t", "uint8_t load_index, uint8_t rtia_index",
        "Table 36 code by ascending RLOAD index (0, 10, 30, 50, 100 ohms) and ascending nominal RTIA index (50, 100, 200, 1000, 5000, 10000, 20000, 40000, 80000, 160000 ohms). Invalid index returns -1.",
        "\n".join([
            "    const uint8_t codes[5][10] = {",
            *("        { " + ", ".join(f"UINT32_C(0x{code_for_pair[load, nominal]:02X})"
                                         for nominal in nominal_values) + " },"
              for load in load_values),
            "    };",
            "    if (load_index >= 5U || rtia_index >= 10U) {",
            "        return -1;",
            "    }",
            "    return (int16_t)codes[load_index][rtia_index];",
        ]))


def adc_integer_functions(functions):
    add_lookup(functions, "adc_sinc3_osr_u16", "uint16_t",
               "Sinc3 OSR for an unshifted field code. Undefined codes return zero.", [5, 4, 2, 5])
    add_lookup(functions, "adc_sinc2_osr_u16", "uint16_t",
               "Sinc2 OSR for an unshifted field code. Undefined codes return zero.",
               [22, 44, 89, 178, 267, 533, 640, 667, 800, 889, 1067, 1333])
    add_lookup(functions, "adc_average_samples_u8", "uint8_t",
               "Averaging samples for an unshifted field code. Undefined codes return zero.", [2, 4, 8, 16])
    add_lookup(functions, "adc_statistics_samples_u8", "uint8_t",
               "Statistics samples for an unshifted field code. Undefined codes return zero.", [128, 64, 32, 16, 8])
    add_lookup(functions, "adc_mux_settling_us_u8", "uint8_t",
               "Analog settling in microseconds after a mux change for an explicit SYSBW code. Automatic mode returns zero.",
               [0, 60, 40, 20])
    add(functions, "adc_dft_samples_u16", "uint16_t", "uint8_t code",
        "DFT length for an unshifted field code. Undefined codes return zero.",
        """    const unsigned int max_length_code = 12U;
    const unsigned int length_bias = 2U;
    return code <= max_length_code ? (uint16_t)(UINT32_C(1) << (code + length_bias)) : 0U;""")
    add(functions, "adc_nominal_rate_u32", "uint32_t", "bool rate_800_ksps",
        "Nominal rate from ADCFILTERCON bit 0 in samples/s at the corresponding clock.",
        """    return rate_800_ksps ? UINT32_C(800000) : UINT32_C(1600000);""")


def real_functions(functions, precision):
    adc = functions["adc"]
    low_power = functions["low_power"]
    high_speed = functions["high_speed"]
    calibration = functions["calibration"]

    def real(target, name, args, doc, body):
        add_real(target, precision, name, args, doc, body)

    real(adc, "adc_pga", "uint8_t code",
         "ADC PGA gain for an unshifted field code. Undefined codes return zero.",
         """    const REAL gains[] = { 1.0@lit@, 1.5@lit@, 2.0@lit@, 4.0@lit@, 9.0@lit@ };
    return code < 5U ? gains[code] : 0.0@lit@;""")
    real(adc, "adc_differential_limit", "uint8_t pga_code",
         "Maximum pseudo-differential swing in volts from VBIAS_CAP for a PGA code. Undefined codes return zero.",
         """    const REAL limits[] = { 0.9@lit@, 0.9@lit@, 0.6@lit@, 0.3@lit@, 0.133@lit@ };
    return pga_code < 5U ? limits[pga_code] : 0.0@lit@;""")
    real(adc, "adc_voltage", "uint16_t code, REAL scale, REAL pga",
         "Decode offset binary to differential volts. Supply measured VREF or the 1.835 V scale for PGA 1.5, and use a positive PGA.",
         """    const REAL midpoint = 32768.0@lit@;
    return (((REAL)code - midpoint) / midpoint) * (scale / pga);""")
    real(adc, "adc_single_ended_voltage", "uint16_t code, REAL scale, REAL pga, REAL vbias_cap",
         "Single-ended voltage in volts for MUXSELN=VBIAS_CAP. Supply measured VBIAS_CAP.",
         f"""    return @p@adc_voltage{precision[1]}(code, scale, pga) + vbias_cap;""")
    real(adc, "adc_temperature_c", "REAL sample, REAL pga",
         "Convert TEMPSENSDAT or the chopped average to degrees Celsius with positive PGA.",
         """    const REAL codes_per_kelvin = 8.13@lit@;
    const REAL kelvin_zero_c = 273.15@lit@;
    return sample / (pga * codes_per_kelvin) - kelvin_zero_c;""")
    real(adc, "adc_decimated_rate", "REAL raw_sps, uint16_t sinc3_osr, uint16_t sinc2_osr",
         "Output samples/s after the given decimations. Pass OSR 1 for any bypassed stage. Zero OSR returns zero.",
         """    if (sinc3_osr == 0U || sinc2_osr == 0U) {
        return 0.0@lit@;
    }
    return raw_sps / ((REAL)sinc3_osr * (REAL)sinc2_osr);""")
    real(adc, "adc_dft_bin", "REAL signal_hz, uint16_t samples, REAL input_sps",
         "Fractional DFT bin at a positive input sample rate. Coherent sampling requires an integer result.",
         """    return (signal_hz / input_sps) * (REAL)samples;""")
    for name, libm, doc in (
        ("adc_dft_magnitude", "hypot", "DFT complex magnitude in the supplied units."),
        ("adc_dft_angle", "atan2", "DFT complex angle in radians, from -pi through pi."),
    ):
        symbol = libm + precision[2]
        pair = "imag, real" if libm == "atan2" else "real, imag"
        real(adc, name, "REAL real, REAL imag", doc,
             f"""    extern REAL {symbol}(REAL, REAL);
    return {symbol}({pair});""")
    for name, doc, divisor in (
        ("adc_effective_bits", "Effective bits from positive full input span and RMS noise in the same units.", ""),
        ("adc_peak_to_peak_bits", "Peak-to-peak effective bits from positive full input span and RMS noise in the same units.", " / peak_to_peak_factor"),
    ):
        symbol = "log2" + precision[2]
        factor = "\n    const REAL peak_to_peak_factor = 6.6@lit@;" if divisor else ""
        real(adc, name, "REAL full_span, REAL rms_noise", doc,
             f"""    extern REAL {symbol}(REAL);{factor}
    return {symbol}((full_span / rms_noise){divisor});""")

    for bits, steps in ((6, 64), (12, 1)):
        real(low_power, f"lpdac{bits}_voltage", "uint16_t code",
             f"Nominal {bits}-bit LPDAC voltage before ladder interaction. Supply a {bits}-bit code.",
             f"""    const REAL offset = 0.2@lit@;
    const REAL step = {steps}.0@lit@ * 2.2@lit@ / 4095.0@lit@;
    return offset + (REAL)code * step;""")
    real(low_power, "lpdac_bias", "REAL vbias, REAL vzero",
         "Signed RE0-to-SE0 DC bias in volts from the actual DAC levels.",
         """    return vbias - vzero;""")
    real(low_power, "tia_current", "REAL differential_volts, REAL rtia_ohm",
         "Signed TIA current in amperes for a positive measured feedback resistance.",
         """    return differential_volts / rtia_ohm;""")
    real(low_power, "lptia_rtia_limit", "REAL max_current_abs_a",
         "Low-power feedback sizing limit in ohms at PGA 1 or 1.5 for positive worst-case current magnitude.",
         """    const REAL differential_limit_v = 0.9@lit@;
    return differential_limit_v / max_current_abs_a;""")

    real(high_speed, "hsdac_voltage", "uint16_t code, bool low_gain, bool attenuated",
         "Nominal differential HSDAC volts. The bipolar operating codes are 0x200 through 0xE00.",
         """    const REAL midpoint = 2048.0@lit@;
    const REAL scale_v = 0.4044@lit@;
    const REAL gain = low_gain ? 0.25@lit@ : 2.0@lit@;
    const REAL attenuation = attenuated ? 0.2@lit@ : 1.0@lit@;
    return (((REAL)code - midpoint) / midpoint) * scale_v * gain * attenuation;""")
    real(high_speed, "hsdac_sine_vpp", "uint16_t amplitude, bool low_gain, bool attenuated",
         "Nominal sine output in peak-to-peak volts for an 11-bit WGAMPLITUDE code.",
         """    const REAL max_amplitude = 2047.0@lit@;
    const REAL scale_v = 0.8088@lit@;
    const REAL gain = low_gain ? 0.25@lit@ : 2.0@lit@;
    const REAL attenuation = attenuated ? 0.2@lit@ : 1.0@lit@;
    return ((REAL)amplitude / max_amplitude) * scale_v * gain * attenuation;""")

    real(calibration, "adc_gain_factor", "uint16_t code",
         "ADC calibration gain factor for a valid positive code. A zero code is invalid.",
         """    const REAL unity_code = 16384.0@lit@;
    return (REAL)code / unity_code;""")
    real(calibration, "adc_offset_codes", "uint16_t word",
         "Decode the 15-bit two's-complement ADC offset in ADC code units.",
         """    const int32_t sign = (int32_t)UINT32_C(0x4000);
    const int32_t mask = (int32_t)UINT32_C(0x7FFF);
    const REAL adc_code_step = 0.25@lit@;
    const int32_t signed_code = (((int32_t)word & mask) ^ sign) - sign;
    return (REAL)signed_code * adc_code_step;""")


def analog_functions(reference: Path):
    """Build the function records used by the C header and source templates."""
    resistors = {}
    with (reference / "assets" / "tia-resistors.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            values = resistors.setdefault((row["register"], row["field"]), [])
            if int(row["code"], 16) != len(values):
                raise ValueError(f"Unexpected resistor code order: {row}")
            values.append(int(row["nominal_ohm"] or 0))
    functions = {name: [] for name in ("adc", "low_power", "high_speed", "calibration")}
    adc_integer_functions(functions["adc"])
    low_power_functions(functions["low_power"], resistors)
    high_speed_functions(functions["high_speed"], resistors, de0_resistors(reference))
    for precision in (("float", "_f32", "f"), ("double", "_f64", "")):
        real_functions(functions, precision)
    return functions
