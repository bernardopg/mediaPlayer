#!/usr/bin/env python3
"""Fuzz the PNG decoder of the QML smoke test, alpha_rows in scripts/qml_smoke.py.

The smoke test judges the widget's rounded corners by this decoder, so a wrong
pixel hides a defect or invents one. Each input becomes an RGBA image, encoded
here with a filter per row, split IDAT chunks and extra chunks. The decoder must
return exactly the alpha values that went in, and refuse the PNG kinds it does
not implement.

Run: tests/fuzz/run (see docs/development-gates.md)
"""
import random
import struct
import types
import zlib

import atheris

from common import ContractViolation, fuzz, load, pick

smoke = load("qml_smoke.py")


def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def predict(method, left, up, corner):
    """The PNG specification's prediction for one byte (section 9)."""
    if method == 4:
        distances = [(abs(up - corner), left), (abs(left - corner), up), (abs(left + up - 2 * corner), corner)]
        return min(distances, key=lambda pair: pair[0])[1]
    return (0, left, up, (left + up) // 2)[method]


def encode(data, dice, width, height, pixels):
    stride, raw = width * 4, bytearray()
    for y in range(height):
        method = dice.randrange(5)
        raw.append(method)
        for i in range(stride):
            at = y * stride + i
            left = pixels[at - 4] if i >= 4 else 0
            up = pixels[at - stride] if y else 0
            corner = pixels[at - stride - 4] if y and i >= 4 else 0
            raw.append((pixels[at] - predict(method, left, up, corner)) & 0xFF)
    packed, body = zlib.compress(bytes(raw), data.ConsumeIntInRange(0, 9)), b""
    while packed:
        if data.ConsumeBool():
            body += chunk(pick(data, [b"tEXt", b"pHYs", b"IDAT"]), b"")
        size = data.ConsumeIntInRange(1, len(packed))
        body += chunk(b"IDAT", packed[:size])
        packed = packed[size:]
    return body


def test_one_input(raw):
    data = atheris.FuzzedDataProvider(raw)
    width, height = data.ConsumeIntInRange(1, 12), data.ConsumeIntInRange(1, 8)
    kind = (8, 6, 0) if data.ConsumeIntInRange(0, 15) else (
        pick(data, [1, 2, 4, 8, 16]), pick(data, [0, 2, 3, 4, 6]), data.ConsumeIntInRange(0, 1))
    size = width * height * 4
    # A few close values make the ties that the Paeth filter must break in order.
    dice = random.Random(data.ConsumeInt(4))
    pixels = bytes(dice.choices(range(pick(data, [4, 256])), k=size))
    header = struct.pack(">IIBBBBB", width, height, kind[0], kind[1], 0, 0, kind[2])
    image = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + encode(data, dice, width, height, pixels) + chunk(b"IEND", b"")
    path = types.SimpleNamespace(name="fuzz.png", read_bytes=lambda: image)
    try:
        rows = smoke.alpha_rows(path)
    except SystemExit:
        if kind == (8, 6, 0):
            raise ContractViolation("refused an 8-bit RGBA image") from None
        return
    if kind != (8, 6, 0):
        raise ContractViolation(f"accepted depth, color, interlace {kind}")
    expected = [pixels[y * width * 4 + 3:(y + 1) * width * 4:4] for y in range(height)]
    if rows != expected:
        raise ContractViolation(f"{width}x{height}: decoded {rows}, expected {expected}")


if __name__ == "__main__":
    fuzz(test_one_input)
