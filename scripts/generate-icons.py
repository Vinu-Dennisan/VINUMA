#!/usr/bin/env python3
"""Generate the PNG, ICO and ICNS app icons required by Tauri (stdlib only)."""
from pathlib import Path
import struct
import zlib

OUT = Path("src-tauri/icons")
OUT.mkdir(parents=True, exist_ok=True)

def inside_polygon(x, y, points):
    hit = False
    j = len(points) - 1
    for i, (xi, yi) in enumerate(points):
        xj, yj = points[j]
        if ((yi > y) != (yj > y)) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            hit = not hit
        j = i
    return hit

def make_png(size):
    rows = []
    scale = size / 512
    poly = [(112*scale, 120*scale), (183*scale, 120*scale),
            (256*scale, 292*scale), (329*scale, 120*scale),
            (400*scale, 120*scale), (286*scale, 390*scale),
            (226*scale, 390*scale)]
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            nx, ny = (x-size/2)/(size/2), (y-size/2)/(size/2)
            d = nx*nx + ny*ny
            glow = max(0.0, 1.0-d) * 0.18
            r, g, b = int(8 + 10*glow), int(17 + 38*glow), int(31 + 70*glow)
            if d < 0.55:
                r, g, b = 17, 68, 100
            if inside_polygon(x+0.5, y+0.5, poly):
                r, g, b = 238, 248, 255
            row.extend((r, g, b, 255))
        rows.append(bytes(row))
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    raw = b"".join(rows)
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">2I5B", size, size, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

pngs = {n: make_png(n) for n in (32, 128, 256, 512)}
(OUT / "32x32.png").write_bytes(pngs[32])
(OUT / "128x128.png").write_bytes(pngs[128])
(OUT / "128x128@2x.png").write_bytes(pngs[256])
(OUT / "icon.png").write_bytes(pngs[512])
ico_png = pngs[256]
ico_header = struct.pack("<HHH", 0, 1, 1)
ico_entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(ico_png), 22)
(OUT / "icon.ico").write_bytes(ico_header + ico_entry + ico_png)
chunks = []
for size, kind in ((128, b"ic07"), (256, b"ic08"), (512, b"ic09")):
    data = pngs[size]
    chunks.append(kind + struct.pack(">I", len(data) + 8) + data)
body = b"".join(chunks)
(OUT / "icon.icns").write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)
print("Generated Tauri PNG, ICO and ICNS icons.")
