"""Build the standalone static page from any working directory, always as UTF-8."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    text = (ROOT / 'template.html').read_text(encoding='utf-8')
    for marker, path in [('/*SIM*/', 'sim.js'),
                         ('/*AGENTS*/', 'agents/recorded/narratives.json'),
                         ('/*CLAUSES*/', 'agents/luez_clauses.json')]:
        if text.count(marker) != 1:
            raise ValueError(f'Expected exactly one {marker} marker')
        source = (ROOT / path).read_text(encoding='utf-8')
        if path.endswith('.json'):
            source = json.dumps(json.loads(source)).replace('<', '\\u003c')
        text = text.replace(marker, source)
    (ROOT / 'index.html').write_text(text, encoding='utf-8', newline='\n')
    print(f'Built index.html ({len(text.encode("utf-8"))} bytes)')


if __name__ == '__main__':
    build()
