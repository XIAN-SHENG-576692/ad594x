"""Unshifted field encodings from the parsed datasheet topic guides."""

# bring-up.md
CLOCK_SOURCES = {"HFOSC": 0, "HFXTAL": 1, "LFOSC": 2, "EXTCLK": 3}

ENUMS = {
    ("CLKSEL", "ADCCLKSEL"): CLOCK_SOURCES,
    ("CLKSEL", "SYSCLKSEL"): CLOCK_SOURCES,
    ("PWRMOD", "PWRMOD"): {"ACTIVE": 1, "HIBERNATE": 2},
    ("PWRMOD", "RAMRETEN"): {"DISCARD": 0, "RETAIN": 1},
    ("PWRMOD", "ADCRETEN"): {"DISCARD": 0, "RETAIN": 1},
    ("PWRMOD", "SEQSLPEN"): {"DISABLED": 0, "ENABLED": 1},
    ("PWRMOD", "TMRSLPEN"): {"DISABLED": 0, "ENABLED": 1},
    ("PWRKEY", "PWRKEY"): {"FIRST_UNLOCK": 0x4859, "SECOND_UNLOCK": 0xF27B},
    ("OSCKEY", "OSCKEY"): {"UNLOCK": 0xCB14},
    ("RSTCONKEY", "KEY"): {"UNLOCK": 0x12EA},
    ("LPMODEKEY", "KEY"): {"UNLOCK": 0xC59D6},
    ("LPMODECLKSEL", "LFSYSCLKEN"): {"MHZ_16": 0, "KHZ_32": 1},
    ("LPMODECON", "ALDOEN"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("LPMODECON", "HSREFDIS"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("LPMODECON", "HFOSCPD"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("AFECON", "HSREFDIS"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("HSOSCCON", "CLK32MHZEN"): {"MHZ_32": 0, "MHZ_16": 1},
    ("PMBW", "SYSBW"): {"AUTO": 0, "KHZ_50": 1, "KHZ_100": 2, "KHZ_250": 3},
    ("PMBW", "SYSHS"): {"LOW_POWER": 0, "HIGH_POWER": 1},
    # digital.md
    ("CON", "EN"): {"DISABLED": 0, "ENABLED": 1},
    ("CON", "MSKTRG"): {"UNMASKED": 0},
    ("CON", "ENDSEQ"): {f"SLOT_{slot}": code for code, slot in enumerate("ABCDEFGH")},
    ("SEQSLPLOCK", "SEQ_SLP_PW"): {"UNLOCK": 0xA47E5},
    ("SEQTRGSLP", "TRGSLP"): {"TRIGGER": 1},
    ("SEQCON", "SEQEN"): {"DISABLED": 0, "ENABLED": 1},
    ("FIFOCON", "DATAFIFOEN"): {"DISABLED": 0, "ENABLED": 1},
    ("FIFOCON", "DATAFIFOSRCSEL"): {
        "SINC3": 0, "SINC3_CODE_1": 1, "DFT": 2, "SINC2": 3,
        "VARIANCE": 4, "MEAN": 5, "SINC3_CODE_6": 6, "SINC3_CODE_7": 7,
    },
    ("CMDDATACON", "DATAMEMMDE"): {"FIFO": 2, "STREAM": 3},
    ("CMDDATACON", "CMDMEMMDE"): {"MEMORY": 1},
    ("WGCON", "TYPESEL"): {"HSDACDAT": 0, "SINUSOID": 2, "TRAPEZOID": 3, "SQUARE": 3},
    ("WGCON", "TRAPRSTEN"): {"RESTART": 1},
    ("INTCPOL", "INTPOL"): {"NEGATIVE_EDGE": 0, "POSITIVE_EDGE": 1},
    # analog.md
    ("LPREFBUFCON", "LPBUF2P5DIS"): {"ENABLED": 0, "DISABLED": 1},
    ("LPREFBUFCON", "LPREFDIS"): {"ENABLED": 0, "DISABLED": 1},
    ("LPDACCON0", "REFSEL"): {"INTERNAL_2P5V": 0, "AVDD": 1},
    ("LPDACCON0", "VZEROMUX"): {"DAC6": 0, "DAC12": 1},
    ("LPDACCON0", "VBIASMUX"): {"DAC12": 0, "DAC6": 1},
    ("LPDACCON0", "PWDEN"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("LPDACCON0", "RSTEN"): {"WRITE_ENABLED": 1},
    ("LPDACCON0", "WAVETYPE"): {"WAVEFORM_GENERATOR": 1},
    ("LPDACCON0", "DACMDE"): {"CLOSE_SW2_SW3": 0, "CLOSE_SW0_SW4": 1},
    ("LPDACSW0", "LPMODEDIS"): {"AUTOMATIC": 0, "MANUAL": 1},
    ("LPTIACON0", "PAPDEN"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("LPTIACON0", "TIAPDEN"): {"POWER_UP": 0, "POWER_DOWN": 1},
    ("LPTIACON0", "HALFPWR"): {"NORMAL": 0, "HALF_POWER": 1},
    ("LPTIACON0", "IBOOST"): {
        "NORMAL": 0, "OUTPUT_STAGE": 1, "HIGH_BANDWIDTH": 2, "BOTH": 3,
    },
    ("HSDACCON", "INAMPGNMDE"): {"GAIN_2": 0, "GAIN_0P25": 1},
    ("HSDACCON", "ATTENEN"): {"GAIN_1": 0, "GAIN_0P2": 1},
    ("HSTIACON", "VBIASSEL"): {"INTERNAL_1P11V": 0, "VZERO0": 1},
    ("CALDATLOCK", "KEY"): {"LOCK": 0xDE87A5A0, "UNLOCK": 0xDE87A5AF},
    ("ADCCON", "GNPGA"): {"GAIN_1": 0, "GAIN_1P5": 1, "GAIN_2": 2, "GAIN_4": 3, "GAIN_9": 4},
    ("ADCFILTERCON", "ADCSAMPLERATE"): {"SPS_1600000": 0, "SPS_800000": 1},
    ("ADCFILTERCON", "AVRGEN"): {"DISABLED": 0, "ENABLED": 1},
    ("ADCFILTERCON", "SINC3BYP"): {"FILTER": 0, "BYPASS": 1},
    ("ADCFILTERCON", "LPFBYPEN"): {"FILTER": 0, "BYPASS": 1},
    ("ADCFILTERCON", "SINC3OSR"): {"OSR_5": 0, "OSR_4": 1, "OSR_2": 2, "OSR_5_CODE_3": 3},
    ("DFTCON", "DFTINSEL"): {"SINC2": 0, "CALIBRATED_ADC": 1, "RAW_ADC": 2, "SINC2_CODE_3": 3},
    ("DFTCON", "HANNINGEN"): {"DISABLED": 0, "ENABLED": 1},
    ("TEMPSENS", "CHOPFRESEL"): {"KHZ_6P25": 0},
    ("TEMPSENS", "CHOPCON"): {"ENABLED": 1},
    ("REPEATADCCNV", "NUM"): {"SAMPLES_256": 0xFF},
    ("SWCON", "SWSOURCESEL"): {"GROUPED": 0, "FULL_CONTROL": 1},
    ("SWMUX", "CMMUX"): {"CONNECT_LPF0_COMMON_MODE": 1},
}

for field in ("DATA_MEM_SEL", "CMD_MEM_SEL"):
    ENUMS["CMDDATACON", field] = {"KIB_2": 1, "KIB_4": 2, "KIB_6": 3}

for slot in "ABCDEFGH":
    ENUMS["SEQORDER", f"SEQ{slot}"] = {f"SEQUENCE_{index}": index for index in range(4)}

EXTERNAL_MODES = {
    "RISING_EDGE": 0, "FALLING_EDGE": 1, "BOTH_EDGES": 2, "HIGH_LEVEL": 3,
    "LOW_LEVEL": 4, "FALLING_EDGE_CODE_5": 5, "BOTH_EDGES_CODE_6": 6, "HIGH_LEVEL_CODE_7": 7,
}
GPIO_FUNCTIONS = (
    ("INT0", "SEQ0_TRIGGER", "SYNC0", "GPIO"),
    ("GPIO", "SEQ1_TRIGGER", "SYNC1", "DEEP_SLEEP"),
    ("POR", "SEQ2_TRIGGER", "SYNC2", "EXTCLK"),
    ("GPIO", "SEQ3_TRIGGER", "SYNC3", "INT0"),
    ("GPIO", "SEQ0_TRIGGER", "SYNC4", "INT1"),
    ("GPIO", "SEQ1_TRIGGER", "SYNC5", "EXTCLK"),
    ("GPIO", "SEQ2_TRIGGER", "SYNC6", "INT0"),
    ("GPIO", "SEQ3_TRIGGER", "SYNC7", "INT1"),
)
for pin, functions in enumerate(GPIO_FUNCTIONS):
    ENUMS["GP0CON", f"PIN{pin}CFG"] = {name: code for code, name in enumerate(functions)}
    ENUMS[f"EI{pin // 4}CON", f"IRQ{pin}MDE"] = EXTERNAL_MODES

SINC2_OSRS = (22, 44, 89, 178, 267, 533, 640, 667, 800, 889, 1067, 1333)
AVG_SAMPLES = (2, 4, 8, 16)
STATS_SAMPLES = (128, 64, 32, 16, 8)

ENUMS["ADCFILTERCON", "SINC2OSR"] = {f"OSR_{ratio}": code for code, ratio in enumerate(SINC2_OSRS)}
ENUMS["ADCFILTERCON", "AVRGNUM"] = {f"SAMPLES_{count}": code for code, count in enumerate(AVG_SAMPLES)}
ENUMS["DFTCON", "DFTNUM"] = {f"SAMPLES_{1 << (code + 2)}": code for code in range(13)}
ENUMS["STATSCON", "SAMPLENUM"] = {f"SAMPLES_{count}": code for code, count in enumerate(STATS_SAMPLES)}

# analog.md Table 83. Preserve documented alternate encodings with a code suffix.
GROUPED_SWITCHES = {
    "TMUXCON": ("OPEN", "T1", "T2", "T3", "T4", "T5", "T6", "T7",
                "TR1", "ALL", "OPEN", "OPEN", "OPEN", "OPEN", "OPEN", "OPEN"),
    "NMUXCON": ("NL", "N1", "N2", "N3", "N4", "N5", "N6", "N7",
                None, "N9", "NR1", "NL2", "NL2", "NL2", "NL2", "OPEN"),
    "PMUXCON": ("PL", "PR0", "P2", "P3", "P4", "P5", "P6", "P7",
                "P8", "P9", None, "P11", None, "PL2", "PL2", "OPEN"),
    "DMUXCON": ("OPEN", "DR0", "D2", "D3", "D4", "D5", "D6", "D7",
                "D8", "ALL", "OPEN", "OPEN", "OPEN", "OPEN", "OPEN", "OPEN"),
}
for field, options in GROUPED_SWITCHES.items():
    encodings = {}
    for code, name in enumerate(options):
        if name is not None:
            label = f"{name}_CODE_{code}" if name in encodings else name
            encodings[label] = code
    ENUMS["SWCON", field] = encodings

FULL_SWITCHES = {
    "DSWFULLCON": "DR0 D2 D3 D4 D5 D7 D8",
    "NSWFULLCON": "N1 N2 N3 N4 N5 N6 N7 N9 NR1 NL NL2",
    "PSWFULLCON": "PR0 P2 P3 P4 P5 P6 P7 P8 P9 P11 PL PL2",
    "TSWFULLCON": "T1 T2 T3 T4 T5 T6 T7 T9 T10 TR1",
    "LPDACSW0": "SW0 SW1 SW2 SW3 SW4",
}
for register, switches in FULL_SWITCHES.items():
    for field in switches.split():
        ENUMS[register, field] = {"OPEN": 0, "CLOSED": 1}


def de0_enums(reference):
    from analog_functions import de0_resistors

    encodings = {
        f"RTIA_{nominal}_OHM_RLOAD_{load}_OHM": code
        for code, _, load, nominal in de0_resistors(reference)
    }
    encodings["OPEN"] = 0xFF
    return encodings
