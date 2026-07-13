from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_len_px(value: str | None) -> float | None:
    if value is None:
        return None
    match = re.fullmatch(r"([0-9]*\.?[0-9]+)\s*(px|pt|in|cm|mm)?", str(value).strip())
    if not match:
        return None
    number = float(match.group(1))
    unit = (match.group(2) or "px").lower()
    factors = {"px": 1.0, "pt": 96 / 72, "in": 96.0, "cm": 96 / 2.54, "mm": 96 / 25.4}
    return number * factors[unit]


def get_viewbox(svg_path: Path) -> tuple[float, float, float, float]:
    root = ET.parse(svg_path).getroot()
    viewbox = root.get("viewBox")
    if viewbox:
        values = [value for value in re.split(r"[,\s]+", viewbox.strip()) if value]
        if len(values) != 4:
            raise ValueError("SVG viewBox must contain exactly four numbers.")
        x, y, width, height = map(float, values)
    else:
        width = parse_len_px(root.get("width"))
        height = parse_len_px(root.get("height"))
        if width is None or height is None:
            raise ValueError("SVG requires a valid viewBox or width/height pair.")
        x, y = 0.0, 0.0
    if width <= 0 or height <= 0:
        raise ValueError("SVG width and height must be positive.")
    return x, y, width, height


def resolve_inkscape(explicit_path: str | None) -> str:
    candidate = explicit_path or shutil.which("inkscape")
    if not candidate or not Path(candidate).is_file():
        raise FileNotFoundError("Inkscape was not found. Pass --inkscape or add it to PATH.")
    return str(Path(candidate).resolve())


def split_svg(
    source: Path,
    output_dir: Path,
    *,
    rows: int,
    columns: int,
    dpi: int,
    background: str | None,
    inkscape: str,
    basename: str = "page_{row:02d}_{column:02d}.png",
) -> list[Path]:
    if not source.is_file() or source.suffix.lower() != ".svg":
        raise FileNotFoundError(f"SVG source was not found: {source}")
    if rows < 1 or columns < 1 or dpi < 1:
        raise ValueError("rows, columns, and dpi must be positive integers.")

    output_dir.mkdir(parents=True, exist_ok=True)
    origin_x, origin_y, width, height = get_viewbox(source)
    tile_width = width / columns
    tile_height = height / rows
    output_width = math.ceil(round((width / 96) * dpi) / columns)
    output_height = math.ceil(round((height / 96) * dpi) / rows)
    outputs: list[Path] = []

    for row in range(rows):
        for column in range(columns):
            x0 = origin_x + column * tile_width
            y0 = origin_y + row * tile_height
            x1 = origin_x + width if column == columns - 1 else origin_x + (column + 1) * tile_width
            y1 = origin_y + height if row == rows - 1 else origin_y + (row + 1) * tile_height
            output = output_dir / basename.format(row=row + 1, column=column + 1)
            command = [
                inkscape,
                str(source),
                f"--export-area={x0:.4f}:{y0:.4f}:{x1:.4f}:{y1:.4f}",
                "--export-type=png",
                f"--export-width={output_width}",
                f"--export-height={output_height}",
                f"--export-filename={output}",
            ]
            if background:
                command.extend([f"--export-background={background}", "--export-background-opacity=1"])
            subprocess.run(command, check=True)
            outputs.append(output)
    return outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Split an SVG into an exact grid of PNG tiles using Inkscape.")
    parser.add_argument("source", type=Path, help="source SVG file")
    parser.add_argument("output_dir", type=Path, help="directory for generated PNG tiles")
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--dpi", type=int, default=600)
    parser.add_argument("--background", default="#ffffff", help="background color; pass an empty string for transparency")
    parser.add_argument("--inkscape", help="path to the Inkscape executable; defaults to PATH lookup")
    parser.add_argument("--basename", default="page_{row:02d}_{column:02d}.png")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    outputs = split_svg(
        args.source.resolve(),
        args.output_dir.resolve(),
        rows=args.rows,
        columns=args.columns,
        dpi=args.dpi,
        background=args.background or None,
        inkscape=resolve_inkscape(args.inkscape),
        basename=args.basename,
    )
    print(f"Created {len(outputs)} tiles in {args.output_dir.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
