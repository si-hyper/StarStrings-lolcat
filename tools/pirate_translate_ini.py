#!/usr/bin/env python3
"""Translate Star Citizen localization INI values into pirate-style text."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path


PROTECTED_RE = re.compile(
    r"(<[^>]*>|~[A-Za-z_][A-Za-z0-9_]*(?:\([^)]*\))?|%[0-9.$]*[A-Za-z]|"
    r"\{[^}]*\}|\[[A-Z0-9!*/ -]{1,16}\])"
)


PHRASES = (
    ("good luck", "fair winds"),
    ("take care", "sail safe"),
    ("hello", "ahoy"),
    ("hi", "ahoy"),
    ("hey", "ahoy"),
    ("urgent request", "urgent call fer hands"),
    ("urgent call", "urgent call fer hands"),
    ("contractor liaison officer", "privateer liaison officer"),
    ("contract manager", "contract quartermaster"),
    ("risk assessment", "danger reckonin'"),
    ("scenario progress points", "scenario plunder points"),
    ("reputation awarded", "renown awarded"),
    ("potential blueprints", "possible treasure maps"),
    ("quantum", "star-jump"),
    ("freight elevator", "cargo lift"),
    ("shipping coordinators", "dockmasters"),
    ("logistics team", "dockside crew"),
    ("take care of", "sail safe with"),
    ("deal with", "settle accounts with"),
    ("need help", "need aid"),
    ("we need", "we be needin'"),
    ("you need", "ye be needin'"),
    ("we will", "we'll"),
    ("you will", "ye'll"),
    ("you can", "ye can"),
    ("you're", "ye be"),
    ("yourself", "yerself"),
    ("your own", "yer own"),
    ("the verse", "the 'verse"),
    ("the empire", "the empire"),
)


WORDS = {
    "aboard": "aboard",
    "about": "about",
    "accept": "take",
    "accepted": "taken",
    "accepting": "takin'",
    "access": "get into",
    "active": "active",
    "allies": "mates",
    "ally": "mate",
    "ambush": "ambush",
    "ambushed": "ambushed",
    "arrive": "make port",
    "arrived": "made port",
    "arrives": "makes port",
    "assist": "lend a hand",
    "assistance": "aid",
    "attack": "raid",
    "attacked": "raided",
    "attacking": "raidin'",
    "available": "ready",
    "backup": "mates",
    "beacon": "signal",
    "beacons": "signals",
    "before": "afore",
    "best": "best",
    "boxes": "crates",
    "box": "crate",
    "bring": "bring",
    "bringing": "bringin'",
    "cargo": "booty",
    "chance": "shot",
    "client": "patron",
    "clients": "patrons",
    "company": "crew",
    "complete": "finish",
    "completed": "finished",
    "confidential": "secret",
    "consider": "reckon on",
    "contract": "charter",
    "contractor": "privateer",
    "contractors": "privateers",
    "criminal": "scoundrel",
    "criminals": "scoundrels",
    "crew": "crew",
    "credited": "paid",
    "credits": "coin",
    "customer": "patron",
    "customers": "patrons",
    "data": "data",
    "deal": "handle",
    "defend": "guard",
    "defending": "guardin'",
    "deliver": "haul",
    "delivered": "hauled",
    "delivery": "haul",
    "destination": "port",
    "dispatch": "set sail",
    "download": "download",
    "elevator": "lift",
    "enemies": "foes",
    "enemy": "foe",
    "escape": "slip away",
    "escort": "guard",
    "friend": "mate",
    "friends": "mates",
    "from": "from",
    "goods": "goods",
    "guide": "chart",
    "hack": "hack",
    "hangar": "dock",
    "hauler": "cargo ship",
    "hauling": "haulin'",
    "help": "aid",
    "hideout": "hidey-hole",
    "hideouts": "hidey-holes",
    "important": "vital",
    "information": "word",
    "job": "charter",
    "location": "whereabouts",
    "manager": "quartermaster",
    "materials": "stores",
    "mission": "errand",
    "money": "coin",
    "outlaw": "scallywag",
    "outlaws": "scallywags",
    "payment": "coin",
    "pilot": "helmsman",
    "pilots": "helmsmen",
    "pirate": "pirate",
    "please": "if ye please",
    "protect": "guard",
    "recover": "reclaim",
    "recovered": "reclaimed",
    "recovering": "reclaimin'",
    "recovery": "reclaimin'",
    "repair": "mend",
    "repaired": "mended",
    "repairs": "mends",
    "request": "call",
    "resources": "stores",
    "resource": "store",
    "retrieve": "fetch",
    "retrieved": "fetched",
    "reward": "bounty",
    "rewards": "bounties",
    "scan": "spy",
    "security": "watch",
    "ship": "ship",
    "ships": "ships",
    "stashed": "cached",
    "station": "port",
    "stations": "ports",
    "stole": "swiped",
    "stolen": "swiped",
    "target": "mark",
    "targets": "marks",
    "the": "th'",
    "their": "their",
    "them": "them",
    "there": "there",
    "this": "this",
    "to": "t'",
    "transport": "haul",
    "transporter": "hauler",
    "transporters": "haulers",
    "trouble": "rough water",
    "urgent": "dire",
    "use": "use",
    "user": "hand",
    "vehicle": "vessel",
    "vessel": "vessel",
    "vessels": "vessels",
    "warning": "warnin'",
    "weapon": "blade",
    "weapons": "arms",
    "with": "wit'",
    "you": "ye",
    "your": "yer",
    "yours": "yers",
}


WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z']*\b")


def match_case(source: str, replacement: str) -> str:
    if source.isupper():
        return replacement.upper()
    if source[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def replace_phrases(text: str) -> str:
    for source, replacement in PHRASES:
        text = re.sub(
            rf"\b{re.escape(source)}\b",
            lambda match: match_case(match.group(0), replacement),
            text,
            flags=re.IGNORECASE,
        )
    return text


def replace_words(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        word = match.group(0)
        replacement = WORDS.get(word.lower())
        if replacement is None:
            return word
        return match_case(word, replacement)

    return WORD_RE.sub(repl, text)


def add_flavor(text: str) -> str:
    alpha_count = len(re.findall(r"[A-Za-z]", text))
    digit_count = len(re.findall(r"\d", text))
    if (
        len(text) < 18
        or alpha_count < 20
        or digit_count > alpha_count
        or not re.search(r"[.!?](?:\\n|$)", text)
    ):
        return text
    if re.search(r"\b(Arrr|Ahoy|Avast|Yarr)\b", text, re.IGNORECASE):
        return text
    return "Arrr! " + text


def translate_segment(text: str) -> str:
    text = replace_phrases(text)
    text = replace_words(text)
    text = re.sub(r"\bisn['’]t\b", "ain't", text, flags=re.IGNORECASE)
    text = re.sub(r"\baren['’]t\b", "ain't", text, flags=re.IGNORECASE)
    text = re.sub(r"\bcan['’]t\b", "can't", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwon['’]t\b", "won't", text, flags=re.IGNORECASE)
    text = re.sub(r"\bgoing\b", "goin'", text, flags=re.IGNORECASE)
    text = re.sub(r"\blooking\b", "lookin'", text, flags=re.IGNORECASE)
    text = re.sub(r"\bprocessing\b", "processin'", text, flags=re.IGNORECASE)
    return text


def translate_value(value: str) -> str:
    if not value or not re.search(r"[A-Za-z]", value):
        return value

    parts: list[str] = []
    cursor = 0
    for match in PROTECTED_RE.finditer(value):
        parts.append(translate_segment(value[cursor : match.start()]))
        parts.append(match.group(0))
        cursor = match.end()
    parts.append(translate_segment(value[cursor:]))
    return add_flavor("".join(parts))


def translate_line(line: str) -> str:
    if "=" not in line or line.lstrip().startswith(("#", ";")):
        return line

    key, value = line.split("=", 1)
    newline = ""
    if value.endswith("\n"):
        value = value[:-1]
        newline = "\n"
    return f"{key}={translate_value(value)}{newline}"


def read_source(path: Path, source_ref: str | None) -> tuple[str, bool]:
    if source_ref is None:
        raw = path.read_bytes()
    else:
        raw = subprocess.check_output(
            ["git", "show", f"{source_ref}:{path.as_posix()}"],
            stderr=subprocess.DEVNULL,
        )
    return raw.decode("utf-8-sig"), raw.startswith(b"\xef\xbb\xbf")


def translate_file(path: Path, source_ref: str | None) -> bool:
    original, had_bom = read_source(path, source_ref)
    translated = "".join(translate_line(line) for line in original.splitlines(True))
    current = path.read_text(encoding="utf-8-sig")
    if current == translated:
        return False

    prefix = "\ufeff" if had_bom else ""
    path.write_text(prefix + translated, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source-ref",
        help="Translate from a git ref instead of the current file contents.",
    )
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()

    changed = 0
    for path in args.files:
        if translate_file(path, args.source_ref):
            changed += 1
            print(f"translated {path}")
        else:
            print(f"unchanged {path}")
    print(f"{changed} file(s) changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
