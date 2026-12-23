"""Fastest run-length decoder: split the counts out with bytes.translate,
cache each distinct count's int value, and grow one bytearray in place.

Reads the single /input/<id>.in file (one line of letter+count pairs,
e.g. a3b2c1) and writes the decoded letters plus one LF to
/output/<id>.out. No regular expressions: loading re costs more CPU
than the whole decode. Only os is imported, and the interpreter has
already loaded it before this file runs.
"""

import os


def main():
    env = os.environ
    in_dir = env.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = env.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]

    fd = os.open(in_dir + "/" + name, os.O_RDONLY)
    data = os.read(fd, 1048576)
    if len(data) == 1048576:  # longer than any valid line; read the rest
        parts = [data]
        while True:
            chunk = os.read(fd, 1048576)
            if not chunk:
                break
            parts.append(chunk)
        data = b"".join(parts)
    os.close(fd)

    # Letters in pair order: delete every digit and the trailing LF.
    letters = data.translate(None, b"0123456789\n")
    # Counts in pair order: turn each letter (and the LF) into a space,
    # then split. Both passes run in C over the raw bytes.
    counts = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27)
    ).split()

    # Single-byte letter by byte value, so the loop indexes directly.
    letter_byte = [b""] * 97 + [
        b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
        b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
        b"u", b"v", b"w", b"x", b"y", b"z",
    ]
    # Distinct counts are few (most are 1..20); cache count -> int so
    # int() runs once per distinct count, not once per pair.
    cache = {
        b"1": 1, b"2": 2, b"3": 3, b"4": 4, b"5": 5,
        b"6": 6, b"7": 7, b"8": 8, b"9": 9, b"10": 10,
        b"11": 11, b"12": 12, b"13": 13, b"14": 14, b"15": 15,
        b"16": 16, b"17": 17, b"18": 18, b"19": 19, b"20": 20,
    }
    out = bytearray()
    for letter, count in zip(letters, counts):
        try:
            n = cache[count]
        except KeyError:
            n = cache[count] = int(count)
        out += letter_byte[letter] * n

    fd = os.open(
        out_dir + "/" + name[:-2] + "out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o644,
    )
    view = memoryview(out)
    while view:
        view = view[os.write(fd, view):]
    os.write(fd, b"\n")
    os.close(fd)


main()
