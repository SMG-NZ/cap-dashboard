"""Reads the Christchurch Adventure Park status page and saves it as data/park.json.

Run by GitHub Actions every 15 minutes. Uses only Python's built-in libraries.
"""
import json
import re
import urllib.request
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

URL = "https://christchurchadventurepark.com/park-status"
TRAILS_URL = "https://christchurchadventurepark.com/bike/trail-information"
OUT = Path(__file__).resolve().parent.parent / "data" / "park.json"


def text(fragment):
    """Strip tags and tidy whitespace."""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "family-dashboard/1.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

    items = []
    status_section = page.split("CURRENT PARK STATUS", 1)[-1].split("</section>", 1)[0]
    for block in status_section.split('class="park-status-item"')[1:]:
        heading = re.search(r'class="heading">(.*?)</div>', block, re.S)
        status = re.search(r'class="status ([a-z-]+)"[^>]*>(.*?)(?:<span|</div>|</a>)', block, re.S)
        if heading and status:
            items.append({
                "name": text(heading.group(1)).title(),
                "status": text(status.group(2)),
                "ok": status.group(1) == "success",
            })

    # Today's heading (e.g. "Tuesday 15th December") and the bold lift-hours line under it
    daily = page.split("park-daily-status", 1)[-1]
    day = re.search(r"<h2>(.*?)</h2>", daily, re.S)
    hours = re.search(r"<strong>(.*?)</strong>", daily, re.S)
    note = re.search(r'class="description main-content[^"]*">(.*?)</div>', daily, re.S)

    # Per-trail status from the trail information page
    req = urllib.request.Request(TRAILS_URL, headers={"User-Agent": "family-dashboard/1.0"})
    tpage = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    tlist = tpage.split('class="trail-status-list"', 1)[-1]
    fire = re.search(r"data-fire-level='([^']*)'", tlist)
    trails = []
    for block in tlist.split('class="list-item')[1:]:
        number = re.search(r'class="tract-number">\s*([^<\s][^<]*?)\s*<', block)
        name = re.search(r'class="tract-name">(.*?)</div>', block, re.S)
        grade = re.search(r'class="track-level">.*?alt="([^"]*)"', block, re.S)
        status = re.search(r'class="tract-status">.*?alt="([^"]*)"', block, re.S)
        if name and status:
            trails.append({
                "number": text(number.group(1)) if number else "",
                "name": text(name.group(1)),
                "grade": text(grade.group(1)) if grade else "",
                "status": text(status.group(1)),
                "open": text(status.group(1)).lower() == "open",
            })

    # Standard lift hours, e.g. {"weekdays": "10am - 7pm", "weekends": "9am - 5pm"}
    schedule = {text(h).lower(): text(v) for h, v in re.findall(
        r'schedule-heading">(.*?)</div>\s*<div class="schedule-time">(.*?)</div>', page, re.S)}

    data = {
        "checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": URL,
        "day": text(day.group(1)) if day else "",
        "liftHours": text(hours.group(1)) if hours else "",
        "note": text(note.group(1))[:600] if note else "",
        "schedule": schedule,
        "items": items,
        "fireDanger": fire.group(1) if fire else "",
        "trails": trails,
    }
    if not items:
        raise SystemExit("No status items found: the park may have changed its page layout.")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
