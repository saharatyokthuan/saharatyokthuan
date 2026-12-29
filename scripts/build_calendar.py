"""Build light and dark contribution calendars for the profile README.

Uses the GitHub GraphQL API when a token is available, otherwise a public
contributions feed. Writes assets/calendar-light.svg and assets/calendar-dark.svg.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

USER = "saharatyokthuan"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""

PALETTES = {
    "light": {
        "bg": "#F3EBDD",
        "ink": "#1B2421",
        "muted": "#6B6258",
        "empty": "#E4D9C8",
        "levels": ["#E4D9C8", "#C9D7C4", "#7FA184", "#1E4A38", "#C9842A"],
        "line": "#D9CBB6",
    },
    "dark": {
        "bg": "#17211C",
        "ink": "#F3EBDD",
        "muted": "#C9BBA8",
        "empty": "#24312B",
        "levels": ["#24312B", "#2F5344", "#3E7A5C", "#8FBF9A", "#E0A24A"],
        "line": "#314039",
    },
}


def fetch_days():
    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                weeks { contributionDays { date contributionCount } }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": USER}}).encode()
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Accept": "application/json",
                "User-Agent": "saharatyokthuan-calendar",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = []
        for week in weeks:
            for day in week["contributionDays"]:
                days.append({"date": day["date"], "count": day["contributionCount"]})
        return days

    req = urllib.request.Request(
        f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last",
        headers={"User-Agent": "saharatyokthuan-calendar"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    return [{"date": item["date"], "count": item["count"]} for item in data["contributions"]]


def level_for(count):
    if count <= 0:
        return 0
    if count < 3:
        return 1
    if count < 6:
        return 2
    if count < 10:
        return 3
    return 4


def render(mode, days):
    palette = PALETTES[mode]
    cell = 13
    gap = 4
    left = 36
    top = 78
    # Align to weeks starting Sunday, matching GitHub's calendar.
    first = datetime.strptime(days[0]["date"], "%Y-%m-%d")
    pad = (first.weekday() + 1) % 7
    slots = [None] * pad + days
    weeks = (len(slots) + 6) // 7
    width = left + weeks * (cell + gap) + 28
    height = top + 7 * (cell + gap) + 42
    total = sum(day["count"] for day in days)
    latest = next((day for day in reversed(days) if day["count"] > 0), days[-1])

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="ปฏิทินการมีส่วนร่วมบน GitHub">',
        f'<rect width="{width}" height="{height}" rx="18" fill="{palette["bg"]}"/>',
        f'<text x="36" y="38" fill="{palette["ink"]}" font-family="Georgia, serif" font-size="22">ปีที่ผ่านมาบน GitHub</text>',
        f'<text x="36" y="60" fill="{palette["muted"]}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="13">{total} contributions · last active {latest["date"]}</text>',
    ]
    for index, day in enumerate(slots):
        if day is None:
            continue
        week = index // 7
        dow = index % 7
        x = left + week * (cell + gap)
        y = top + dow * (cell + gap)
        fill = palette["levels"][level_for(day["count"])]
        parts.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}">'
            f'<title>{day["date"]}: {day["count"]}</title></rect>'
        )
        if day["date"] == latest["date"] and day["count"] > 0:
            parts.append(
                f'<rect x="{x - 2}" y="{y - 2}" width="{cell + 4}" height="{cell + 4}" rx="4" '
                f'fill="none" stroke="{palette["levels"][4]}" stroke-width="1.5">'
                f'<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>'
                f"</rect>"
            )
    parts.append(
        f'<text x="36" y="{height - 16}" fill="{palette["muted"]}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12">'
        f'อัปเดต {datetime.now(timezone.utc).strftime("%Y-%m-%d")}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    days = fetch_days()
    if not days:
        raise SystemExit("no contribution days returned")
    out_dir = os.path.join(HERE, "assets")
    os.makedirs(out_dir, exist_ok=True)
    for mode in PALETTES:
        path = os.path.join(out_dir, f"calendar-{mode}.svg")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(render(mode, days))
        print("wrote", path)


if __name__ == "__main__":
    main()
