#!/usr/bin/env python3
"""Verify Wiki Trivio Employee build integrity."""
import json
import re
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / 'public'

pages = json.loads((PUB / 'content.json').read_text())
nav = json.loads((PUB / 'navigation.json').read_text())
fonts = (PUB / 'fonts.css').read_text()

errors = []
routes = set(pages.keys())

# 1. Verify all nav links resolve to valid routes
nav_routes = []
for panel in nav['panels']:
    for item in panel['items']:
        href = item.get('href')
        if href:
            r = href.lower().rstrip('/') or '/'
            nav_routes.append(r)
            if r not in routes:
                errors.append(f'Nav link {href} missing in content.json')
        open_id = item.get('open')
        if open_id and not any(p['id'] == open_id for p in nav['panels']):
            errors.append(f'Nav panel {open_id} missing')

# 2. Verify assets, internal links, popups, and galleries on every page
asset_re = re.compile(r'/assets/[A-Za-z0-9._-]+')
for asset in set(asset_re.findall(fonts)):
    if not (PUB / asset.lstrip('/')).exists():
        errors.append(f'Missing font asset {asset}')

total_galleries = 0
total_popups = 0
for route, page in pages.items():
    html = page['html']
    css = page['css']
    popups = page.get('popups', {})
    total_popups += len(popups)

    for asset in set(asset_re.findall(html + '\n' + css + '\n' + json.dumps(popups))):
        if not (PUB / asset.lstrip('/')).exists():
            errors.append(f'{route}: missing asset {asset}')

    # Check internal hrefs
    for href in re.findall(r'href="([^"]+)"', html):
        if href.startswith(('http://', 'https://', 'mailto:', 'tel:')):
            continue
        if href.startswith('#'):
            if href not in popups and not href.startswith('#twh-'):
                errors.append(f'{route}: unresolved hash link {href}')
            continue
        target = href.lower().rstrip('/') or '/'
        if target not in routes:
            errors.append(f'{route}: broken internal link {href}')

    # Count galleries and verify their slide JSON & assets
    galleries = re.findall(r"""data-slides=(["'])(.*?)\1""", html, flags=re.S)
    total_galleries += len(galleries)
    for _, raw in galleries:
        slides = json.loads(raw.replace('&quot;', '"').replace('&amp;', '&'))
        if not slides:
            errors.append(f'{route}: empty gallery')
        for s in slides:
            if not (PUB / s['src'].lstrip('/')).exists():
                errors.append(f'{route}: missing gallery slide {s["src"]}')
            for p_item in s.get('popup', []):
                if not (PUB / p_item['src'].lstrip('/')).exists():
                    errors.append(f'{route}: missing gallery popup {p_item["src"]}')

    # Sanity check: no leftover Telegram-bot or S7 Corp or Мониторинг рейсов text
    plain = ' '.join(page.get('text', []))
    for forbidden in ['Telegram-бот', 'S7 Corp', 'Мониторинг рейсов', 'Канал новостей', 'Главный координатор']:
        if forbidden in plain:
            errors.append(f'{route}: unexpected leftover phrase "{forbidden}"')

# 3. Verify complete reading chain from /login through all 18 sections back to /
chain = []
cur = '/login'
seen = set()
while cur != '/' and cur not in seen:
    seen.add(cur)
    chain.append(cur)
    m = re.search(r'class="[^"]*g1771327877437000067[^"]*"[^>]*href="([^"]+)"|href="([^"]+)"[^>]*class="[^"]*g1771327877437000067', pages[cur]['html'])
    if not m:
        errors.append(f'{cur}: missing next-section link')
        break
    cur = (m.group(1) or m.group(2)).lower().rstrip('/') or '/'

if len(chain) != 18 or cur != '/':
    errors.append(f'Broken reading chain: length={len(chain)}, ended at {cur}')

print(f'Verified {len(pages) - 1} unique pages (+ /wiki alias), {len(nav_routes)} menu links, {total_galleries} galleries, {total_popups} popups, reading chain={len(chain)} sections.')
if errors:
    print('ERRORS:')
    for e in errors:
        print(' -', e)
    raise SystemExit(1)
print('ALL CHECKS PASSED.')
