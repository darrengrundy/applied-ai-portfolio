"""Build the 3D demo page from the same recorded day as the original demo.

  python src/build_demo_3d.py                      # reuse the data embedded in demo/index.html
  python src/build_demo_3d.py --from demo/index.html --out demo/v2-3d/index.html

The 3D page replays exactly the data in the page built by build_demo.py (no new agent run):
it copies that page's embedded data and description into src/demo_template_3d.html."""
import argparse
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", default=str(PROJECT / "demo" / "index.html"))
    ap.add_argument("--template", default=str(PROJECT / "src" / "demo_template_3d.html"))
    ap.add_argument("--out", default=str(PROJECT / "demo" / "v2-3d" / "index.html"))
    ap.add_argument("--og-url", default="https://demos.mylaneai.com.au/wheres-my-stuff/")
    ap.add_argument("--og-image", default="https://demos.mylaneai.com.au/wheres-my-stuff/preview.png")
    a = ap.parse_args()
    src = Path(a.src).read_text(encoding="utf-8")
    blob = re.search(r'<script id="day-data"[^>]*>([^<]+)</script>', src).group(1)
    meta = lambda name: re.search(rf'<meta (?:name|property)="{name}" content="([^"]*)"', src).group(1)
    html = (Path(a.template).read_text(encoding="utf-8").replace("__DESC__", meta("description"))
            .replace("__OGIMAGE__", a.og_image or meta("og:image")).replace("__OGURL__", a.og_url or meta("og:url"))
            .replace("__DATA__", blob))
    html = '<!DOCTYPE html>\n<html lang="en-AU">\n<head>\n<meta charset="utf-8">\n' \
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + \
           html.replace("<style>", "<style>\nbody{margin:0}", 1).replace("</style>", "</style>\n</head>\n<body>", 1) + \
           "\n</body>\n</html>\n"
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out} written: {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
