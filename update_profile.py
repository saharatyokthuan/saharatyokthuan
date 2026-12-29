"""Regenerate dark_mode.svg / light_mode.svg for the saharatyokthuan profile README.

Modeled on DietrichGebert/DietrichGebert: a neofetch-style SVG card, one file per
color scheme, refreshed by a scheduled GitHub Actions workflow.
Stdlib only, no dependencies.

Stats are read live from the GitHub API and never hard-coded:
  repos, stars, contributed repos, followers, commits (contribution count),
  lines of code (additions / deletions on each owned repo's default branch).
"""
import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USER = "saharatyokthuan"
NAME = "Saharat Yokthuan"
JOINED_YEAR = 2026  # account created 2026-03-31
W = 68  # info column width in characters
SVG_WIDTH = 1120
INFO_X = 430
HERE = os.path.dirname(os.path.abspath(__file__))

STACK = ["JavaScript", "Python", "TypeScript", "HTML", "CSS", "FastAPI"]
PROJECTS = [
    ("Saharat-labs", "saharatyokthuan.github.io/Saharat-labs.github.io/"),
    ("budgetctrl", "saharatyokthuan.github.io/budgetctrl/"),
    ("shiftmate", "saharatyokthuan.github.io/shiftmate/"),
    ("pos-mobile", "saharatyokthuan.github.io/pos-mobile/"),
    ("python-lessons", "saharatyokthuan.github.io/python-lessons/"),
    ("python", "saharatyokthuan.github.io/python/"),
    ("money-app", "github.com/saharatyokthuan/money-app"),
]
PORTFOLIO = "saharatyokthuan.github.io/Saharat-labs.github.io/"
CONTACTS = [
    ("TikTok", "@saharat_cc"),
    ("X", "@itsme_saharat"),
    ("Instagram", "@saharat_yok"),
    ("LINE", "line.me/ti/p/EXpe9RS-fJ"),
    ("Email", "saharatyokthuan@gmail.com"),
]

# ASCII portrait of assets/avatar.jpg (46 x 34 chars), darkest pixels = densest chars.
ART = r"""
*+*#*++++++++====-*#-.     ::...:++=:=*+=--=--
--==-==+++++===++=##-.     .... :++**++=++=+++
::-:--:::--=-=--==*#-   ..  :.: :**++=======++
----=---:--:::--:-*#:   .:    ...++##+++=--==+
---=---------:-=--*%+=+*++-:... .+*#+=========
:=----::--:--:--:=%@@@@@@@@@@%#--+*+==-:---+--
:--==--::::::--:*@@@@@@@@@@@@@@@%**+-==-:-==-=
+==*+*+-=----:-#@@%@@@@@@@@@@@@@@@#+==--=--===
*++*+#****+++=%@@%%@@%@@@@@@@@@@@@@*=------===
*+*++++**+*+=#@@@@@%##*=----=##@@@@%=----=====
**+++***+====*@@##+:.        .:=%@@%=-----====
**+=++=*+++=+=#%:...       .....+@@+-=--::-:--
=*++*++**++=+=%*.--==:   .-====:=@*----:-:::--
-=+*+*+=+=====*= ..::.    .::...-@=------:--==
=:=++*++======::  ....    ..::  :- -----::----
+--+++++==-=--:.                :..-----------
+::**+++====--..                ..-=----------
=-:==++====---:                 ..=---------==
=-:-=+++-=----=+    ..::-:.     --------:-====
-=--=+++-=----+@-     ....     +*+=-----:-====
--::=++-:---::+@+:.          :#@@@@%%#*=---===
--:.-=+=--:--+%%*==-:.    .:=@@@@@@@@@@%*---==
--==+#%%@#+*#%%##*---:. ..:-%@#@@@@%%%%%@#==-=
#%%%%@%@@#*##@%##@#-:.    .*@%@@@@%%%%%#%@%-=*
%%%%%%@@@#*##@##%@@*:.   .*@@@@@@@%%%%%%%%%++*
%@%%%%%@@#**#@##@@%%*:..:+@%%@%@@%%%##%%%#%+.:
%@@%%%#%@#***%#%%#%%@%+::#%%%%%@%#####@%%%%#.:
@@@@%%%%%#***#%%##%%%@%#+%@%%%@@#####%%#%%%%- 
%%@@@@@@@#***%@%%####%%%@%%%%@@######%%%%%%#*+
%##%%%%%%#**+#@@@%%%%%%%%%%#%@#######%%%%%###%
%%%#####%#**+#@%%@@%%#%%##%%@%######%@%%%%###=
%@@@%*+=+++++**+###*#%@###%@%####%%#%@%%%####*
@@@@@@%%*++++*%%####%%%###%%++++++++#@@%######
@@@%%%%%@%*+++%@%%%%#%%###%#==+=++**%@%%#%####
"""

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""


def gh(url, payload=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "saharatyokthuan-profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode() if payload else None,
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or "{}")


def graphql(query, variables=None):
    resp = gh("https://api.github.com/graphql", {"query": query, "variables": variables or {}})
    if resp.get("errors"):
        raise RuntimeError(resp["errors"])
    return resp["data"]


def fetch_stats():
    yr_aliases = "\n".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y + 1}-01-01T00:00:00Z")'
        " { totalCommitContributions restrictedContributionsCount }"
        for y in range(JOINED_YEAR, datetime.now(timezone.utc).year + 1)
    )
    contrib = graphql(f'query {{ user(login: "{USER}") {{ {yr_aliases} }} }}')["user"]
    commits = sum(
        v["totalCommitContributions"] + v["restrictedContributionsCount"]
        for v in contrib.values()
    )
    u = graphql(f"""
    query {{
      user(login: "{USER}") {{
        followers {{ totalCount }}
        repositories(first: 100, ownerAffiliations: OWNER) {{
          totalCount
          nodes {{ name stargazerCount isFork }}
        }}
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY],
                                  includeUserRepositories: false) {{
          totalCount
        }}
      }}
    }}""")["user"]
    stats = {
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "contributed": u["repositoriesContributedTo"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        "commits": commits,
    }
    stats.update(loc([n["name"] for n in u["repositories"]["nodes"] if not n["isFork"]]))
    return stats


LOC_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { target { ... on Commit {
      history(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes { additions deletions }
      }
    } } }
  }
}"""


def loc(repo_names):
    # Every commit on the default branch counts, whoever authored it: much of the
    # code in these repos was committed by Cursor Agent or from the owner's other
    # GitHub account, so filtering by the saharatyokthuan user id would
    # drop most of the real code.
    add = rem = 0
    for name in repo_names:
        cursor = None
        while True:
            ref = graphql(LOC_QUERY, {"owner": USER, "name": name, "cursor": cursor})["repository"]["defaultBranchRef"]
            if ref is None:
                break  # empty repo
            h = ref["target"]["history"]
            add += sum(n["additions"] for n in h["nodes"])
            rem += sum(n["deletions"] for n in h["nodes"])
            if not h["pageInfo"]["hasNextPage"]:
                break
            cursor = h["pageInfo"]["endCursor"]
    return {"loc_add": add, "loc_del": rem, "loc": add - rem}


PALETTES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "art": "#8b949e", "h": "#58a6ff",
             "k": "#ffa657", "v": "#c9d1d9", "d": "#484f58", "g": "#3fb950", "r": "#f85149"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "art": "#57606a", "h": "#0969da",
              "k": "#953800", "v": "#24292f", "d": "#afb8c1", "g": "#1a7f37", "r": "#cf222e"},
}


def kv(key, val, width=W):
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def cont(key, val, width=W):
    """Continuation line: blank key column, value aligned with the line above."""
    pad = " " * len(key)
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(pad + "  ", "k"), (dots + " ", "d"), (str(val), "v")]


def kv2(k1, v1, k2, v2):
    left_w = 31
    left = kv(k1, v1, left_w)
    return left + [(" | ", "d")] + kv(k2, v2, W - left_w - 3)


def rule(title=""):
    label = f"\u2500 {title} " if title else ""
    return [(label, "h"), ("\u2500" * (W - len(label)), "d")]


def info_lines(s):
    n = lambda x: f"{x:,}"
    lines = [
        [(f"{USER.lower()}@github ", "h"), ("\u2500" * (W - len(USER) - 8), "d")],
        [],
        kv("Name", NAME),
    ]
    # stack, wrapped onto two lines
    first, second = ", ".join(STACK[:3]) + ",", ", ".join(STACK[3:])
    lines += [kv("Stack", first), cont("Stack", second), []]
    lines += [rule("Projects")]
    for name, url in PROJECTS:
        lines.append(kv(name, url))
    lines.append(kv("Saharat Labs", PORTFOLIO))
    lines.append([])
    lines += [rule("Contact")]
    lines += [kv(k, v) for k, v in CONTACTS]
    lines.append([])
    lines += [
        rule("GitHub Stats"),
        kv2("Repos", f"{s['repos']} {{Contributed: {s['contributed']}}}", "Stars", n(s["stars"])),
        kv2("Commits", n(s["commits"]), "Followers", n(s["followers"])),
        [("Lines of Code: ", "k"), (n(s["loc"]), "v"), (" ( ", "d"),
         (n(s["loc_add"]) + "++", "g"), (", ", "d"), (n(s["loc_del"]) + "--", "r"), (" )", "d")],
    ]
    return lines


def render(mode, stats):
    p = PALETTES[mode]
    art = ART.strip("\n").split("\n")
    info = info_lines(stats)
    art_bottom = 40 + (len(art) - 1) * 15
    info_bottom = 45 + (len(info) - 1) * 21
    height = max(art_bottom, info_bottom) + 30
    width = SVG_WIDTH
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'font-family="Consolas, Menlo, monospace" font-size="13px">',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="{p["bg"]}" stroke="{p["border"]}"/>',
    ]
    # vertically center the portrait against the info column
    art_offset = max(0, (info_bottom - art_bottom) // 2)
    for i, line in enumerate(art):
        out.append(f'<text x="25" y="{40 + art_offset + i * 15}" fill="{p["art"]}" xml:space="preserve">{html.escape(line)}</text>')
    for i, segs in enumerate(info):
        if not segs:
            continue
        spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
        out.append(f'<text x="{INFO_X}" y="{45 + i * 21}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def selfcheck():
    assert len("".join(t for t, _ in kv("Name", NAME))) == W
    assert len("".join(t for t, _ in cont("Stack", "HTML, CSS, FastAPI"))) == W
    assert len("".join(t for t, _ in kv2("Repos", "6 {Contributed: 0}", "Stars", "0"))) == W
    assert len("".join(t for t, _ in rule("GitHub Stats"))) == W
    for name, url in PROJECTS:
        assert len("".join(t for t, _ in kv(name, url))) == W
    assert len("".join(t for t, _ in kv("Saharat Labs", PORTFOLIO))) == W
    for line in ART.strip("\n").split("\n"):
        assert len(line) <= 47, line


if __name__ == "__main__":
    selfcheck()
    stats = fetch_stats()
    print("stats:", json.dumps(stats))
    for mode in PALETTES:
        with open(os.path.join(HERE, f"{mode}_mode.svg"), "w", encoding="utf-8") as f:
            f.write(render(mode, stats))
    print("wrote dark_mode.svg, light_mode.svg")
