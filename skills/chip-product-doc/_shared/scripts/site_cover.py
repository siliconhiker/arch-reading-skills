#!/usr/bin/env python3
"""接了个人网站时的封面：这里只出素材，封面由网站统一画。

make_cover.py --figure 只画母题 / 芯片示意图（figure.svg），标题这些写进 cover.md，然后调网站的
scripts/covers.py 出三张 PNG：cover-site.png（4:3）、cover-xhs.png（小红书 3:4）、cover-bili.png（只有视频帖才有）。
网站仓库的路径用 --site 给一次就记在 ~/.config/arch-reading-skills/site.json。
没接网站时不用这个文件，make_cover.py 照旧出完整的小红书封面。
"""
import json
import os
import subprocess
import sys
from pathlib import Path

CONFIG = Path(os.path.expanduser("~/.config/arch-reading-skills/site.json"))
RENDERER = Path("scripts") / "covers.py"


def site_root(arg=None):
    """网站仓库根目录：--site 给了就用它并记住；否则读记下的；都没有返回 None。"""
    if arg:
        root = Path(arg).expanduser().resolve()
        if not (root / RENDERER).is_file():
            raise SystemExit(f"{root} 里没有 {RENDERER}：--site 要指到个人网站仓库的根目录")
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps({"site": str(root)}, ensure_ascii=False), encoding="utf-8")
        return root
    try:
        root = Path(json.loads(CONFIG.read_text(encoding="utf-8")).get("site", ""))
    except (OSError, ValueError):
        return None
    return root if str(root) and (root / RENDERER).is_file() else None


def _line(k, v):
    v = str(v).replace("\n", " ").strip()
    return f'{k}: "{v}"' if not v or v[0] in "\"'#[{&*!|>%@`" or ": " in v or v.endswith(":") else f"{k}: {v}"


def write_cover_md(out_dir, fields):
    """封面字段写成 out_dir/cover.md（网站的 covers.py 读它；以后搬上网站时这些字段原样进母稿）。"""
    md = Path(out_dir) / "cover.md"
    md.write_text("---\n" + "\n".join(_line(k, v) for k, v in fields if v) + "\n---\n", encoding="utf-8")
    return md


def render(site, md, out_dir):
    """让网站画封面并截成 PNG。返回小红书那张的路径。"""
    r = subprocess.run([sys.executable, str(Path(site) / RENDERER), str(md), "--out", str(out_dir), "--png"],
                       capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        raise SystemExit(f"网站封面没画出来：{r.stderr.strip() or r.stdout.strip()}")
    xhs = Path(out_dir) / "cover-xhs.png"
    if not xhs.exists():
        raise SystemExit(f"网站封面没截出 PNG（{xhs}）：多半是找不到 Chrome，用 CHROME=/path/to/chrome 指定")
    return xhs
