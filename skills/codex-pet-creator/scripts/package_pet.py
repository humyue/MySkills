"""Codex Pet 规范校验、深浅背景质检图生成、.codex-pets 打包与交互式预览页生成器。

用法示例：
  uv run python package_pet.py \
    --spritesheet dist/my-pet/spritesheet.webp \
    --id my-pet \
    --name "我的宠物" \
    --desc "软萌陪伴写代码的小宠物" \
    --version 2 \
    --dist-dir dist \
    --qa-dir tmp
"""

from __future__ import annotations

import argparse
import html
import io
import json
import re
import shutil
import zipfile
from pathlib import Path

from PIL import Image

CELL_W = 192
CELL_H = 208
COLS = 8
SKILL_ROOT = Path(__file__).resolve().parent.parent
PREVIEW_TEMPLATE = SKILL_ROOT / "resources" / "preview_template.html"


def validate_spritesheet(atlas: Image.Image, version: int) -> list[str]:
    """校验精灵图是否严格符合 V1/V2 规范，返回告警信息列表。"""
    rows = 11 if version == 2 else 9
    expected_size = (CELL_W * COLS, CELL_H * rows)

    if atlas.mode != "RGBA":
        raise ValueError(f"精灵图必须为 RGBA 透明通道模式，当前为：{atlas.mode}")
    if atlas.size != expected_size:
        raise ValueError(f"V{version} 精灵图尺寸必须为 {expected_size}，当前为：{atlas.size}")

    warnings: list[str] = []
    empty_cells: list[str] = []
    clipped_cells: list[str] = []

    for r in range(rows):
        for c in range(COLS):
            cell = atlas.crop((c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H))
            alpha = cell.getchannel("A")
            bbox = alpha.getbbox()
            if bbox is None:
                empty_cells.append(f"r{r}_c{c}")
                continue
            left, top, right, bottom = bbox
            if left == 0 or top == 0 or right == CELL_W or bottom == CELL_H:
                clipped_cells.append(f"r{r}_c{c}")

    if empty_cells:
        raise ValueError(f"检测到 {len(empty_cells)} 个空白帧：{', '.join(empty_cells[:8])}")
    if clipped_cells:
        warnings.append(
            f"检测到 {len(clipped_cells)} 帧存在像素贴边（可能被单元格裁切）：{', '.join(clipped_cells[:10])}"
        )
    return warnings


def build_qa_images(atlas: Image.Image, version: int, qa_dir: Path) -> tuple[Path, Path]:
    """生成全帧总览图（深底）与核心状态深浅双底特写质检图。"""
    qa_dir.mkdir(parents=True, exist_ok=True)
    rows = 11 if version == 2 else 9

    # 1. 全帧总览图（深色背景）
    contact = Image.new("RGBA", atlas.size, (20, 28, 46, 255))
    contact.alpha_composite(atlas)
    contact_path = qa_dir / "qa_contact_sheet.png"
    contact.save(contact_path, format="PNG")

    # 2. 核心状态特写（上排深色背景 4 帧 + 中排深色背景 4 帧 + 下排浅色背景 4 帧对比）
    picks_dark = [
        (0, 0), (1, 2), (3, 3), (4, 3),
        (5, 2), (6, 2), (7, 2), (8, 2),
    ]
    picks_light = [(0, 0), (4, 3), (5, 2), (8, 2)]

    hl = Image.new("RGBA", (CELL_W * 4, CELL_H * 3), (24, 34, 54, 255))
    light_strip = Image.new("RGBA", (CELL_W * 4, CELL_H), (241, 245, 249, 255))
    hl.paste(light_strip, (0, CELL_H * 2))

    for idx, (r, c) in enumerate(picks_dark):
        if r >= rows:
            continue
        crop = atlas.crop((c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H))
        hl.alpha_composite(crop, ((idx % 4) * CELL_W, (idx // 4) * CELL_H))

    for idx, (r, c) in enumerate(picks_light):
        if r >= rows:
            continue
        crop = atlas.crop((c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H))
        hl.alpha_composite(crop, (idx * CELL_W, CELL_H * 2))

    hl_path = qa_dir / "qa_highlights.png"
    hl.save(hl_path, format="PNG")
    return contact_path, hl_path


def write_preview_html(
    out_path: Path,
    display_name: str,
    pet_id: str,
    version: int,
) -> None:
    subtitle = (
        "Codex Pets V2 规范预览（1536×2288 · 8×11 网格 · 9 种状态 + 16 方向 360° 视线追踪）"
        if version == 2
        else "Codex Pets V1 规范预览（1536×1872 · 8×9 网格 · 9 种核心动作状态）"
    )
    tpl = PREVIEW_TEMPLATE.read_text(encoding="utf-8")
    rendered = (
        tpl.replace("{{DISPLAY_NAME}}", html.escape(display_name))
        .replace("{{SUBTITLE}}", html.escape(subtitle))
        .replace("{{SPRITE_VERSION}}", str(version))
        .replace("{{SPRITESHEET_REL_PATH}}", f"{pet_id}/spritesheet.webp")
    )
    out_path.write_text(rendered, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="校验并打包 Codex Pet (.codex-pets) 与交互式预览页")
    parser.add_argument("--spritesheet", required=True, help="输入 spritesheet.webp 路径")
    parser.add_argument("--id", required=True, dest="pet_id", help="宠物唯一 ID（小写字母/数字/连字符）")
    parser.add_argument("--name", required=True, help="宠物展示名称")
    parser.add_argument("--desc", required=True, help="宠物简短描述")
    parser.add_argument("--version", type=int, choices=[1, 2], default=2, help="规格版本：1 或 2")
    parser.add_argument("--dist-dir", default="dist", help="交付输出目录，默认 dist")
    parser.add_argument("--qa-dir", default="tmp", help="质检图片输出目录，默认 tmp")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,48}", args.pet_id):
        raise ValueError(f"pet id '{args.pet_id}' 不规范，仅允许小写字母、数字和连字符")

    src_sheet = Path(args.spritesheet).resolve()
    atlas = Image.open(src_sheet).convert("RGBA")
    warnings = validate_spritesheet(atlas, args.version)

    dist_dir = Path(args.dist_dir).resolve()
    pet_dir = dist_dir / args.pet_id
    pet_dir.mkdir(parents=True, exist_ok=True)

    dst_sheet = pet_dir / "spritesheet.webp"
    if src_sheet != dst_sheet:
        shutil.copy2(src_sheet, dst_sheet)

    # 写入 pet.json
    manifest = {
        "id": args.pet_id,
        "displayName": args.name,
        "description": args.desc,
        "spriteVersionNumber": args.version,
        "spritesheetPath": "spritesheet.webp",
    }
    pet_json_path = pet_dir / "pet.json"
    pet_json_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 打包 .codex-pets（根目录严格平铺 pet.json 与 spritesheet.webp）
    pkg_path = dist_dir / f"{args.pet_id}.codex-pets"
    with zipfile.ZipFile(pkg_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(pet_json_path, arcname="pet.json")
        zf.write(dst_sheet, arcname="spritesheet.webp")

    # 二次读回验证压缩包完整性
    with zipfile.ZipFile(pkg_path, "r") as zf:
        entries = sorted(zf.namelist())
        if entries != ["pet.json", "spritesheet.webp"]:
            raise RuntimeError(f"压缩包根目录结构异常：{entries}")
        parsed = json.loads(zf.read("pet.json").decode("utf-8"))
        im_check = Image.open(io.BytesIO(zf.read("spritesheet.webp")))
        assert parsed["id"] == args.pet_id
        assert im_check.size == atlas.size

    # 生成质检图与最终交互式预览页
    contact_path, hl_path = build_qa_images(atlas, args.version, Path(args.qa_dir).resolve())
    preview_path = dist_dir / "preview.html"
    write_preview_html(preview_path, args.name, args.pet_id, args.version)

    print("校验与打包通过！")
    print(f"  交付包：{pkg_path} ({pkg_path.stat().st_size / 1024:.1f} KB)")
    print(f"  解压目录：{pet_dir}")
    print(f"  预览页：{preview_path}")
    print(f"  质检总览：{contact_path}")
    print(f"  质检特写：{hl_path}")
    for w in warnings:
        print(f"  [警告] {w}")


if __name__ == "__main__":
    main()
