# -*- coding: utf-8 -*-
"""Generate local SVG stat cards for the profile README (stdlib only)."""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

API = "https://api.github.com"
BG = "#0d1117"
CARD = "#0d1117"
BORDER = "#30363d"
MUTED = "#8b949e"
TEXT = "#e6edf3"
CYAN = "#22d3ee"
PURPLE = "#a855f7"

LANG_COLORS = {
    "Python": "#3776AB",
    "JavaScript": "#F7DF1E",
    "TypeScript": "#3178C6",
    "EJS": "#A91E50",
    "Shell": "#89E051",
    "CSS": "#663399",
    "HTML": "#E34F26",
    "PowerShell": "#5391FE",
    "Dockerfile": "#2496ED",
    "Fluent": "#6B7280",
    "Pug": "#A86454",
}


def get(url: str, token: str | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "profile-stats"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read()


def get_json(url: str, token: str | None):
    return json.loads(get(url, token))


def parse_contributions_html(html: str) -> dict[date, int]:
    dates = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"', html)
    tips = re.findall(r"<tool-tip[^>]*>(.*?)</tool-tip>", html, re.S)
    counts: dict[date, int] = {}
    for raw, tip in zip(dates, tips):
        m = re.match(r"\s*(\d+|No)\s+contribution", tip)
        n = 0 if not m or m.group(1) == "No" else int(m.group(1))
        counts[date.fromisoformat(raw)] = n
    return counts


def parse_contributions(user: str, token: str | None) -> dict[date, int]:
    today = date.today()
    start = today - timedelta(days=364)
    url = (
        f"https://github.com/users/{user}/contributions"
        f"?from={start.isoformat()}&to={today.isoformat()}"
    )
    return parse_contributions_html(get(url).decode("utf-8", "replace"))


def streaks(counts: dict[date, int]) -> tuple[int, int]:
    days = sorted(counts)
    longest = cur = 0
    prev = None
    for d in days:
        if counts[d] > 0:
            cur = cur + 1 if prev == d - timedelta(days=1) else 1
            longest = max(longest, cur)
        else:
            cur = 0
        prev = d
    today = date.today()
    current = 0
    probe = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
    while counts.get(probe, 0) > 0:
        current += 1
        probe -= timedelta(days=1)
    return current, longest


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stats_svg(total: int, repos: int, stars: int, langs: int, longest: int, since: str) -> str:
    w, h = 460, 220
    cells = [
        ("РЕПОЗИТОРИИ", str(repos)),
        ("ЗВЁЗДЫ", str(stars)),
        ("ЯЗЫКИ", str(langs)),
        ("НА GITHUB", since),
    ]
    parts = []
    for i, (label, value) in enumerate(cells):
        x = 258 + (i % 2) * 100
        y = 92 + (i // 2) * 66
        parts.append(
            f'<text x="{x}" y="{y}" font-size="26" font-weight="700" fill="{TEXT}">{value}</text>'
            f'<text x="{x}" y="{y + 17}" font-size="10" letter-spacing="1.2" fill="{MUTED}">{label}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Статистика is2a4c">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="{w-2}" height="3" rx="1.5" fill="url(#edge)" opacity="0.9"/>
  <text x="28" y="38" font-size="11" letter-spacing="2.4" fill="{MUTED}">СТАТИСТИКА</text>
  <text x="28" y="112" font-size="58" font-weight="800" fill="url(#g)">{total}</text>
  <text x="28" y="136" font-size="12" fill="{MUTED}">контрибуций за последний год</text>
  <line x1="28" y1="156" x2="432" y2="156" stroke="{BORDER}"/>
  <text x="28" y="184" font-size="11" letter-spacing="1.2" fill="{MUTED}">ЛУЧШАЯ СЕРИЯ</text>
  <text x="28" y="205" font-size="18" font-weight="600" fill="{TEXT}">{longest} дн. подряд</text>
  {''.join(parts)}
</svg>'''


def langs_svg(totals: Counter) -> str:
    w, h = 460, 250
    grand = sum(totals.values()) or 1
    items = totals.most_common(6)
    rows = []
    y = 74
    for name, size in items:
        pct = size / grand * 100
        color = LANG_COLORS.get(name, "#8b949e")
        bar_w = max(3.0, 372 * pct / 100)
        rows.append(
            f'<text x="28" y="{y}" font-size="12" fill="{TEXT}">{esc(name)}</text>'
            f'<text x="432" y="{y}" font-size="12" fill="{MUTED}" text-anchor="end">{pct:.1f}%</text>'
            f'<rect x="28" y="{y + 8}" width="404" height="6" rx="3" fill="#21262d"/>'
            f'<rect x="28" y="{y + 8}" width="{bar_w:.1f}" height="6" rx="3" fill="{color}"/>'
        )
        y += 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Языки">
  <defs><linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/>
  </linearGradient></defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="{w-2}" height="3" rx="1.5" fill="url(#edge)" opacity="0.9"/>
  <text x="28" y="38" font-size="11" letter-spacing="2.4" fill="{MUTED}">ЯЗЫКИ</text>
  <text x="28" y="58" font-size="11" fill="{MUTED}">по объёму кода в публичных репозиториях</text>
  {''.join(rows)}
</svg>'''


def heatmap_svg(counts: dict[date, int]) -> str:
    days = sorted(counts)
    if not days:
        return ""
    first = days[0] - timedelta(days=(days[0].weekday() + 1) % 7)
    last = days[-1]
    weeks = ((last - first).days // 7) + 1
    cell, gap = 12, 3
    left, top = 40, 54
    w = left + weeks * (cell + gap) + 24
    h = top + 7 * (cell + gap) + 54
    level = lambda n: 0 if n == 0 else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 6 else 4
    palette = ["#161b22", "#4c1d95", "#7c3aed", "#a855f7", "#22d3ee"]
    cells = []
    for d in days:
        idx = (d - first).days
        col, row = idx // 7, idx % 7
        x = left + col * (cell + gap)
        y = top + row * (cell + gap)
        lv = level(counts[d])
        tip = f'{counts[d]} — {d.strftime("%d.%m.%Y")}'
        cells.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{palette[lv]}">'
            f"<title>{tip}</title></rect>"
        )
    months, seen = [], set()
    for d in days:
        key = (d.year, d.month)
        if key not in seen:
            seen.add(key)
            col = (d - first).days // 7
            months.append(
                f'<text x="{left + col * (cell + gap)}" y="{top - 10}" font-size="10" fill="{MUTED}">'
                f'{["янв","фев","мар","апр","май","июн","июл","авг","сен","окт","ноя","дек"][d.month-1]}</text>'
            )
    weekdays = []
    for row, name in [(0, "пн"), (2, "ср"), (4, "пт")]:
        weekdays.append(
            f'<text x="{left - 8}" y="{top + row * (cell + gap) + 10}" font-size="9" fill="{MUTED}" '
            f'text-anchor="end">{name}</text>'
        )
    legend_x = w - 24 - 5 * (cell + 2)
    legend = "".join(
        f'<rect x="{legend_x + i * (cell + 2)}" y="{h - 26}" width="{cell}" height="{cell}" rx="3" fill="{palette[i]}"/>'
        for i in range(5)
    )
    total = sum(counts.values())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Активность за год">
  <defs><linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{PURPLE}"/><stop offset="100%" stop-color="{CYAN}"/>
  </linearGradient></defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="{w-2}" height="3" rx="1.5" fill="url(#edge)" opacity="0.9"/>
  <text x="24" y="30" font-size="11" letter-spacing="2.4" fill="{MUTED}">АКТИВНОСТЬ ЗА ГОД</text>
  <text x="{w-24}" y="30" font-size="11" fill="{MUTED}" text-anchor="end">{total} контрибуций</text>
  {''.join(months)}
  {''.join(weekdays)}
  {''.join(cells)}
  <text x="{legend_x - 30}" y="{h - 16}" font-size="10" fill="{MUTED}" text-anchor="end">меньше</text>
  {legend}
  <text x="{legend_x + 5 * (cell + 2) + 8}" y="{h - 16}" font-size="10" fill="{MUTED}">больше</text>
</svg>'''


def typing_svg(lines: list[str]) -> str:
    w, h = 820, 64
    step = 12 / len(lines)
    parts = []
    for i, line in enumerate(lines):
        begin = i * step
        values = f"0;1;1;0;0"
        k = min(0.08, step / 12 - 0.02)
        times = f"0;{k:.3f};{step/12 - k:.3f};{step/12:.3f};1"
        parts.append(
            f'<text class="l" x="410" y="39" font-size="21" font-weight="600" fill="{CYAN}" '
            f'text-anchor="middle" opacity="0" font-family="JetBrains Mono, Consolas, monospace">'
            f'{esc(line)}<animate attributeName="opacity" values="{values}" keyTimes="{times}" '
            f'dur="12s" begin="{begin}s" repeatCount="indefinite"/></text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Чем я занимаюсь">
  <rect x="0" y="0" width="{w}" height="{h}" fill="none"/>
  {''.join(parts)}
  <rect x="410" y="22" width="10" height="22" fill="{PURPLE}" opacity="0.9">
    <animate attributeName="opacity" values="0.9;0.9;0;0;0.9" keyTimes="0;0.45;0.5;0.95;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
</svg>'''


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="is2a4c")
    ap.add_argument("--out", default="assets")
    ap.add_argument("--cache", default=None, help="offline data directory")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    totals: Counter = Counter()
    if args.cache:
        cache = Path(args.cache)
        user = json.loads((cache / "user.json").read_text(encoding="utf-8"))
        repos = json.loads((cache / "repos.json").read_text(encoding="utf-8"))
        owned = [r for r in repos if not r["fork"]]
        raw = (cache / "languages-raw.txt").read_text(encoding="utf-8")
        for block in raw.split("=== ")[1:]:
            try:
                data = json.loads(block[block.index("{"):block.rindex("}") + 1])
            except Exception:
                continue
            totals.update(data)
        counts = parse_contributions_html((cache / "contrib.html").read_text(encoding="utf-8"))
    else:
        user = get_json(f"{API}/users/{args.user}", token)
        repos = get_json(f"{API}/users/{args.user}/repos?per_page=100&type=owner", token)
        owned = [r for r in repos if not r["fork"]]
        for r in owned:
            for lang, size in get_json(f"{API}/repos/{args.user}/{r['name']}/languages", token).items():
                totals[lang] += size
        counts = parse_contributions(args.user, token)
    current, longest = streaks(counts)
    total = sum(counts.values())
    stars = sum(r["stargazers_count"] for r in repos)
    langs = len({r["language"] for r in owned if r["language"]})

    since_year = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00")).year
    since = f"с {since_year}"
    (out / "stats.svg").write_text(
        stats_svg(total, len(repos), stars, langs, longest, since), encoding="utf-8"
    )
    (out / "langs.svg").write_text(langs_svg(totals), encoding="utf-8")
    (out / "heatmap.svg").write_text(heatmap_svg(counts), encoding="utf-8")
    (out / "typing.svg").write_text(
        typing_svg(
            [
                "Пишу ботов для Telegram, MAX и Discord",
                "Делаю инструменты для Claude Code",
                "Автоматизирую Windows, Proxmox и рутину",
                "Превращаю повторяющееся в один клик",
            ]
        ),
        encoding="utf-8",
    )
    print(f"contributions={total} current_streak={current} longest={longest} repos={len(owned)} stars={stars}")


if __name__ == "__main__":
    main()
