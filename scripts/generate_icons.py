import os, struct, zlib, math

def make_png(w, h, rgba_fn):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            r, g, b, a = rgba_fn(x, y, w, h)
            raw.extend((r, g, b, a))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")

def icon_pixel(x, y, w, h):
    cx, cy = w / 2, h / 2
    dx, dy = x - cx, y - cy
    r = math.hypot(dx, dy)
    max_r = w * 0.48
    if r > max_r:
        return (15, 23, 42, 0)
    if abs(r - max_r * 0.90) < w * 0.03:
        return (245, 158, 11, 255)
    diamond = abs(dx) + abs(dy)
    if abs(diamond - max_r * 0.72) < w * 0.022:
        return (251, 191, 36, 255)
    if r < w * 0.07:
        return (245, 158, 11, 255)
    return (15, 23, 42, 255)

os.makedirs("assets", exist_ok=True)
with open("assets/icon-512.png", "wb") as f:
    f.write(make_png(256, 256, icon_pixel))
