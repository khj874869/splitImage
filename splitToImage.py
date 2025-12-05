import subprocess, xml.etree.ElementTree as ET, re, os, math

# ====== 사용자 설정 ======
SRC = r"C:\Users\#.svg"
INKSCAPE = r"C:\Program Files\Inkscape\bin\inkscape.exe"
OUT_DIR = r"C:\Users\S-P-041\Desktop\#.svg"
BASENAME = "page_{r:02d}_{c:02d}.png"

ROWS = 4
COLS = 3

PAGE_DPI = 600
BACKGROUND = "#ffffff"
# ========================

def parse_len_px(s):
    if s is None: return None
    s = str(s).strip()
    m = re.fullmatch(r"([0-9]*\.?[0-9]+)\s*(px|pt|in|cm|mm)?", s)
    if not m: return None
    val = float(m.group(1))
    unit = (m.group(2) or "px").lower()
    if unit == "px": return val
    if unit == "pt": return val * (96/72)
    if unit == "in": return val * 96
    if unit == "cm": return val * 37.7952755906
    if unit == "mm": return val * 3.77952755906
    return None

def get_viewbox(svg_path):
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.get("viewBox")
    if vb:
        x, y, w, h = map(float, re.split(r"[,\s]+", vb.strip()))
        return x, y, w, h
    w = parse_len_px(root.get("width"))
    h = parse_len_px(root.get("height"))
    if w is None or h is None:
        raise RuntimeError("SVG에 viewBox 또는 유효한 width/height가 필요합니다.")
    return 0.0, 0.0, w, h

def export_tile(x0, y0, x1, y1, out_png, export_w, export_h, bg):
    args = [
        INKSCAPE, SRC,
        f"--export-area={x0}:{y0}:{x1}:{y1}",
        "--export-type=png",
        f"--export-width={export_w}",
        f"--export-height={export_h}",
        f"--export-filename={out_png}"
    ]
    if bg:
        args += [f"--export-background={bg}", "--export-background-opacity=1"]
    subprocess.check_call(args)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    ox, oy, ow, oh = get_viewbox(SRC)

    base_tw = ow / COLS
    base_th = oh / ROWS

    total_w_px = round((ow / 96) * PAGE_DPI)
    total_h_px = round((oh / 96) * PAGE_DPI)
    tile_w_px = math.ceil(total_w_px / COLS)
    tile_h_px = math.ceil(total_h_px / ROWS)

    def round4(x): return round(x, 4)

    for r in range(ROWS):
        for c in range(COLS):
            # 마지막 타일은 남은 영역을 포함시켜 누락 방지
            if c == COLS - 1:
                x1 = ox + ow
            else:
                x1 = ox + (c + 1) * base_tw
            if r == ROWS - 1:
                y1 = oy + oh
            else:
                y1 = oy + (r + 1) * base_th

            x0 = ox + c * base_tw
            y0 = oy + r * base_th
            x0, y0, x1, y1 = map(round4, [x0, y0, x1, y1])

            out_png = os.path.join(OUT_DIR, BASENAME.format(r=r, c=c))
            export_tile(x0, y0, x1, y1, out_png, tile_w_px, tile_h_px, BACKGROUND)

    print(f"✅ {ROWS}x{COLS} 정확한 타일로 저장 완료 → {OUT_DIR}")

if __name__ == "__main__":
    main()
