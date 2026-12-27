import csv
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

URL = "https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search"
FIELDS = ["contentId", "title", "tags", "startTime",
          "viewCounter", "commentCounter", "likeCounter",
          "mylistCounter", "lengthSeconds","lastCommentTime"]

now = datetime.now(timezone(timedelta(hours=9)))  # japan time
since = (now - timedelta(days=30)).isoformat(timespec="seconds")
videos = {}
offset = 0

while True:
    params = {
        "q": "アニメ",
        "targets": "tagsExact",
        "fields": ",".join(FIELDS),
        "filters[startTime][gte]": since,
        "_sort": "-startTime",
        "_offset": offset,
        "_limit": 100,
        "_context": "anime-trend-tracker",
    }
    request = Request(URL + "?" + urlencode(params),
                      headers={"User-Agent": "anime-trend-tracker"})
    with urlopen(request, timeout=30) as response:
        page = json.load(response)["data"]
    if not page:
        break
    for video in page:
        videos[video["contentId"]] = video
    offset += 100
    time.sleep(1) 

Path("data").mkdir(exist_ok=True)
path = Path("data") / f"{now:%Y-%m-%d}.csv"
with path.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=["collectedAt"] + FIELDS)
    writer.writeheader()
    for video in videos.values():
        writer.writerow({"collectedAt": now.isoformat(timespec="seconds"), **video})

print(f"Saved {len(videos)} videos to {path}")