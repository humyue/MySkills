---
name: codex-pet-creator
description: >-
  End-to-end workflow for designing, previewing, and packaging custom Codex Pets
  (.codex-pets) using a pure programmatic SVG pipeline. Use when the user wants
  to create, design, customize, or package a Codex desktop pet (V1 or V2), even
  starting from a vague idea. Guides requirement discovery in plain language,
  presents 3 switchable HTML concept samples for visual selection before full
  animation production, validates and packages the .codex-pets archive, and
  delivers an interactive animation preview page.
---

# Codex Pet Creator（纯 SVG 程序化定制与交付技能）

本技能用于从零到一帮用户设计、制作、质检并打包符合标准规范的 **Codex 宠物（`.codex-pets` 包）**。全程采用**纯 SVG 程序化矢量绘制路线**，确保零配额风险、88 帧 100% 跨帧一致、天然透明底，并具备极高的迭代与微调效率。

> **核心原则**：
> 1. **拒绝过拟合**：严禁把所有用户都引导向同一种动物、轮廓或配色；必须基于用户自己的想法定制原创形象。
> 2. **说人话、以图选风格**：不向非设计背景用户抛专业美术术语（如“2.5D 径向渐变拟物”“粗描边矢量”），改用情绪氛围与日常质感比喻，并通过**3 方案左右切换 HTML 对比页**让用户肉眼挑选。
> 3. **先选型、再量产**：必须先交付 3 个差异化概念样例让用户拍板，确认后再生成全套 72/88 帧。

---

## 必备参考与工具

按当前所处阶段**按需读取**参考文档与调用脚本（相对路径基于本技能目录）：

* 技术硬性规范：[references/codex-pet-spec.md](./references/codex-pet-spec.md)（V1/V2 尺寸、Row 0–10 语义、16 方向角度公式、`pet.json` 字段与安装路径）
* 引导与 SVG 创作准则：[references/svg-craft-guide.md](./references/svg-craft-guide.md)（模糊需求引导、说人话风格转译、3 方案差异化构思、美术细节与防裁切避坑）
* 3 方案对比页生成器：[scripts/build_concepts.py](./scripts/build_concepts.py)（基于 [resources/concepts_template.html](./resources/concepts_template.html)）
* SVG 精灵表合成器：[scripts/render_svg_grid.py](./scripts/render_svg_grid.py)（2x 超采样无损光栅化为透明 `spritesheet.webp`）
* 校验、质检、打包与预览页生成器：[scripts/package_pet.py](./scripts/package_pet.py)（基于 [resources/preview_template.html](./resources/preview_template.html)）

---

## 六步自适应工作流

### 第 1 步：需求探索与边界对齐（说人话）
先判断用户想法的清晰度：
* **若用户想法模糊**（例如“帮我做一个桌宠”“先帮我思考有哪些选择”）：
  * 读取 [references/svg-craft-guide.md](./references/svg-craft-guide.md) 中的引导框架。
  * 从**“想养什么/什么主题”**和**“想要什么陪伴感觉”**（如软萌治愈、搞怪反差萌、极客科技感、低调耐看）切入，给出多样化启发方向，**避免抛出一堆专业画风名词**。
* **若用户已指定具体对象或氛围**：直接提炼关键元素（外形特征、主色印象、性格反差点）。
* **规格确认**：默认推荐最新 **V2 规格**（9 种状态动作 + 16 方向 360° 鼠标视线追踪）；若用户只需要轻量化基础动画则选 V1。
* **透明说明纯 SVG 边界**：如果用户明确点名“写实 3D 粘土/照片级写实/油画厚涂”，主动说明纯 SVG 的表现边界，并建议将其转译为 SVG 最出彩的视觉质感（如“像会发光的 Q 弹果冻/小夜灯”或“像精致手账贴纸/表情包”），经用户同意后再继续。

### 第 2 步：制作 3 个差异化概念样例（左右切换 HTML 对比页）
在写全套 72/88 帧动画之前，**必须先做 3 个有明显区分度的概念样例**供用户直观挑选：
1. 围绕用户的需求，设计 3 套真正不同的视觉方案（例如方案 A 偏“软萌手账贴纸感”、方案 B 偏“Q 弹果冻微光感”、方案 C 偏“极客小挂件/复古电子宠物感”，或在轮廓、配色、标志性小配饰上拉开明显差距）。
2. 为每个方案生成 1 张独立、精致的 `192×208` 透明主视觉 SVG（可带轻微 CSS 悬浮呼吸感），并整理每个方案的大白话标签、色卡（3–4 个核心色值）以及规划的特色状态动作亮点（例如干活、审查、报错时会做什么）。
3. 准备一个 `concepts.json` 清单，调用 [scripts/build_concepts.py](./scripts/build_concepts.py) 生成单页可左右切换的 `concepts_compare.html`。
4. 把 `concepts_compare.html` 路径提供给用户，同时用简短文字概述 3 个方案的区别，**停下来等待用户选择**（支持直接选某一个，或提出融合微调意见，如“方案 B 的造型 + 方案 A 的配色”）。

### 第 3 步：定稿角色与状态动作分镜
用户拍板后，读取 [references/codex-pet-spec.md](./references/codex-pet-spec.md)，快速敲定（若用户已有明确偏好可直接执行，无需过度追问）：
* 宠物英文 ID（小写连字符，如 `mint-slime`）、展示名称、简短描述；
* 9 种核心动作状态（Row 0–8）的趣味演绎与 V2 的 16 方向追踪（Row 9–10）联动细节（瞳孔偏移 + 面部视差 + 头饰/身体微倾）。

### 第 4 步：全帧 SVG 程序化生成与合成
1. 在项目目录中使用 `uv` 管理 Python 依赖（遵循用户环境规范：如 `uv init --bare --vcs none` 与 `uv add pillow resvg-py`）。
2. 编写该宠物专属的 SVG 帧生成脚本，将全部 72 帧（V1）或 88 帧（V2）以 `r{row}_c{col}.svg` 命名输出到临时目录 `tmp/frames/`：
   * 严格遵守 [references/svg-craft-guide.md](./references/svg-craft-guide.md) 中的美术与工程准则（纯矢量路径画符号零字体依赖、安全边距防裁切、深浅背景双适配描边、正弦无缝循环、`running-left` 与 `running-right` 镜像对称）。
3. 调用 [scripts/render_svg_grid.py](./scripts/render_svg_grid.py) 将 `tmp/frames/` 2x 超采样光栅化并合成为标准无损透明 `spritesheet.webp`。

### 第 5 步：强制目视质检门禁（不可跳过）
1. 调用 [scripts/package_pet.py](./scripts/package_pet.py) 执行硬性规范校验，并在 `tmp/` 下生成 `qa_contact_sheet.png`（全帧总览）与 `qa_highlights.png`（深/浅双底核心状态特写）。
2. **必须用图像读取工具亲自查看质检图**，逐项核对：
   * 跳跃最高点、头顶配饰、思考气泡、放大镜等是否贴边或被 `192×208` 单元格裁剪；
   * 道具（眼镜、放大镜、键盘、气泡等）与五官/天线有无意外重叠遮挡；
   * 深色与浅色背景下轮廓是否清晰、无残影杂点；
   * V2 的 Row 9–10 视线方向是否从 12 点钟（0°）顺时针平滑旋转一圈。
3. 若发现任何瑕疵，立即微调生成脚本重新渲染并再次目视复查，直到完全达标。

### 第 6 步：标准打包与交互式预览交付
质检通过后，确认最终交付产物齐全并清晰呈现给用户：
* **`.codex-pets` 交付包**：`dist/<pet-id>.codex-pets`（ZIP 根目录直接包含 `pet.json` 和 `spritesheet.webp`，无多余嵌套目录）
* **已解压宠物目录**：`dist/<pet-id>/`（含 `pet.json` 与 `spritesheet.webp`，可直接复制到本地 Codex pets 目录）
* **特色交互式预览页**：`dist/preview.html`（支持全部状态动画播放、深浅背景切换、FPS 调速、网格边界调试，V2 自动启用 360° 鼠标视线追踪）
* 附上简洁的本地安装指引，并按需提醒用户清理 `tmp/` 中间文件。
