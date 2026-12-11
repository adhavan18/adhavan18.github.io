"""Generate index.html for adhavan18.github.io from structured data."""
import json, math, sys, collections
from datetime import datetime
from html import escape as e

# usage: python build/gen.py   (run from the repo root; refresh build/*.json with gh first)
import os
SCR = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(SCR)

# ---------------------------------------------------------------- open source data (live from gh)
merged = json.load(open(SCR + "/merged.json", encoding="utf8"))
ext = [p for p in merged if not p["repository"]["nameWithOwner"].lower().startswith("adhavan18/")]
REPO_META = {
    "sqlfluff/sqlfluff": (10054, "Python", "sqlfluff", "The modular SQL linter and auto-formatter"),
    "roboflow/rf-detr": (10291, "Python", "roboflow", "Real-time detection and segmentation, SOTA on COCO"),
    "NVIDIA/earth2studio": (1288, "Python", "nvidia", "Deep learning framework for AI weather and climate"),
    "roboflow/supervision": (51992, "Python", "roboflow", "Reusable computer vision tools"),
    "microsoft/kiota-typescript": (62, "TypeScript", "microsoft", "TypeScript libraries for Kiota API clients"),
    "roboflow/inference": (2514, "Python", "roboflow", "Computer vision inference server"),
    "microsoft/kiota-abstractions-go": (19, "Go", "microsoft", "Abstractions for Kiota Go SDKs"),
    "microsoft/kiota-python": (31, "Python", "microsoft", "Abstractions for Kiota Python clients"),
    "copperheadhq/copperhead": (763, "TypeScript", "copperheadhq", "AI agent for PCB design"),
    "microsoft/debugpy": (2497, "Python", "microsoft", "Debug Adapter Protocol for Python"),
    "microsoft/kiota-http-go": (21, "Go", "microsoft", "Kiota HTTP provider for Go"),
    "clipy-recorder/clipy": (2300, "Rust", "clipy-recorder", "AI-native open-source screen recorder"),
    "snowflakedb/snowflake-connector-python": (732, "Python", "snowflakedb", "Snowflake's official Python connector"),
    "utksh1/SecuScan": (33, "Python", "utksh1", "Local-first security scanning workspace"),
    "i-am-bee/beeai-framework": (3464, "Python / TypeScript", "i-am-bee", "IBM's framework for production AI agents"),
}
by_repo = collections.defaultdict(list)
for p in ext:
    by_repo[p["repository"]["nameWithOwner"]].append(p)
for r in by_repo.values():
    r.sort(key=lambda p: p["closedAt"], reverse=True)
repo_order = sorted(by_repo, key=lambda r: (-len(by_repo[r]), -REPO_META[r][0]))
N_PRS, N_REPOS = len(ext), len(by_repo)
pr_lang = collections.Counter()
for r, ps in by_repo.items():
    for p in ps:
        lang = REPO_META[r][1]
        if r == "i-am-bee/beeai-framework":
            lang = "TypeScript" if " TS " in p["title"] else "Python"
        pr_lang[lang] += 1

CAL = json.load(open(SCR + "/calendar.json", encoding="utf8"))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
TOTAL_C = CAL["totalContributions"]
CH_OPEN = 14
LV = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

def graph():
    weeks = CAL["weeks"]
    cells, months, last = [], [], None
    days = [d for w in weeks for d in w["contributionDays"]]
    best = max(days, key=lambda d: d["contributionCount"])
    streak = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        streak = max(streak, run)
    for c, w in enumerate(weeks):
        first = w["contributionDays"][0]
        m = datetime.fromisoformat(first["date"]).strftime("%b")
        if m != last:
            months.append(f'<span style="grid-column:{c + 1}">{m}</span>')
            last = m
        for d in w["contributionDays"]:
            r = datetime.fromisoformat(d["date"]).isoweekday() % 7 + 1
            n = d["contributionCount"]
            dt = datetime.fromisoformat(d["date"]).strftime("%d %b %Y").lstrip("0")
            cells.append(f'<i data-l="{LV[d["contributionLevel"]]}" style="grid-area:{r}/{c + 1};--c:{c}" title="{n} contribution{"s" if n != 1 else ""} on {dt}"></i>')
    bd = datetime.fromisoformat(best["date"]).strftime("%d %b").lstrip("0")
    return f'''<div class="card graph-card">
<div class="graph-scroll">
<div class="graph-months" style="--cols:{len(weeks)}">{"".join(months)}</div>
<div class="graph" style="--cols:{len(weeks)}" role="img" aria-label="{TOTAL_C} GitHub contributions in the last year">{"".join(cells)}</div>
</div>
<div class="graph-foot"><span><b>{TOTAL_C:,}</b> contributions in the last year · busiest day <b>{best["contributionCount"]}</b> ({bd}) · longest streak <b>{streak}</b> days</span>
<span class="graph-legend" aria-hidden="true">less <i data-l="0"></i><i data-l="1"></i><i data-l="2"></i><i data-l="3"></i><i data-l="4"></i> more</span></div>
</div>
'''

def mon(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%b %Y")

def kfmt(n):
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)

def span(r):
    ps = by_repo[r]
    a, b = mon(ps[-1]["closedAt"]), mon(ps[0]["closedAt"])
    return a if a == b else f"{a} – {b}"

def org_span(repos):
    ps = sorted([p for r in repos for p in by_repo[r]], key=lambda p: p["closedAt"])
    a, b = mon(ps[0]["closedAt"]), mon(ps[-1]["closedAt"])
    return a if a == b else f"{a} – {b}"

def org_count(repos):
    return sum(len(by_repo[r]) for r in repos)

# ---------------------------------------------------------------- wins (verified from cheques/certificates)
WINS = [
    ("gpu", "gpu-2", "GPU Poster Fest 2.0", "1st place", "Nov 2025", "SRMIST, Kattankulathur", None,
     "GPU-Core Tune, a microarchitectural framework that goes after warp scheduling leaving 20–40% of NVIDIA GPU cores idle."),
    ("xploreai", "xploreai-3", "XPLORE.AI", "1st place", "Sep 2025", "KCG College of Technology, Chennai", 10000,
     "First-place trophy, completing three wins in under a week."),
    ("sparktank", "sparktank-0", "SparkTank 3.0", "3rd place", "Sep 2025", "Vishnu Institute of Technology, Andhra Pradesh", 20000,
     "National-level hackathon with BillianceAI, after a 1,200 km trip."),
    ("innovatorsday", "innovatorsday-1", "Innovators' Day 2025", "1st place", "Sep 2025", "SMVEC, Puducherry", 15000,
     "First out of 700+ teams from 50+ colleges across India, with BillianceAI."),
    ("kyberastra", "kyberastra-0", "Kyberastra'25", "4th place", "Sep 2025", "Amrita Vishwa Vidyapeetham, Chennai", None,
     "24-hour national hackathon: real-time ML threat detection and response."),
    ("velammal", "velammal-0", "Innovate 2K25", "1st place", "Aug 2025", "Velammal Institute of Technology, Ponneri", 5000,
     "Placed first out of 423 at a two-day national project competition."),
    ("nexathon", "nexathon-0", "Nexathon'25", "Best Business Pitch", "Apr 2025", "KCG College of Technology, Chennai", None,
     "Cleared a screen of 380+ teams to reach the 24-hour on-site round."),
    ("projectexpo", "projectexpo-0", "Project Expo '25", "3rd place", "Apr 2025", "SRMIST, Kattankulathur", 5000,
     "BillianceAI, judged by a jury led by the CEO of VPS Codebuilders."),
    ("technova", "technova-0", "Technova · Qubitron 2k25", "1st place", "Mar 2025", "Coimbatore Institute of Technology", 12000,
     "12-hour hackathon with an NVIDIA principal architect on the jury."),
    ("innovathon", "innovathon-2", "Innovathon", "1st place, startup pitch", "Mar 2025", "St. Joseph's College of Engineering, Chennai", None,
     "BillianceAI, pitched by the business team."),
    ("ideathon5", "ideathon5-0", "Ideathon 5.0", "3rd place", "Mar 2025", "Team SRM Hackathon, SRMIST", None,
     "Presented BillianceAI to the panel."),
    ("ideaspark", "ideaspark-0", "IdeaSpark '25", "1st place", "Mar 2025", "Founders Club, SRMIST", 7000,
     "First place and a cash prize for BillianceAI."),
    ("datathon", "datathon-0", "National Level Datathon", "Best Innovation Award", "Mar 2025", "SRM College of Management", None,
     "Retail demand forecasting and market analysis built in under five hours."),
    ("yesummit", "yesummit-0", "Youth Entrepreneurs Summit 2025", "Category winner", "Feb 2025", "Christ University, Bangalore", None,
     "BillianceAI won Technology and Innovation at the national round, pitched by the business team (₹25,000 not counted in my total)."),
    ("hackndroid", "hackndroid-0", "HackNDroid", "3rd place", "Feb 2025", "VIT Chennai", 25000,
     "Third of 122 teams over 24 hours."),
    ("hackforge", "hackforge-1", "Hackforge '25", "2nd place", "Feb 2025", "SRM Vadapalani, Chennai", 8000,
     "Second of 60 teams."),
    ("phoenix", "phoenix-1", "Phoenix '25 · Intbot", "1st place", "Feb 2025", "SRMIST Ramapuram, Chennai", None,
     "First place presenting Billiance."),
    ("ethoz", "ethoz-0", "Ethoz", "2nd place", "Feb 2025", "Startup pitch, Chennai", None,
     "Second place pitching BillianceAI."),
    ("ultron", "ultron-2", "Ultron 8.0", "Top 15", "Jan 2025", "SRMIST, Kattankulathur", None,
     "Top 15 teams out of 2,700+ applicants in a 24-hour hackathon."),
    ("creatorsclash", "creatorsclash-2", "Creators Clash", "1st place", "Sep 2024", "St. Joseph's College of Engineering, Chennai", 3000,
     "30-minute on-the-spot rounds: an ideathon, then UI/UX design."),
]
PRIZE = 110000  # verified total for teams Tamil was on
FIRSTS = 8

# ---------------------------------------------------------------- tiny html helpers
def card(icon, title, date, bullets=None, tags=None, extra="", cls="card"):
    h = f'<div class="{cls}">\n<div class="card-header">\n<div class="card-icon{icon[1]}">{icon[0]}</div>\n'
    h += f'<div class="card-meta">\n<div class="card-title">{title}</div>\n'
    if date:
        h += f'<div class="card-date">{date}</div>\n'
    h += "</div>\n</div>\n"
    if bullets:
        h += "<ul>\n" + "".join(f"<li>{b}</li>\n" for b in bullets) + "</ul>\n"
    h += extra
    if tags:
        h += '<div class="tags">\n' + "".join(f'<span class="tag">{t}</span>\n' for t in tags) + "</div>\n"
    return h + "</div>\n"

def img(src, alt=""):
    return (f'<img src="{src}" alt="{e(alt)}" width="36" height="36">', "")

SVG = {
    "cpu": '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/>',
    "eye": '<path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5v14z"/><path d="M6.5 17A2.5 2.5 0 0 0 4 19.5 2.5 2.5 0 0 0 6.5 22H20v-5"/>',
    "cap": '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
    "trophy": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "scan": '<path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2"/><path d="M7 12h10"/>',
    "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
}
def gi(name, color):
    return (f'<svg viewBox="0 0 24 24" aria-hidden="true">{SVG[name]}</svg>', f" {color}")

def a(href, text):
    return f'<a href="{href}" target="_blank" rel="noopener">{text}</a>'

B = lambda s: f"<b>{s}</b>"

# ---------------------------------------------------------------- HOME
home = []
home.append(f'''<div class="hero">
<div class="hero-identity">
<img class="avatar" src="img/me.jpg" alt="Tamil Adhavan" width="54" height="54">
<h1 class="hero-name">tamil adhavan</h1>
</div>
<p class="hero-tagline">ml engineer · computer vision · open source</p>
<p class="hero-bio">
I'm Tamil, a final-year CS student at SRM. I co-founded BillianceAI, where I build real-time computer vision
for retail stores, and I contribute to open source: {N_PRS} merged PRs across {N_REPOS} repos including Roboflow,
NVIDIA, Microsoft, IBM and SQLFluff. Explore my work below :)
</p>
</div>
''')

exp = [
    card(img("img/logos/billianceai.png", "BillianceAI"), f'Co-founder &amp; ML Engineer • {a("https://billianceai.lovable.app/", "BillianceAI")}', "2024 – Present", [
        f"Own the full ML lifecycle in production, from data collection and training to deployment and monitoring, for {B('paying retail clients')} in Chennai and Bangalore.",
        f"Built real-time detection services sustaining {B('96.5% accuracy at 28 FPS')}; temporal smoothing across tracked identities cut false positives by {B('30%')}.",
        f"Built the {B('FastAPI')} backend, data pipelines and containerised cloud deployment, and work directly with clients from requirements to live issue resolution.",
    ]),
    card(img("img/logos/nokia.png", "Nokia"), f'Software Engineering Intern, CV &amp; ML • {a("https://www.nokia.com/", "Nokia")}', "Dec 2024 – Jan 2025", [
        f"Fine-tuned and deployed a {B('vision-language model')} for PCB defect inspection onto a live assembly line at {B('~77% detection accuracy')} on real shopfloor imagery.",
        f"Handled augmentation, threshold tuning and inference failure analysis, and built a {B('C++ simulation')} as a validation harness before production rollout.",
    ]),
    card(img("img/logos/cict.png", "CICT"), f'Software Engineer Intern • {a("https://www.cict.in/", "Central Institute of Classical Tamil")}', "May 2024 – Jul 2024", [
        f"Built a {B('Python OCR')} and data-processing pipeline that turns degraded, unlabelled Tamil manuscript scans into structured, queryable records.",
        f"Shipped {B('2 Android apps')} end to end to the Google Play Store, and later the {a('https://cictdigitalarchives.vercel.app', 'CICT Digital Archives')} with {B('12 live research tools')}.",
    ]),
]
home.append('<section class="section fade">\n<h2 class="section-title">what i do</h2>\n' + "".join(exp) + "</section>\n")

# tech stack with numbers
own_repos = {"Python": 17, "TypeScript": 8, "JavaScript": 11, "Java": 4, "HTML / CSS": 6, "C++": 1, "Swift": 1, "Go": 0, "Rust": 0}
langs = ["Python", "TypeScript", "JavaScript", "Java", "Go", "C++", "HTML / CSS", "Rust", "Swift"]
mx = max(own_repos[l] + pr_lang.get(l, 0) for l in langs)
rows = ""
for l in langs:
    r, p = own_repos[l], pr_lang.get(l, 0)
    v = round(math.sqrt((r + p) / mx) * 100)
    parts = []
    if r: parts.append(f"<b>{r}</b> repo{'s' if r != 1 else ''}")
    if p: parts.append(f"<b>{p}</b> merged PR{'s' if p != 1 else ''}")
    rows += f'<div class="stack-row"><span class="name">{l}</span><span class="meter" aria-hidden="true"><i style="--v:{v}"></i></span><span class="nums">{" · ".join(parts)}</span></div>\n'

def tagn(name, n=None):
    return f'{name}<span class="n">{n}</span>' if n else name

kornia = 6
stack = f'''<section class="section fade">
<div class="section-head"><h2 class="section-title">tech stack</h2><span>numbers from GitHub, Dec 2026</span></div>
<div class="stats">
<div class="stat"><b>{TOTAL_C:,}</b><span>contributions in the last year</span></div>
<div class="stat"><b>{N_PRS}</b><span>pull requests merged upstream</span></div>
<div class="stat"><b>{N_REPOS}</b><span>open-source repos contributed to</span></div>
<div class="stat"><b>69</b><span>repos of my own built</span></div>
</div>
<div class="card">
<div class="stack-group">
<div class="stack-label">languages · my repos and merged upstream PRs</div>
{rows}</div>
<div class="stack-group">
<div class="stack-label">ai / ml</div>
<div class="tags">
<span class="tag">{tagn("PyTorch")}</span><span class="tag">{tagn("YOLOv8", "28 FPS")}</span><span class="tag">{tagn("ByteTrack")}</span><span class="tag">{tagn("OpenCV")}</span><span class="tag">{tagn("Kornia", f"{kornia} PRs")}</span><span class="tag">{tagn("Albumentations", "3 PRs")}</span><span class="tag">{tagn("Supervision", "4 PRs")}</span><span class="tag">{tagn("Vision-language models")}</span><span class="tag">{tagn("OCR")}</span><span class="tag">{tagn("LLMs &amp; RAG")}</span><span class="tag">{tagn("FAISS")}</span><span class="tag">{tagn("TensorFlow")}</span><span class="tag">{tagn("scikit-learn")}</span><span class="tag">{tagn("CUDA")}</span>
</div>
</div>
<div class="stack-group">
<div class="stack-label">backend, data &amp; infra</div>
<div class="tags">
<span class="tag">{tagn("FastAPI")}</span><span class="tag">{tagn("REST APIs")}</span><span class="tag">{tagn("SQL", "10 dialects")}</span><span class="tag">{tagn("Snowflake")}</span><span class="tag">{tagn("Docker")}</span><span class="tag">{tagn("AWS")}</span><span class="tag">{tagn("CI/CD")}</span><span class="tag">{tagn("Linux")}</span><span class="tag">{tagn("Git")}</span>
</div>
</div>
<div class="stack-group">
<div class="stack-label">frontend &amp; apps</div>
<div class="tags">
<span class="tag">{tagn("React 19")}</span><span class="tag">{tagn("TanStack Start")}</span><span class="tag">{tagn("Tailwind CSS")}</span><span class="tag">{tagn("Vercel", "11 deploys")}</span><span class="tag">{tagn("Android", "2 Play Store apps")}</span>
</div>
</div>
<div class="stack-group">
<div class="stack-label">problem solving</div>
<div class="tags">
<span class="tag">{tagn("LeetCode", "514 solved")}</span><span class="tag">{tagn("Medium", "267")}</span><span class="tag">{tagn("Hard", "105")}</span><span class="tag">{tagn("100 Days Badge", "2026")}</span><span class="tag">{tagn("Python · C++ · Java")}</span>
</div>
</div>
</div>
</section>
'''
home.append(stack)

# open source summary on home
ROBO = ["roboflow/rf-detr", "roboflow/supervision", "roboflow/inference"]
MS = [r for r in by_repo if r.startswith("microsoft/")]
OTHER = ["clipy-recorder/clipy", "snowflakedb/snowflake-connector-python", "utksh1/SecuScan"]
oss = []
oss.append(card(img("img/logos/roboflow.png", "Roboflow"),
    f'Contributor • {a("https://github.com/roboflow", "Roboflow")} <span class="muted">· {org_count(ROBO)} merged</span>', org_span(ROBO), [
    f"Added {B('7 augmentations')} to rf-detr's Kornia GPU backend (ToGray, Blur, Sharpen, Equalize, CLAHE, Perspective, ShiftScaleRotate) and aligned its defaults with Albumentations.",
    f"Fixed keypoints drifting out of alignment with the image in rf-detr's Albumentations pipeline, and added opt-in antialiased resizing at predict time.",
    f"Merged into {B('supervision (52k ★)')}: COCO segmentation round-trips and oriented-box smoothing, credited in {B('v0.29.0')}; made inference's MemoryCache lock actually serialise per key.",
], ["Python", "PyTorch", "Kornia", "Computer Vision", "Object Detection"]))
oss.append(card(img("img/logos/sqlfluff.png", "SQLFluff"),
    f'Contributor • {a("https://github.com/sqlfluff/sqlfluff", "SQLFluff")} <span class="muted">· {org_count(["sqlfluff/sqlfluff"])} merged</span>', span("sqlfluff/sqlfluff"), [
    f"Extended the parser across {B('10 SQL dialects')}: Trino, Snowflake, Oracle, ClickHouse, BigQuery, T-SQL, Redshift, Teradata, DuckDB and MySQL.",
    f"Added grammar for MATCH_RECOGNIZE, flashback and time-travel queries, materialized views, ATTACH/DETACH and full-text MATCH ... AGAINST.",
    f"Added the {B('minimum_empty_lines_between_statements')} option to rule LT15 and fixed CV11 rewriting MySQL's reversed CONVERT arguments.",
], ["Python", "SQL", "Parsers", "Linting"]))
oss.append(card(img("img/logos/nvidia.png", "NVIDIA"),
    f'Contributor • {a("https://github.com/NVIDIA/earth2studio", "NVIDIA Earth2Studio")} <span class="muted">· {org_count(["NVIDIA/earth2studio"])} merged</span>', span("NVIDIA/earth2studio"), [
    f"Fixed energy score precision for ensembles of {B('more than 25 members')} and drew independent correlated spherical noise for each member.",
    f"Fixed data source bugs: NaN for missing GRIB points, IBTrACS rows filtered to the requested times, ISD station ids keeping leading zeros, and total cloud cover from all layers.",
], ["Python", "PyTorch", "Weather & Climate AI", "Data Pipelines"]))
oss.append(card(img("img/logos/microsoft.png", "Microsoft"),
    f'Contributor • {a("https://github.com/microsoft/kiota", "Microsoft Kiota")} &amp; {a("https://github.com/microsoft/debugpy", "debugpy")} <span class="muted">· {org_count(MS)} merged</span>', org_span(MS), [
    f"Fixed SDK bugs across {B('4 Kiota repos in 3 languages')}: header joining, DateOnly/TimeOnly/Duration in sendPrimitive, form serialisation of unset objects, base url handling and reused path parameters.",
    f"Made {B('debugpy')} decode source request files with their declared source encoding.",
], ["TypeScript", "Go", "Python", "SDKs", "HTTP"]))
oss.append(card(img("img/logos/copperheadhq.png", "copperhead"),
    f'Contributor • {a("https://github.com/copperheadhq/copperhead", "copperhead")} <span class="muted">· {org_count(["copperheadhq/copperhead"])} merged, {CH_OPEN} open</span>', span("copperheadhq/copperhead"), [
    f"Contributing to copperhead ({B('763 ★')}), an AI agent for PCB design that runs on KiCad.",
    f"Fixed {B('config.json')} being written with Windows backslash paths on init, and made the docs reader handle markdown tables without outer pipes.",
    f"{B(str(CH_OPEN) + ' more PRs')} open and in review.",
], ["TypeScript", "KiCad", "AI Agents", "Hardware"]))
oss.append(card(img("img/logos/i-am-bee.png", "BeeAI"),
    f'Contributor • {a("https://github.com/i-am-bee/beeai-framework", "BeeAI Framework")} <span class="muted">· {org_count(["i-am-bee/beeai-framework"])} merged</span>', span("i-am-bee/beeai-framework"), [
    f"Fixed cloning and serialisation bugs in the TypeScript side of IBM's agent framework ({B('3.5k ★')}): A2AAgent and ACPAgent lost their client, url or memory when cloned, and SummarizeMemory couldn't be deserialised.",
    f"Kept braces inside JSON strings from breaking text final answers, and applied PromptTemplate defaults before validation.",
], ["TypeScript", "Python", "AI Agents", "LLMs"]))
oss.append(card(gi("plus", "slate"), "Also merged in", org_span(OTHER), [
    f"{a('https://github.com/clipy-recorder/clipy', 'clipy')} (2.3k ★): name the real cause when a chosen audio track can't be read.",
    f"{a('https://github.com/snowflakedb/snowflake-connector-python', 'snowflake-connector-python')}: fixed async key-pair auth missing its passphrase parameter.",
    f"{a('https://github.com/utksh1/SecuScan', 'SecuScan')}: synced the repository map with the real structure.",
], ["Rust", "Python"]))
home.append(f'<section class="section fade">\n<div class="section-head"><h2 class="section-title">open source</h2><a href="#open-source">all {N_PRS} PRs →</a></div>\n' + graph() + "".join(oss) + "</section>\n")

home.append('<section class="section fade">\n<h2 class="section-title">education</h2>\n' + card(gi("cap", "blue"),
    "B.Tech, Computing Technologies (CSE) · SRM Institute of Science and Technology", "2023 – 2027", [
    f"{B('CGPA:')} 8.26/10",
    f"{B('Coursework:')} Data Structures &amp; Algorithms, Machine Learning, DBMS, Operating Systems, Computer Networks, High Performance Computing (CUDA, OpenMP, MPI).",
    f"{B('Community:')} Technical Head at IEEE-TEMS SRM, which I helped found; organiser and judge for GitHub Ossome Hacks 2.0.",
]) + "</section>\n")

home.append(f'<section class="section fade">\n<div class="section-head"><h2 class="section-title">achievements</h2><a href="#wins">all {len(WINS)} wins →</a></div>\n' + card(gi("trophy", "orange"),
    "Highlights &amp; Awards", None, [
    f"{B('Hackathons:')} {B(str(len(WINS)) + ' wins')} and {B(str(FIRSTS) + ' first places')} between Sep 2024 and Nov 2025, with {B('₹1,10,000')} in prize money across 10 cheques.",
    f"{B('Innovators’ Day 2025:')} 1st out of {B('700+ teams')} from 50+ colleges across India.",
    f"{B('Technova · Qubitron 2k25:')} 1st at CIT Coimbatore, with an NVIDIA principal architect on the jury.",
    f"{B('GPU Poster Fest 2.0:')} 1st for GPU-Core Tune, a framework targeting the 20–40% of GPU cores left idle by warp scheduling.",
    f"{B('HackNDroid, VIT Chennai:')} 3rd of {B('122 teams')} over 24 hours.",
    f"{B('Writing:')} a LinkedIn post on what AI means for a Chennai auto driver reached {B('95,384 impressions')}.",
    f"{B('Volunteering:')} 100+ hours with Thozhamai NGO in the resettlement colonies of Semmencheri and Perumbakkam.",
]) + "</section>\n")

home.append('''<section class="section fade">
<h2 class="section-title">what excites me</h2>
<p class="prose">Computer vision that has to run on real hardware with real data: shop floor cameras, old manuscript scans,
tight latency budgets. Right now I'm spending most of my time on ML infrastructure in open source, mainly augmentation
pipelines, inference servers and SDKs.</p>
</section>
<section class="section fade">
<h2 class="section-title">let's connect</h2>
<p class="connect-text">
Want to talk computer vision, open source or hackathons? Reach out.
</p>
<div class="connect-links">
<a href="mailto:sk.tamiladhavan@gmail.com">sk.tamiladhavan@gmail.com</a>
<a href="https://www.linkedin.com/in/tamiladhavan/" target="_blank" rel="noopener">linkedin</a>
<a href="https://github.com/adhavan18" target="_blank" rel="noopener">github</a>
<a href="https://leetcode.com/u/adhavan_23/" target="_blank" rel="noopener">leetcode</a>
</div>
</section>
''')

# ---------------------------------------------------------------- PROJECTS
projects = [
    card(img("img/logos/billianceai.png", "BillianceAI"), a("https://billianceai.lovable.app/", "BillianceAI"), "Retail shoplifting detection with instant alerts", [
        f"Real-time system that flags suspicious activity across a store and alerts staff instantly; {B('in production with paying clients')}.",
        f"Detection and tracking at {B('96.5% accuracy, 28 FPS')}, with temporal smoothing across identities cutting false positives {B('30%')}.",
        f"Won {B('1st of 700+ teams')} at Innovators' Day 2025 and most of my other hackathons.",
    ], ["Python", "PyTorch", "YOLOv8", "ByteTrack", "FastAPI", "Docker"], cls="card fade"),
    card(img("img/logos/cict.png", "CICT"), a("https://cictdigitalarchives.vercel.app", "CICT Digital Archives"), "Open-access Classical Tamil research tools", [
        f"{B('12 live tools')} for the Central Institute of Classical Tamil: a Sangam corpus concordance, a digital lexicon, Tirukkural concordance and grammar works.",
        f"Includes a {B('Tamil audio lexicon')} built from the 1924–1939 Madras Tamil Lexicon, plus an archive of {B('41 classical texts')}.",
    ], ["TypeScript", "React 19", "TanStack Start", "Tailwind CSS", "Vercel"], cls="card fade"),
    card(gi("search", "teal"), a("https://github.com/adhavan18/quizcraft-x", "QuizCraft X"), "Turns a textbook PDF into a quiz", [
        f"Semantic chunking at embedding-similarity breakpoints instead of fixed windows.",
        f"{B('Hybrid retrieval')} (BM25 + FAISS fused with Reciprocal Rank Fusion), {B('HyDE')} query expansion and {B('cross-encoder reranking')}.",
    ], ["Python", "RAG", "FAISS", "BM25", "LLMs"], cls="card fade"),
    card(img("img/logos/nokia.png", "Nokia"), "Visual Inspection System", "PCB defect detection on Nokia's production line", [
        f"Vision-language model fine-tuned for PCB defects and deployed to a live shopfloor at {B('~77% detection accuracy')}.",
        f"A {B('C++ simulation')} harness to validate changes before they reach production.",
    ], ["Python", "PyTorch", "VLMs", "OpenCV", "C++"], cls="card fade"),
    card(gi("cpu", "cyan"), "GPU-Core Tune", "1st place, GPU Poster Fest 2.0", [
        f"Microarchitectural framework for NVIDIA GPUs targeting warp scheduling that leaves {B('20–40% of cores idle')}.",
        f"Tackles uncoalesced memory access that drags bandwidth below half of the {B('900+ GB/s')} peak.",
    ], ["CUDA", "GPU Architecture", "HPC"], cls="card fade"),
    card(gi("scissors", "indigo"), a("https://github.com/adhavan18/tredence", "Self-Pruning Neural Network"), "Prunes its own weights during training", [
        f"Every weight gets a learnable gate; {B('L1 regularisation')} on the sigmoid gates drives weak connections to zero with no post-training pruning step.",
        f"Trained and evaluated on {B('CIFAR-10')}.",
    ], ["Python", "PyTorch", "Model Compression"], cls="card fade"),
    card(gi("scan", "pink"), a("https://github.com/adhavan18/cict_ocr", "CICT OCR"), "ஒளி எழுத்துணரி, Tamil OCR", [
        f"Optical character recognition for Tamil text, released under the {B('MIT licence')}.",
    ], ["Python", "OCR", "Tamil NLP"], cls="card fade"),
    card(gi("file", "red"), "Tamil Document Intelligence", "Solo build, Sarvam Epoch Buildathon", [
        f"Generative AI over Tamil heritage documents: manuscripts, {B('palm-leaf')} and accession records.",
        f"Extracts structure from degraded, unlabelled historical sources.",
    ], ["Python", "LLMs", "VLMs", "OCR"], cls="card fade"),
    card(gi("users", "blue"), a("https://ieeetems.vercel.app", "IEEE TEMS SRM Portal"), "Website for the student chapter I helped start", [
        f"Events, projects and team directory, plus an {B('AI companion')} powered by Gemini that answers questions about the chapter.",
    ], ["TypeScript", "React", "Framer Motion", "Gemini"], cls="card fade"),
]
projects_html = '<div class="posts-header">\n<h2 class="section-title">projects</h2>\n</div>\n' + "".join(projects)

# ---------------------------------------------------------------- OPEN SOURCE (all PRs)
oss_full = f'''<div class="posts-header">
<h2 class="section-title">open source</h2>
<p class="prose">Every PR I've had merged into other people's projects, as of Dec 2026.</p>
</div>
<div class="stats fade">
<div class="stat"><b>{N_PRS}</b><span>merged pull requests</span></div>
<div class="stat"><b>{N_REPOS}</b><span>repositories</span></div>
<div class="stat"><b>{kfmt(sum(REPO_META[r][0] for r in by_repo))}</b><span>combined GitHub stars</span></div>
<div class="stat"><b>4</b><span>languages: Python, TypeScript, Go, Rust</span></div>
</div>
''' + graph()
for r in repo_order:
    stars, lang, logo, about = REPO_META[r]
    ps = by_repo[r]
    lis = "".join(
        f'<li><a class="pr-n" href="{p["url"]}" target="_blank" rel="noopener">#{p["number"]}</a><span class="pr-t">{e(p["title"])}</span><span class="pr-d">{mon(p["closedAt"])}</span></li>\n'
        for p in ps)
    oss_full += card(img(f"img/logos/{logo}.png", r.split("/")[0]),
        f'{a("https://github.com/" + r, e(r))} <span class="muted">· {len(ps)} merged</span>',
        f"{e(about)} · ★ {kfmt(stars)} · {lang}",
        extra=f'<ul class="prs">\n{lis}</ul>\n', cls="card fade")

# ---------------------------------------------------------------- WINS
wins_html = f'''<div class="posts-header">
<h2 class="section-title">wins</h2>
<p class="prose">Hackathons, pitch competitions and project expos. Most of these were with BillianceAI.</p>
</div>
<div class="stats fade">
<div class="stat"><b>{len(WINS)}</b><span>wins and awards</span></div>
<div class="stat"><b>{FIRSTS}</b><span>first places</span></div>
<div class="stat"><b>₹1.1L</b><span>prize money, my teams</span></div>
<div class="stat"><b>700+</b><span>teams beaten at Innovators' Day</span></div>
</div>
'''
for k, cover, title, place, when, where, prize, note in WINS:
    side = f'<b>₹{prize:,}</b>' if prize else ""
    wins_html += f'''<div class="post-item fade" id="win-{k}">
<div class="post-icon"><img src="img/wins/{cover}.jpg" alt="" loading="lazy" width="36" height="36"></div>
<div class="post-body">
<span class="post-title plain">{e(title)}</span>
<div class="post-date">{e(place)} · {e(where)}</div>
<div class="post-note">{e(note)}</div>
</div>
<div class="post-side">{side}{when}</div>
</div>
'''
wins_html += '<p class="footnote">Prize amounts come from the cheques and certificates in my LinkedIn posts. The ₹1,10,000 total only counts teams I was on.</p>\n'

# ---------------------------------------------------------------- page
import hashlib
VER = hashlib.md5((open(SITE + "/style.css", "rb").read() + open(SITE + "/main.js", "rb").read())).hexdigest()[:8]
desc = f"Tamil Adhavan: computer vision engineer, co-founder of BillianceAI and open-source contributor with {N_PRS} merged PRs at Roboflow, NVIDIA, Microsoft, IBM and SQLFluff."
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tamil Adhavan · ML Engineer</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light dark">
<meta property="og:title" content="Tamil Adhavan · ML Engineer">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://adhavan18.github.io/">
<meta property="og:image" content="https://adhavan18.github.io/img/me.jpg">
<meta name="twitter:card" content="summary">
<link rel="icon" href="img/me.jpg">
<link rel="canonical" href="https://adhavan18.github.io/">
<script>
try {{
  const savedTheme = localStorage.getItem('theme');
  if (savedTheme === 'dark' || savedTheme === 'light') document.documentElement.dataset.theme = savedTheme;
}} catch {{}}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css?v={VER}">
</head>
<body>
<div class="col">

<nav aria-label="Sections">
<a href="#" data-view="home" class="active">Home</a>
<a href="#projects" data-view="projects">Projects</a>
<a href="#open-source" data-view="open-source">Open Source</a>
<a href="#wins" data-view="wins">Wins</a>
<button type="button" class="theme-toggle" role="switch" aria-label="Dark mode" aria-checked="false" hidden>
<svg class="switch-track" width="54" height="28" viewBox="0 0 54 28" fill="currentColor" aria-hidden="true">
<path d="M16 7a7.4 7.4 0 1 0 5 10.5A6.6 6.6 0 0 1 16 7Z"/>
<circle cx="40" cy="14" r="3.3"/>
<path d="M40 6v2m0 12v2m-8-8h2m12 0h2M34.4 8.4l1.4 1.4m8.4 8.4 1.4 1.4m0-11.2-1.4 1.4m-8.4 8.4-1.4 1.4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
<circle class="switch-thumb" cx="14" cy="14" r="10"/>
</svg>
</button>
</nav>

<main>
<div id="view-home" class="view active">
{"".join(home)}</div>

<div id="view-projects" class="view">
{projects_html}</div>

<div id="view-open-source" class="view">
{oss_full}</div>

<div id="view-wins" class="view">
{wins_html}</div>
</main>

<div class="footer-space"></div>
</div>
<script src="main.js?v={VER}"></script>
</body>
</html>
'''
open(SITE + "/index.html", "w", encoding="utf8", newline="\n").write(page)
print("ok", N_PRS, N_REPOS, dict(pr_lang), len(page))
