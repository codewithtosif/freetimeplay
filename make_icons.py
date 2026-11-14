import zlib, struct, os, sys
RES = sys.argv[1] if len(sys.argv) > 1 else "android/app/src/main/res"
BG = (255, 122, 69)

def shape(px, py):
    ax, ay, bx, by, cx, cy = 190, 150, 190, 362, 380, 256
    def e(x1, y1, x2, y2): return (px - x1) * (y2 - y1) - (py - y1) * (x2 - x1)
    d1, d2, d3 = e(ax, ay, bx, by), e(bx, by, cx, cy), e(cx, cy, ax, ay)
    inside = (d1 >= 0 and d2 >= 0 and d3 >= 0) or (d1 <= 0 and d2 <= 0 and d3 <= 0)
    r2 = (px - 256) ** 2 + (py - 256) ** 2
    return inside or (136 ** 2 <= r2 <= 150 ** 2)

def png(n, kind):
    S = n / 512.0
    rows = []
    for y in range(n):
        row = bytearray([0])
        for x in range(n):
            r = g = b = a = 0
            for sx in (0.25, 0.75):
                for sy in (0.25, 0.75):
                    px = (x + sx) / S; py = (y + sy) / S
                    if kind == "round" and (px - 256) ** 2 + (py - 256) ** 2 > 256 ** 2:
                        continue
                    if shape(px, py):
                        c = (255, 255, 255)
                    elif kind == "fg":
                        continue
                    else:
                        t = (px + py) / 1024.0
                        c = (255, int(122 + 60 * t), int(69 + 120 * t))
                    r += c[0]; g += c[1]; b += c[2]; a += 255
            if a:
                n4 = a // 255
                row += bytes((r // n4, g // n4, b // n4, a // 4))
            else:
                row += bytes((0, 0, 0, 0))
        rows.append(bytes(row))
    raw = b"".join(rows)
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
            + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))

legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for d, s in legacy.items():
    p = os.path.join(RES, "mipmap-" + d); os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "ic_launcher.png"), "wb").write(png(s, "bg"))
    open(os.path.join(p, "ic_launcher_round.png"), "wb").write(png(s, "round"))
    open(os.path.join(p, "ftp_fg.png"), "wb").write(png(s * 9 // 4, "fg"))

os.makedirs(os.path.join(RES, "mipmap-anydpi-v26"), exist_ok=True)
xml = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n<background android:drawable="@color/ftp_icon_bg"/>\n<foreground android:drawable="@mipmap/ftp_fg"/>\n</adaptive-icon>\n'
for nm in ("ic_launcher.xml", "ic_launcher_round.xml"):
    open(os.path.join(RES, "mipmap-anydpi-v26", nm), "w").write(xml)
os.makedirs(os.path.join(RES, "values"), exist_ok=True)
open(os.path.join(RES, "values", "ftp_icon_colors.xml"), "w").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n<color name="ftp_icon_bg">#FF7A45</color>\n</resources>\n')
print("icons done")
