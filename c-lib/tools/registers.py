"""Translate the parsed-datasheet register and encoding tables."""

import csv
import re
from collections import defaultdict

from field_enums import ENUMS, de0_enums

BLOCKS = {
    "gpio": "GP0CON GP0OEN GP0PE GP0IEN GP0IN GP0OUT GP0SET GP0CLR GP0TGL",
    "system": (
        "ADIID CHIPID CLKCON0 CLKEN1 CLKSEL SWRSTCON PWRMOD PWRKEY OSCKEY OSCCON "
        "RSTSTA RSTCONKEY HSOSCCON LOSCTST CLKEN0 AFECON LPMODEKEY LPMODECLKSEL LPMODECON PMBW"
    ),
    "wake_timer": "CON SEQORDER TMRCON " + " ".join(
        f"SEQ{i}{suffix}" for i in range(4)
        for suffix in ("WUPL", "WUPH", "SLEEPL", "SLEEPH")
    ),
    "interrupt": "EI0CON EI1CON EI2CON EICLR AFEGENINTSTA INTCPOL INTCCLR INTCSEL0 INTCSEL1 INTCFLAG0 INTCFLAG1",
    "sequencer": "TRIGSEQ SEQCON SYNCEXTDEVICE SEQCRC SEQCNT SEQTIMEOUT SEQSLPLOCK SEQTRGSLP SEQ0INFO SEQ1INFO SEQ2INFO SEQ3INFO",
    "fifo": "FIFOCON DATAFIFORD CMDFIFOWRITE CMDFIFOWADDR CMDDATACON DATAFIFOTHRES FIFOCNTSTA",
    "switch_matrix": "SWCON DSWFULLCON NSWFULLCON PSWFULLCON TSWFULLCON DSWSTA PSWSTA NSWSTA TSWSTA",
    "waveform": (
        "WGCON WGDCLEVEL1 WGDCLEVEL2 WGDELAY1 WGDELAY2 WGSLOPE1 WGSLOPE2 "
        "WGFCW WGPHASE WGOFFSET WGAMPLITUDE"
    ),
    "adc": (
        "ADCFILTERCON ADCDAT DFTREAL DFTIMAG SINC2DAT TEMPSENSDAT ADCMIN ADCMINSM "
        "ADCMAX ADCMAXSMEN ADCDELTA DFTCON TEMPSENS ADCCON STATSVAR STATSCON STATSMEAN "
        "REPEATADCCNV ADCBUFCON"
    ),
    "low_power": "LPTIASW0 LPTIACON0 LPDACDAT0 LPDACSW0 LPDACCON0 SWMUX",
    "reference": "LPREFBUFCON BUFSENCON",
    "high_speed": "HSDACCON HSDACDAT HSRTIACON DE0RESCON HSTIACON",
    "calibration": (
        "CALDATLOCK ADCOFFSETHSTIA ADCGAINTEMPSENS ADCOFFSETTEMPSENS ADCGAINGN1 "
        "ADCOFFSETGN1 DACGAIN DACOFFSETATTEN DACOFFSET ADCGAINGN1P5 ADCGAINGN2 "
        "ADCGAINGN4 ADCGAINHSTIA ADCOFFSETLPTIA ADCGNLPTIA ADCGAINGN9 DACOFFSETATTENHS "
        "DACOFFSETHS ADCOFFSETGN2 ADCOFFSETGN1P5 ADCOFFSETGN9 ADCOFFSETGN4"
    ),
}
READABLE = {"R", "R/W", "R/W1C", "R/WS", "R/W1"}
WRITABLE = READABLE - {"R"} | {"W"}


def rows(reference, filename):
    with (reference / "assets" / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t"))


def identifier(value):
    return re.sub(r"[^A-Z0-9]+", "_", value.upper()).strip("_")


def is_identity(meaning, value):
    if re.fullmatch(r"0X[0-9A-F]+", meaning):
        return int(meaning, 16) == value
    return meaning.isdecimal() and int(meaning) == value


def resets(value):
    return [int(part, 16) for part in value.split("|") if part.startswith("0x")]


def add_enum(encodings, register, field, meaning, code):
    values = encodings.setdefault((register, field), {})
    if meaning in values and values[meaning] != code:
        meaning = f"{meaning}_CODE_{code:02X}"
    if meaning in values and values[meaning] != code:
        raise ValueError(f"Conflicting {register}.{field} enum {meaning}")
    values[meaning] = code


def encoding_tables(reference):
    encodings = {key: dict(values) for key, values in ENUMS.items()}
    encodings["DE0RESCON", "DE0RCON"] = de0_enums(reference)
    for row in rows(reference, "adc-mux.tsv"):
        if row["input"] not in {"reserved", "not specified"}:
            add_enum(encodings, "ADCCON", row["field"], identifier(row["input"]), int(row["code"], 16))
    for row in rows(reference, "tia-resistors.tsv"):
        if row["constraint"] == "not specified":
            continue
        meaning = row["constraint"] if not row["nominal_ohm"] or row["constraint"] == "bypass" else (
            f"{row['nominal_ohm']}_OHM"
        )
        add_enum(encodings, row["register"], row["field"], identifier(meaning), int(row["code"], 16))
    return encodings


def register_blocks(reference):
    register_to_block = {
        name: block for block, names in BLOCKS.items() for name in names.split()
    }
    blocks = {block: [] for block in BLOCKS}
    field_rows = defaultdict(list)
    for row in rows(reference, "register-fields.tsv"):
        field_rows[row["address"]].append(row)
    enums = encoding_tables(reference)
    for row in rows(reference, "registers.tsv"):
        name = row["register"]
        reg = dict(name=name, address=int(row["address"], 16), resets=resets(row["reset"]),
                   readable=0, writable=0, w1c=0, reserved=0, fields=[])
        covered = 0
        for field in field_rows.pop(row["address"]):
            if field["register"] != name:
                raise ValueError(f"Mismatched register name at {row['address']}")
            upper, lower = int(field["msb"]), int(field["lsb"])
            width = upper - lower + 1
            mask = ((1 << width) - 1) << lower
            if covered & mask or upper >= int(row["spi_bits"]):
                raise ValueError(f"Invalid bit range {name}[{upper}:{lower}]")
            covered |= mask
            field_name = identifier(field["field"])
            access = field["access"]
            if field_name in {"RESERVED", "NOT_SPECIFIED"}:
                reg["reserved"] |= mask
                field_name = f"{field_name}_{upper}_{lower}"
            else:
                if access in READABLE:
                    reg["readable"] |= mask
                if access in WRITABLE:
                    reg["writable"] |= mask
                if (access == "R/W1C" or (name == "INTCCLR" and access == "W")
                        or (name == "EICLR" and re.fullmatch(r"IRQ[0-7]", field_name))):
                    reg["w1c"] |= mask
            values = enums.pop((name, field_name), {})
            if any(not 0 <= value < (1 << width) for value in values.values()):
                raise ValueError(f"Encoding outside {name}.{field_name}")
            reg["fields"].append(dict(
                name=field_name, position=lower, width=width, mask=mask,
                resets=resets(field["reset"]),
                enums={key: value for key, value in values.items()
                       if not is_identity(key, value)},
            ))
        reg["reserved"] |= ((1 << int(row["spi_bits"])) - 1) & ~covered
        blocks[register_to_block[name]].append(reg)
    if field_rows or enums:
        raise ValueError(f"Unmatched field rows or enum keys: {list(field_rows)} {list(enums)}")
    actual_registers = {reg["name"] for regs in blocks.values() for reg in regs}
    if register_to_block.keys() != actual_registers:
        raise ValueError(f"Unused register grouping: {register_to_block.keys() - actual_registers}")
    return blocks
