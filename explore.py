import csv
from collections import Counter
from pathlib import Path
from statistics import median

latest = sorted(Path("data").glob("*.csv"))[-1]
with latest.open(encoding="utf-8-sig", newline="") as file:
    videos = list(csv.DictReader(file))

print(f"File: {latest.name}, videos: {len(videos)}")

tags = Counter(tag for v in videos for tag in v["tags"].split())
print("\nTop 20 tags:")
for tag, count in tags.most_common(20):
    print(f"  {tag}: {count}")

lengths = [int(v["lengthSeconds"]) for v in videos if v.get("lengthSeconds")]
if lengths:
    print(f"\nMedian length: {median(lengths) / 60:.1f} minutes")

print(f"Median views: {median(int(v['viewCounter']) for v in videos)}")

hours = Counter(v["startTime"][11:13] for v in videos)
print("\nBusiest upload hours (Japan time):")
for hour, count in hours.most_common(5):
    print(f"  {hour}:00 - {count} videos")

print("\nMost viewed:")
for v in sorted(videos, key=lambda v: int(v["viewCounter"]), reverse=True)[:5]:
    print(f"  {v['viewCounter']}  {v['title']}")

print("\nOfficial (dアニメストア) vs everything else:")
official = [v for v in videos if "dアニメストア" in v["tags"].split()]
others = [v for v in videos if "dアニメストア" not in v["tags"].split()]

for name, group in [("Official", official), ("Others", others)]:
    views = median(int(v["viewCounter"]) for v in group)
    minutes = median(int(v["lengthSeconds"]) for v in group) / 60
    print(f"  {name}: {len(group)} videos, {views} median views, {minutes:.1f} min")