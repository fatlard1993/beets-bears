#!/usr/bin/env python3
"""Generate Beets Bears' mod menu icon: a brown bear's head, ears and all, and the beetroot that
wins it over.

The head is cut from the mod's own brown bear texture, found through the model that lays it out:
the front of the head, the muzzle standing out of it and the two round ears over it. The old icon
left the ears off, and without them the face was a brown square at listing size. On forest green,
with the beetroot held out at its jaw.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow, the same script
generated art approach as the rest of the suite. Deterministic: re-running produces identical
bytes. Source pixels are scaled nearest neighbour, never smoothed.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""


import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    key = trns and (trns[0] << 8 | trns[1]) == value
                    row.append((v, v, v, 0 if key else 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                rgb = bytes(out[i:i + 3])
                key = trns and bytes(trns[1::2]) == rgb
                row.append((out[i], out[i + 1], out[i + 2], 0 if key else 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                # A grey image's tRNS names one grey level that is clear: iron_ingot.png uses it.
                key = trns and trns[1] == out[i]
                row.append((out[i], out[i], out[i], 0 if key else 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]

def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])



def here(path):
    """A texture this mod ships, read from the repo rather than the jar."""
    with open(os.path.join(HERE, path), "rb") as f:
        return decode_png(f.read())


def paste(canvas, sprite, left, top):
    """Lay sprite over canvas, skipping its clear pixels and anything off the edge."""
    for y, row in enumerate(sprite):
        for x, px in enumerate(row):
            if px[3] > 0 and 0 <= top + y < len(canvas) and 0 <= left + x < len(canvas[0]):
                canvas[top + y][left + x] = px


def tint(pixels, colour):
    """Biome tint, the way the game applies it: multiply the grey texture by the colour."""
    return [[(px[0] * colour[0] // 255, px[1] * colour[1] // 255, px[2] * colour[2] // 255, px[3])
             for px in row] for row in pixels]


def fill(colour, width, height):
    return [[colour] * width for _ in range(height)]


import json

OUT = os.path.join(HERE, "src/main/resources/assets/beets-bears-justfatlard/icon.png")
TEXTURE = "src/main/resources/assets/beets-bears-justfatlard/textures/entity/brown_bear.png"
MODEL = "src/main/resources/assets/beets-bears-justfatlard/pandorical/entity_models/brown_bear.json"

FOREST = (46, 78, 42, 255)


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]


def front(cube):
    """A cube's front face on the sheet, as left, top, width, height: the game's box layout puts it
    one depth in from the cube's corner on both axes."""
    u, v = cube["uv"]
    w, h, d = (int(n) for n in cube["size"])
    return u + d, v + d, w, h


def head():
    """The bear's head as it is seen from the front, on a grid of half pixels because the muzzle
    and ears sit half a pixel off the head's: ears first, then the head over where they meet it,
    then the muzzle. Every cube is read from the model, so this follows wherever
    generate_textures.py puts the head on the sheet."""
    bear = here(TEXTURE)
    with open(os.path.join(HERE, MODEL)) as f:
        cubes = json.load(f)["parts"]["head"]["cubes"]
    skull, muzzle, ears = cubes[0], cubes[1], cubes[2:]
    left = min(c["origin"][0] for c in cubes)
    top = min(c["origin"][1] for c in cubes)
    right = max(c["origin"][0] + c["size"][0] for c in cubes)
    bottom = max(c["origin"][1] + c["size"][1] for c in cubes)
    out = fill(CLEAR, round((right - left) * 2), round((bottom - top) * 2))
    for cube in ears + [skull, muzzle]:
        face = crop(bear, *front(cube))
        if cube.get("mirror"):
            face = [row[::-1] for row in face]
        paste(out, scale(face, 2), round((cube["origin"][0] - left) * 2),
              round((cube["origin"][1] - top) * 2))
    return out


def build_icon():
    icon = fill(FOREST, 128, 128)
    paste(icon, scale(head(), 5), 4, 6)
    paste(icon, scale(vanilla("item/beetroot.png"), 4), 68, 66)
    return icon


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
