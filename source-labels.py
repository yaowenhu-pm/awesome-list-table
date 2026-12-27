"""Build per-link provenance from a local copy of the upstream Awesome snapshot."""
from pathlib import Path
import json
import sys

root = Path(__file__).parent
source = Path(sys.argv[1]).read_text(encoding="utf8").splitlines()
rows = json.JSONDecoder().raw_decode((root / "data.js").read_text(encoding="utf8").split("=", 1)[1].strip())[0]
labels = {}
for row in rows:
    url = row["u"]
    if url in labels:
        raise SystemExit(f"Duplicate URL: {url}")
    marker = "](" + url + ")"
    matches = [line.strip().split(marker, 1)[1].strip() for line in source if marker in line]
    label = "待核"
    if len(matches) == 1:
        if matches[0].startswith("- ") and matches[0][2:].strip():
            label = "据简介改写"
        elif not matches[0]:
            label = "按名称推断"
    labels[url] = label
output = "const SOURCE_LABELS = " + json.dumps(labels, ensure_ascii=False, indent=2) + ";\n"
(root / "source-labels.js").write_text(output, encoding="utf8")
print({key: list(labels.values()).count(key) for key in set(labels.values())})
