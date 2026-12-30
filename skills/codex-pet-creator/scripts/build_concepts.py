"""生成 3 方案左右切换 HTML 对比展示页。

用法示例：
  uv run python build_concepts.py --manifest tmp/concepts.json --out tmp/concepts_compare.html

concepts.json 格式示例：
{
  "title": "桌面小宠物 · 3 方案视觉对比",
  "concepts": [
    {
      "name": "软萌手账贴纸风",
      "vibe": "像微信表情包 · 轮廓清晰",
      "description": "圆润粗描边搭配柔和马卡龙配色，在深浅桌面都很耐看。",
      "palette": ["#FFF6E5", "#FFB86C", "#4A3228"],
      "highlights": ["报错时头顶冒出小乌云", "干活时抱着小键盘敲不停"],
      "svg_path": "concept_a.svg"
    }
  ]
}
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "resources" / "concepts_template.html"


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 3 方案左右切换 HTML 对比页")
    parser.add_argument("--manifest", required=True, help="方案清单 JSON 文件路径")
    parser.add_argument("--out", required=True, help="输出的 HTML 文件路径")
    parser.add_argument("--title", default=None, help="可选，覆盖页面主标题")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    base_dir = manifest_path.parent
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    page_title = args.title or data.get("title") or "Codex 宠物 · 3 方案视觉对比"
    raw_concepts = data.get("concepts", [])
    if not raw_concepts:
        raise ValueError("manifest 中未找到任何 concepts 条目")

    concepts = []
    for idx, item in enumerate(raw_concepts, start=1):
        svg_text = item.get("svg")
        if not svg_text:
            svg_rel = item.get("svg_path")
            if not svg_rel:
                raise ValueError(f"第 {idx} 个方案缺少 svg 或 svg_path 字段")
            svg_file = Path(svg_rel)
            if not svg_file.is_absolute():
                svg_file = base_dir / svg_file
            svg_text = svg_file.read_text(encoding="utf-8")

        concepts.append(
            {
                "name": item.get("name", f"方案 {idx}"),
                "vibe": item.get("vibe", "视觉方案"),
                "description": item.get("description", ""),
                "palette": item.get("palette", []),
                "highlights": item.get("highlights", []),
                "svg": svg_text,
            }
        )

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    # 防止 JSON 内的 </script> 意外闭合标签
    safe_json = json.dumps(concepts, ensure_ascii=False).replace("</", "<\\/")

    rendered = (
        template.replace("{{PAGE_TITLE}}", html.escape(page_title))
        .replace("{{CONCEPTS_JSON}}", safe_json)
    )

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"已生成 3 方案对比页（共 {len(concepts)} 个方案）：{out_path}")


if __name__ == "__main__":
    main()
