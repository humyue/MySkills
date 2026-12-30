"""将按 r{row}_c{col}.svg 命名的 SVG 帧目录，2x 超采样合成为标准 Codex Pet 透明 WebP 精灵表。

用法示例：
  uv run python render_svg_grid.py --frames-dir tmp/frames --out dist/my-pet/spritesheet.webp --version 2
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path

import resvg_py
from PIL import Image

CELL_W = 192
CELL_H = 208
COLS = 8


def render_svg_file(svg_path: Path, supersample: int) -> Image.Image:
    svg_text = svg_path.read_text(encoding="utf-8")
    png_bytes = resvg_py.svg_to_bytes(
        svg_string=svg_text,
        width=CELL_W * supersample,
        height=CELL_H * supersample,
    )
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    if supersample != 1:
        img = img.resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
    return img


def main() -> None:
    parser = argparse.ArgumentParser(description="批量渲染 SVG 帧并合成为 Codex Pet spritesheet.webp")
    parser.add_argument("--frames-dir", required=True, help="包含 r{row}_c{col}.svg 的目录")
    parser.add_argument("--out", required=True, help="输出 spritesheet.webp 路径")
    parser.add_argument("--version", type=int, choices=[1, 2], default=2, help="规格版本：1 (8x9) 或 2 (8x11)")
    parser.add_argument("--supersample", type=int, default=2, help="超采样倍率，默认 2")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    rows = 11 if args.version == 2 else 9
    atlas_w = CELL_W * COLS
    atlas_h = CELL_H * rows

    missing: list[str] = []
    for r in range(rows):
        for c in range(COLS):
            f = frames_dir / f"r{r}_c{c}.svg"
            if not f.is_file():
                missing.append(f.name)
    if missing:
        preview = ", ".join(missing[:10])
        raise FileNotFoundError(f"缺少 {len(missing)} 个 SVG 帧文件（示例：{preview}）")

    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    total = rows * COLS
    print(f"开始渲染 {total} 帧 SVG（V{args.version}, {args.supersample}x 超采样）...")
    for r in range(rows):
        for c in range(COLS):
            cell = render_svg_file(frames_dir / f"r{r}_c{c}.svg", args.supersample)
            atlas.paste(cell, (c * CELL_W, r * CELL_H), cell)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(out_path, format="WEBP", lossless=True, quality=100, method=6)
    print(f"合成完成：{out_path}（{atlas.size[0]}x{atlas.size[1]}, {out_path.stat().st_size / 1024:.1f} KB）")


if __name__ == "__main__":
    main()
