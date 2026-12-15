#!/usr/bin/env python3
"""Refreshes the live 'Dev Mode' panel from real GitHub data.

Pulls:
  * public repo count + followers
  * contributions over the last 12 months, current + longest streak (GraphQL)
  * top languages by code bytes across owned, non-fork repos
  * most recently pushed project (the profile repo itself is ignored)
Writes data/stats.json + assets/devmode-light.svg + assets/devmode-dark.svg.

Usage: python3 scripts/refresh_stats.py
Auth:  GITHUB_TOKEN (or GH_TOKEN) env var. Works unauthenticated for public data,
       but a token is recommended (and required for the GraphQL contribution data).
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from typo import fit_size, text_path, text_width  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
DATA_FILE = os.path.join(ROOT, "data", "stats.json")

LOGIN = os.environ.get("PROFILE_LOGIN", "bhumikajalhotra")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
API = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"

ACCENT = "#6C4DFF"
CORAL = "#FF6B57"
LIME = "#C9F24D"
MINT = "#7CE8C1"

LANG_COLORS = {
    "light": {
        "TypeScript": "#5A3BF0",
        "JavaScript": "#E3A21A",
        "Python": "#2F8FE8",
        "CSS": "#FF6B57",
        "HTML": "#F08A3E",
        "Java": "#D98A1F",
        "C": "#7D7A93",
        "C++": "#4F7DE0",
        "Shell": "#4FA66B",
        "Jupyter Notebook": "#E07A2F",
    },
    "dark": {
        "TypeScript": "#A58BFF",
        "JavaScript": "#FFD166",
        "Python": "#8FD3FF",
        "CSS": "#FF806C",
        "HTML": "#FFB073",
        "Java": "#FFC16B",
        "C": "#A79FB8",
        "C++": "#8FB0FF",
        "Shell": "#7CE8C1",
        "Jupyter Notebook": "#FFA76B",
    },
}


def log(msg: str) -> None:
    print(f"[refresh-stats] {msg}", file=sys.stderr)


def request_json(url: str, payload: dict | None = None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "bhumika-profile-readme",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def parse_dt(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def fetch_contributions(now: datetime) -> dict:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required for contribution data")
    start = now - timedelta(days=365)
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays { date contributionCount }
            }
          }
        }
      }
    }
    """
    payload = {
        "query": query,
        "variables": {
            "login": LOGIN,
            "from": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    }
    data = request_json(GRAPHQL, payload)
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    user = data.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GraphQL user not found")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    counts: dict[str, int] = {}
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            counts[day["date"]] = day["contributionCount"]

    # Longest streak inside the window
    longest = 0
    run = 0
    for date_str in sorted(counts):
        if counts[date_str] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    # Current streak: today counts if it has activity, otherwise start from yesterday
    today = now.date()
    cursor = today if counts.get(today.isoformat(), 0) > 0 else today - timedelta(days=1)
    current = 0
    while counts.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= timedelta(days=1)

    return {
        "contributions_1y": int(calendar["totalContributions"]),
        "current_streak": current,
        "longest_streak": longest,
        "window": {"from": start.strftime("%Y-%m-%d"), "to": now.strftime("%Y-%m-%d")},
    }


def fetch_languages_with_retry(full_name: str, attempts: int = 3) -> dict:
    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            return request_json(f"{API}/repos/{full_name}/languages")
        except Exception as exc:  # noqa: BLE001 - network hiccups happen
            last_exc = exc
            time.sleep(1.0 + attempt)
    assert last_exc is not None
    raise last_exc


def fetch_repo_data(now: datetime, prev: dict) -> dict:
    repos = request_json(f"{API}/users/{LOGIN}/repos?per_page=100&type=owner&sort=pushed")
    owned = [
        r
        for r in repos
        if not r.get("fork") and r.get("name", "").lower() != LOGIN.lower() and not r.get("private")
    ]

    lang_bytes: dict[str, int] = defaultdict(int)
    failed: list[str] = []
    for repo in owned:
        if not repo.get("language") or not repo.get("size"):
            continue
        try:
            langs = fetch_languages_with_retry(repo["full_name"])
        except Exception as exc:  # noqa: BLE001
            log(f"languages fetch failed for {repo['name']}: {exc}")
            failed.append(repo["name"])
            continue
        for name, count in langs.items():
            lang_bytes[name] += int(count)

    top_langs: list[dict] = []
    if failed and prev.get("top_languages"):
        # Never publish skewed percentages because one repo request flaked.
        log("keeping previous top_languages until every repo responds")
        top_langs = prev["top_languages"]
    elif lang_bytes:
        top = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
        top_total = sum(v for _, v in top) or 1
        pcts = [round(v * 100 / top_total, 1) for _, v in top]
        if pcts:
            pcts[-1] = round(100 - sum(pcts[:-1]), 1)
        top_langs = [{"name": n, "percent": p} for (n, _), p in zip(top, pcts)]

    latest = None
    pushed_repos = [r for r in owned if r.get("pushed_at")]
    if pushed_repos:
        newest = max(pushed_repos, key=lambda r: r["pushed_at"])
        pushed_at = parse_dt(newest["pushed_at"])
        latest = {
            "repo": newest["name"],
            "pushed_at": newest["pushed_at"],
            "days_ago": max(0, (now - pushed_at).days),
        }

    return {
        "owned_repos": len(owned),
        "top_languages": top_langs,
        "latest_push": latest,
    }


def gather_stats() -> dict:
    now = datetime.now(timezone.utc)
    prev: dict = {}
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as fh:
                prev = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            log(f"could not read previous stats: {exc}")

    stats = dict(prev)
    stats.setdefault("login", LOGIN)
    errors: list[str] = []

    try:
        user = request_json(f"{API}/users/{LOGIN}")
        stats["public_repos"] = int(user["public_repos"])
        stats["followers"] = int(user["followers"])
        stats["name"] = user.get("name") or LOGIN
    except Exception as exc:  # noqa: BLE001
        errors.append(f"profile: {exc}")

    try:
        contrib = fetch_contributions(now)
        stats.update(contrib)
        stats["window_start"] = contrib["window"]["from"]
    except Exception as exc:  # noqa: BLE001
        errors.append(f"contributions: {exc}")

    try:
        repo_data = fetch_repo_data(now, prev)
        stats.update(repo_data)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"repos: {exc}")

    # Sensible first-run defaults so the art can still render if one source failed.
    defaults = {
        "public_repos": 0,
        "followers": 0,
        "contributions_1y": 0,
        "current_streak": 0,
        "longest_streak": 0,
        "window_start": (now - timedelta(days=365)).strftime("%Y-%m-%d"),
        "top_languages": [{"name": "TypeScript", "percent": 100.0}],
        "latest_push": None,
    }
    for key, value in defaults.items():
        stats.setdefault(key, value)

    stats["generated_at"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    stats["generated_date"] = now.strftime("%Y-%m-%d")
    stats["source"] = "GitHub REST + GraphQL API"
    log(f"stats: {json.dumps({k: stats[k] for k in ('public_repos','followers','contributions_1y','current_streak','longest_streak','top_languages','latest_push') if k in stats}, ensure_ascii=False)}")
    if errors:
        log("partial refresh (kept previous values where available): " + "; ".join(errors))
    return stats


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def ago_label(days: int) -> str:
    if days <= 0:
        return "today"
    if days == 1:
        return "1d ago"
    return f"{days}d ago"


def fmt_percent(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value))}%"
    return f"{value:.1f}%"


def fmt_date(iso: str) -> str:
    dt = parse_dt(iso)
    return dt.strftime("%b %-d, %Y · %H:%M UTC") if os.name != "nt" else dt.strftime("%b %d, %Y · %H:%M UTC")


def render_panel(stats: dict, theme: str) -> str:
    dark = theme == "dark"
    if dark:
        P = dict(
            bg="#12101B", ink="#F5F0E6", soft="#A59DB6", faint="#6F6782",
            line="#2A2439", track="#221D30", accent="#B29BFF", accent_ink="#15101F",
            shadow="#07050D", shadow_op="#0.45",
        )
    else:
        P = dict(
            bg="#FBF8F2", ink="#16131D", soft="#6B6478", faint="#9890A3",
            line="#DED5C6", track="#ECE5D9", accent="#5A3BF0", accent_ink="#FFFFFF",
            shadow="#07050D", shadow_op="0.10",
        )
    W, H = 1200, 332
    L, R = 56, 1144
    CW = R - L

    top_langs = stats.get("top_languages") or []
    latest = stats.get("latest_push") or None
    generated = stats.get("generated_at", "")
    try:
        updated_label = fmt_date(generated)
    except Exception:  # noqa: BLE001
        updated_label = generated
    window_start = stats.get("window_start") or (datetime.now(timezone.utc) - timedelta(days=365)).strftime("%Y-%m-%d")
    try:
        since_label = datetime.strptime(window_start, "%Y-%m-%d").strftime("%b %Y")
    except Exception:  # noqa: BLE001
        since_label = "last 12 months"

    s: list[str] = []
    a = s.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">')
    a('<title id="title">Dev Mode — live GitHub specs for Bhumika Jalhotra</title>')
    a(
        '<desc id="desc">Auto-updated from the GitHub API: '
        f"{stats.get('contributions_1y', 0)} contributions in the last 12 months, "
        f"{stats.get('current_streak', 0)} day current streak, {stats.get('longest_streak', 0)} day longest streak, "
        f"{stats.get('public_repos', 0)} public repositories, and top languages "
        + ", ".join(f"{x['name']} {fmt_percent(x['percent'])}" for x in top_langs)
        + ".</desc>"
    )
    a("<defs>")
    a(
        f'<filter id="shadow" x="-10%" y="-20%" width="120%" height="150%">'
        f'<feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="{P["shadow"]}" flood-opacity="{P["shadow_op"]}"/></filter>'
    )
    a("</defs>")
    a("""<style>
      .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.5); opacity: .45; } }
      @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
    </style>""")

    # card
    a(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="26" fill="{P["bg"]}" stroke="{P["line"]}" stroke-width="1.2" filter="url(#shadow)"/>')

    # top bar
    a(f'<rect x="{L}" y="14" width="28" height="28" rx="8" fill="{P["accent"]}"/>')
    a(f'<path d="M {L + 10} 22.5 l -3.6 5.5 l 3.6 5.5 M {L + 18.5} 21.5 l -4 12 M {L + 21.5} 22.5 l 3.6 5.5 l -3.6 5.5" fill="none" stroke="{P["accent_ink"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    tx = L + 40
    a(text_path("mono-semibold", "DEV MODE", tx, 34, 12.5, P["ink"], tracking=1.5))
    tx += text_width("mono-semibold", "DEV MODE", 12.5, 1.5)
    a(text_path("mono", "/ live specs from GitHub", tx, 34, 12.5, P["soft"]))
    # right status
    rt = f"auto-updated {updated_label}"
    rt_w = text_width("mono-medium", rt, 11)
    a(text_path("mono-medium", rt, R, 34, 11, P["soft"], anchor="end"))
    a(f'<circle cx="{R - rt_w - 13:.1f}" cy="30" r="3.5" fill="{LIME}" stroke="{P["ink"]}" stroke-opacity=".2" stroke-width="1" class="pulse"/>')
    a(f'<path d="M{L} 56 H{R}" stroke="{P["line"]}" stroke-width="1"/>')

    # metrics
    cols = [L + i * (CW - 3 * 22) / 4 for i in range(4)]
    col_w = (CW - 3 * 22) / 4
    contrib_caption = f"since {since_label}"
    cur = int(stats.get("current_streak", 0))
    if cur == 0:
        cur_caption = "clean slate today"
    elif cur == 1:
        cur_caption = "day in a row"
    else:
        cur_caption = "days in a row"
    metrics = [
        ("CONTRIBUTIONS · 1Y", str(stats.get("contributions_1y", 0)), "", contrib_caption, P["accent"]),
        ("CURRENT STREAK", str(cur), "days" if cur != 1 else "day", cur_caption, CORAL),
        ("LONGEST STREAK", str(stats.get("longest_streak", 0)), "days", "best run this year", LIME),
        ("PUBLIC REPOS", str(stats.get("public_repos", 0)), "repos", "shipped in public", MINT),
    ]
    for i, (label, value, unit, caption, dotc) in enumerate(metrics):
        x = cols[i]
        if i > 0:
            a(f'<path d="M {x - 12:.1f} 78 V 166" stroke="{P["line"]}" stroke-width="1"/>')
        # label with little colored marker
        a(f'<rect x="{x:.1f}" y="80" width="4" height="11" rx="2" fill="{dotc}"/>')
        a(text_path("mono-semibold", label, x + 11, 90, 10.2, P["soft"], tracking=1.0))
        # value
        v_font, v_size = "sans-bold", 50.0
        max_val_w = col_w - (text_width("serif-italic", unit, 22) + 9 if unit else 0) - 4
        while text_width(v_font, value, v_size, -1.3) > max_val_w and v_size > 28:
            v_size -= 1
        vw = text_width(v_font, value, v_size, -1.3)
        a(text_path(v_font, value, x - 2, 139, v_size, P["accent"] if i == 0 else P["ink"], tracking=-1.3))
        if unit:
            a(text_path("serif-italic", unit, x - 2 + vw + 9, 138, 22, P["soft"], tracking=0.1))
        a(text_path("sans-medium", caption, x, 162, 13.2, P["soft"]))

    # divider
    a(f'<path d="M{L} 184 H{R}" stroke="{P["line"]}" stroke-width="1"/>')

    # languages header
    a(text_path("mono-semibold", "TOP LANGUAGES", L, 213, 10.2, P["soft"], tracking=1.05))
    lw = text_width("mono-semibold", "TOP LANGUAGES", 10.2, 1.05)
    a(text_path("mono", "by code bytes", L + lw + 12, 213, 10.2, P["faint"]))
    if latest:
        repo = latest.get("repo", "—")
        if len(repo) > 24:
            repo = repo[:23] + "…"
        push_txt = f"LAST PUSH → {repo.upper()} · {ago_label(int(latest.get('days_ago', 0))).upper()}"
        a(text_path("mono-semibold", push_txt, R, 213, 10.2, P["soft"], tracking=0.85, anchor="end"))
    else:
        a(text_path("mono-semibold", "LAST PUSH → SOON", R, 213, 10.2, P["soft"], tracking=0.85, anchor="end"))

    # languages grid (2 × 2)
    colors = LANG_COLORS["dark" if dark else "light"]
    col_w2 = (CW - 36) / 2
    for i in range(4):
        col = i % 2
        row = i // 2
        x = L + col * (col_w2 + 36)
        label_y = 244 + row * 45
        bar_y = label_y + 9
        if i < len(top_langs):
            name = top_langs[i]["name"]
            pct = float(top_langs[i]["percent"])
        else:
            name, pct = "—", 0.0
        c = colors.get(name, P["accent"])
        a(f'<circle cx="{x + 4:.1f}" cy="{label_y - 4.5:.1f}" r="4" fill="{c}"/>')
        n_size = fit_size("sans-semibold", name, col_w2 - 74, 14.6, 0.55)
        a(text_path("sans-semibold", name, x + 16, label_y, n_size, P["ink"], tracking=0.1))
        a(text_path("mono-medium", fmt_percent(pct), x + col_w2, label_y, 11.2, P["soft"], anchor="end"))
        a(f'<rect x="{x:.1f}" y="{bar_y}" width="{col_w2:.1f}" height="8" rx="4" fill="{P["track"]}"/>')
        fw = max(10.0, col_w2 * pct / 100)
        a(f'<rect x="{x:.1f}" y="{bar_y}" width="{fw:.1f}" height="8" rx="4" fill="{c}"/>')

    a("</svg>")
    return "\n".join(s) + "\n"


def main() -> None:
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    stats = gather_stats()
    with open(DATA_FILE, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    for theme in ("light", "dark"):
        path = os.path.join(ASSETS, f"devmode-{theme}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_panel(stats, theme))
        log(f"wrote {os.path.relpath(path, ROOT)} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
