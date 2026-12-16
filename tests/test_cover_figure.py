"""make_cover.py --figure：没接网站时只写素材（figure.svg + cover.md），不调网站。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    ("arch-concept-doc", "cover-example", []),
    ("arch-concept-doc", "cover-example-stairs", []),
    ("chip-product-doc", "cover-example", ["series: 芯里有数", "cover_no: Ep001"]),
    ("chip-product-doc", "cover-example-blocks", ["cover_no: Ep003"]),
]


def run_case(tmp_path, skill, example, expect):
    skill_dir = ROOT / "skills" / skill
    out = tmp_path / f"{skill}-{example}"
    env = {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin"}   # 空 HOME：没记过网站路径
    r = subprocess.run([sys.executable, str(skill_dir / "scripts" / "make_cover.py"),
                        str(skill_dir / "assets" / example / "cover.json"), str(out), "--figure"],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    assert "没接网站" in r.stdout
    svg = (out / "figure.svg").read_text(encoding="utf-8")
    assert svg.startswith("<svg") and "<text" in svg
    md = (out / "cover.md").read_text(encoding="utf-8")
    assert "cover_figure: ./figure.svg" in md and "section: silicon" in md
    for line in expect:
        assert line in md
    assert not (out / "cover.html").exists()


def test_figure_mode_writes_material_only(tmp_path):
    for skill, example, expect in CASES:
        run_case(tmp_path, skill, example, expect)
