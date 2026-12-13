"""Render GitHub's contribution calendar. Only dates and counts enter the graphic."""
import datetime as dt
import json
import sys
from pathlib import Path

weeks = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-26:]
assert len(weeks) == 26
days = [[(dt.date.fromisoformat(d["date"]), int(d["contributionCount"]))
         for d in w["contributionDays"]] for w in weeks]
totals = [sum(n for _, n in week) for week in days]
peak = max(1, max(totals))
active = sum(n > 0 for week in days for _, n in week)
end = days[-1][-1][0]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="298" viewBox="0 0 880 298">',
       f'<title>{sum(totals)} contributions on {active} days over 26 weeks</title>',
       '<rect width="880" height="298" fill="#101b30" rx="16"/>',
       '<g font-family="DejaVu Sans, sans-serif" fill="#eff6ff">',
       f'<text x="30" y="40" font-size="23" font-weight="bold">{sum(totals):,} contributions</text>',
       f'<text x="850" y="39" text-anchor="end" font-size="15" fill="#b2c6df">{active} active days   ·   {days[0][0][0]:%b %d} – {end:%b %d, %Y}</text>']
palette = ['#213450', '#325b93', '#508cce', '#60c9df', '#8df2d2']
for i, week in enumerate(days):
    x = 30 + 32*i
    height = 76*totals[i]/peak
    if totals[i]:
        color = '#ffb56a' if totals[i] == peak else '#71d6da'
        svg.append(f'<rect x="{x}" y="{144-height:.1f}" width="21" height="{height:.1f}" rx="3" fill="{color}"/>')
    if totals[i] == peak:
        svg.append(f'<text x="{x+10}" y="62" text-anchor="middle" font-size="12">{peak}</text>')
    for j, (date, count) in enumerate(week):
        color = palette[sum(count >= n for n in (1, 3, 6, 10))]
        svg.append(f'<rect x="{x}" y="{158+j*13}" width="21" height="10" rx="2" fill="{color}"/>')
    if i % 5 == 0:
        svg.append(f'<text x="{min(x,810)}" y="277" font-size="13" fill="#b2c6df">{week[0][0]:%b %d}</text>')
svg.extend(['</g>', '</svg>'])
Path('activity.svg').write_text('\n'.join(svg)+'\n')
