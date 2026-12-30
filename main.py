#!/usr/bin/env python3
"""Count CSV fields per line with a simple quote-aware scanner.

Input:  the single file /input/<id>.in  (valid UTF-8, may contain
        a BOM, NUL bytes, or emoji).
Output: /output/<id>.out with one field count per line, each
        followed by LF.

Lines are separated by LF only. Other separators (CR is absent;
VT, FF, U+0085, U+2028, U+2029) are ordinary line content, so
bytes are split on b"\\n" and never with splitlines().

Scanner, per line (quote flag starts off):
  - '"' toggles the quote flag, except a '"' immediately followed
    by another '"' while the flag is ON: both are consumed as one
    literal quote and the flag stays ON.
  - ',' while the flag is OFF ends a field.
  - Quotes count anywhere in the line, not just at a field start.
  - An unclosed quote keeps the flag ON to the end of the line.
  - An empty line is 1 field; a line of commas is commas + 1.

Reading raw bytes is safe here: in UTF-8, the ASCII bytes for
'"' (0x22) and ',' (0x2C) never occur inside a multi-byte
sequence, and a BOM or NUL is just ordinary content.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"

QUOTE = 0x22  # "
COMMA = 0x2C  # ,


def count_fields(line: bytes) -> int:
    fields = 1
    in_quotes = False
    i = 0
    n = len(line)
    while i < n:
        byte = line[i]
        if byte == QUOTE:
            if in_quotes and i + 1 < n and line[i + 1] == QUOTE:
                # Escaped quote inside a quoted section: consume
                # both, flag stays ON.
                i += 2
                continue
            in_quotes = not in_quotes
        elif byte == COMMA and not in_quotes:
            fields += 1
        i += 1
    return fields


def split_lines(data: bytes) -> list[bytes]:
    if not data:
        return []
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The file ends with LF and there is no extra line after
        # it, so the trailing empty piece from split() is not a
        # line. (A file ending in two LFs keeps its final empty
        # line: b"a\n\n" -> [b"a", b""].)
        lines.pop()
    return lines


def main() -> None:
    names = sorted(
        name for name in os.listdir(INPUT_DIR) if name.endswith(".in")
    )
    if not names:
        return
    name = names[0]
    stem = name[: -len(".in")]

    with open(os.path.join(INPUT_DIR, name), "rb") as handle:
        data = handle.read()

    counts = [str(count_fields(line)) for line in split_lines(data)]
    # One count per line, every count terminated by a bare LF.
    output = "".join(count + "\n" for count in counts)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(
        os.path.join(OUTPUT_DIR, stem + ".out"), "w", encoding="utf-8", newline="\n"
    ) as handle:
        handle.write(output)


if __name__ == "__main__":
    main()
