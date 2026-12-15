#!/usr/bin/env python3
"""guard_design_system.py — 全站设计系统合规守卫

检查四件事：
1. design-system.css 必须定义 8 个语义令牌与 3 个组件基类；
2. 受控 CSS（design-system + 各子页 *-refine.css）只使用统一断点表
   992 / 768 / 576 / 480；
3. 各子页 *-refine.css 不得写死颜色（一律 var(--xxx)）；
4. 受控 HTML 的 inline style 数量不得超过已登记基线（防止新增行内样式）。

历史 style.css 体量巨大且含十余种历史断点，本次不纳入扫描范围，
避免为"合规"而大规模改动导致线上视觉退化。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "static" / "css"
HTML = ROOT / "static"

TOKENS = [
    "--color-primary", "--color-text-main", "--color-text-muted",
    "--color-bg-page", "--color-bg-card", "--border-radius-card",
    "--border-color-light", "--shadow-card",
]
COMPONENTS = [".ui-card", ".ui-tag", ".ui-accordion"]
ALLOWED_BP = {992, 768, 576, 480}
REFINE_FILES = ["marvel-refine.css", "global-refine.css", "bracelet-refine.css", "screensaver-refine.css", "chinajoy-refine.css", "apple-refine.css"]
# 已登记基线；只增不减视为违规。display:none 属交互状态，保留有正当理由。
INLINE_BASELINE = {"marvel.html": 1, "global.html": 0, "bracelet.html": 5, "screensaver.html": 0, "chinajoy.html": 20, "apple.html": 22}


def strip_comments(s: str) -> str:
    return re.sub(r"/\*.*?\*/", "", s, flags=re.S)


def check():
    errs = []
    ds = CSS / "design-system.css"
    if not ds.exists():
        return ["design-system.css 不存在"]

    raw = ds.read_text(encoding="utf-8")
    text = strip_comments(raw)
    for t in TOKENS:
        if not re.search(re.escape(t) + r"\s*:", text):
            errs.append(f"令牌缺失: {t}")
    for c in COMPONENTS:
        if c + "{" not in text.replace(" ", "") and (c + " {") not in text:
            errs.append(f"组件基类缺失: {c}")

    managed = [ds] + [CSS / f for f in REFINE_FILES if (CSS / f).exists()]
    for p in managed:
        s = strip_comments(p.read_text(encoding="utf-8"))
        # 断点合规
        for m in re.finditer(r"@media[^{]*", s):
            for px in re.findall(r"(\d+)px", m.group(0)):
                if int(px) not in ALLOWED_BP:
                    errs.append(f"{p.name}: 表外断点 {px}px")
        # 子页覆盖层不得写死颜色（design-system 自身变量定义豁免）
        if p.name != "design-system.css":
            for h in re.findall(r"#[0-9A-Fa-f]{3,8}\b", s):
                errs.append(f"{p.name}: 写死颜色 {h}")

    for name, base in INLINE_BASELINE.items():
        p = HTML / name
        if not p.exists():
            continue
        n = len(re.findall(r'\sstyle="[^"]*"', p.read_text(encoding="utf-8")))
        if n > base:
            errs.append(f"{name}: inline style 数量 {n} 超过基线 {base}")

    return errs


if __name__ == "__main__":
    errors = check()
    if errors:
        print("FAIL — 设计系统合规检查未通过：")
        for e in errors[:30]:
            print("  - " + e)
        if len(errors) > 30:
            print(f"  ... 另有 {len(errors)-30} 条")
        sys.exit(1)
    print("PASS — 设计系统合规（令牌/组件/断点/颜色/inline style）")
