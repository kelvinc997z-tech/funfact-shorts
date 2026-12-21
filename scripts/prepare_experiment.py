"""Apply the assigned opener to the already-selected episode."""
import json
import sys
from pathlib import Path

from build_experiment import DATA

channel, day, source, target = sys.argv[1:]
plan = json.loads(DATA.read_text())
assignment = next((row for row in plan["rows"] if (row["channel"], row["day"]) == (channel, day)), None)
if not assignment:
    sys.exit(0)
source, target = Path(source), Path(target)
script = json.loads(source.read_text(encoding="utf-8"))
if script.get("publish_at") and not script["publish_at"].startswith(day + "T"):
    sys.exit(0)
options = json.loads(Path(__file__).with_name("experiment_hooks.json").read_text())
if script["id"] not in options:
    print(f'::warning::Pembuka uji belum tersedia untuk {script["id"]}.')
    sys.exit(0)
variant = assignment["variant"]
say, shot = options[script["id"]]["AB".index(variant)]
opener = script["segments"][0]
opener.update(say=say, show=say, shots=[shot] + opener.get("shots", [])[1:])
# The opening line and first shot are the changes; the rest of the episode stays intact.
target.write_text(json.dumps(script, ensure_ascii=False), encoding="utf-8")
print(f"{plan['id']}:{variant}")
