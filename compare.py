import csv
from datetime import datetime
from pathlib import Path

# The private data repo sits next to this project's folder
DATA = Path(__file__).resolve().parent.parent / "niconico-anime-data" / "data"


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return {row["contentId"]: row for row in csv.DictReader(file)}


files = sorted(DATA.glob("*.csv"))
if len(files) < 2:
    raise SystemExit(f"Need two CSV files in {DATA}")

old, new = load(files[-2]), load(files[-1])


def collected(videos):
    return datetime.fromisoformat(next(iter(videos.values()))["collectedAt"])


hours = (collected(new) - collected(old)).total_seconds() / 3600
print(f"{files[-2].stem} -> {files[-1].stem} ({hours:.1f} hours apart)")

growth = []
for video_id in old.keys() & new.keys():  # videos present on both days
    video = new[video_id]
    gained = int(video["viewCounter"]) - int(old[video_id]["viewCounter"])
    official = video_id.startswith("so")
    growth.append((gained, official, video["title"]))

for name, wanted in [("Channel", True), ("Others", False)]:
    group = [item for item in growth if item[1] == wanted]
    print(f"\n{name}: top 10 of {len(group)} by views gained")
    for gained, _, title in sorted(group, reverse=True)[:10]:
        print(f"  +{gained:,}  {title[:50]}")