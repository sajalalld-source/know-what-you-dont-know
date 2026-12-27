from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "android" / "app" / "src" / "main" / "res"

def write_png(path: Path, size: int, bg=(18, 28, 56), fg=(245, 198, 92)):
    path.parent.mkdir(parents=True, exist_ok=True)
    cx = cy = (size - 1) / 2.0
    r_outer = size * 0.42
    r_inner = size * 0.24
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            if abs(dist - r_outer) < size * 0.035 or dist < r_inner:
                row.extend((*fg, 255))
            else:
                row.extend((*bg, 255))
        rows.append(bytes(row))
    raw = zlib.compress(b"".join(rows), level=9)

    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", crc)

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", raw) + chunk(b"IEND", b"")
    path.write_bytes(png)

def main():
    sizes = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in sizes.items():
        d = RES / folder
        for old in d.glob("ic_launcher*"):
            old.unlink()
        write_png(d / "ic_launcher.png", px)
        write_png(d / "ic_launcher_round.png", px)
        write_png(d / "ic_launcher_foreground.png", px)

if __name__ == "__main__":
    main()
