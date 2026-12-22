"""Pictures for promo links in messengers: static/og/promo-<n>-<uk|en>.png, 1200x630.

Title and drawing come from the promo page itself. Run from the repo root after changing a promo title or its drawing
in scenes.py, then run seo_patch.py (it puts the pictures on the pages). Needs Google Chrome.
"""
import pathlib
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

from scenes import art

ROOT = pathlib.Path('.').resolve()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
FONT = lambda fam, f, w, r='': f'@font-face{{font-family:"{fam}";src:url("{(ROOT / "static/fonts" / f).as_uri()}");font-weight:{w};{r}}}'
CSS = (FONT('Dot', 'dseg14-classic-bold.woff2', 700) + FONT('Disp', 'unbounded-900-cyrillic.woff2', 900)
       + FONT('Disp', 'unbounded-900-latin.woff2', 900, 'unicode-range:U+21-7E,U+20B4') + '''
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;position:relative;color:#F2F0EA;background:radial-gradient(circle at 78% 45%,#33191a,#0F1115 58%)}
.l{position:absolute;left:72px;top:64px;font:700 58px Dot;letter-spacing:.08em}.l b{color:#FF3D2E}
h1{position:absolute;left:72px;bottom:72px;width:600px;font:900 66px/1.14 Disp;text-wrap:balance}
.art{position:absolute;right:20px;top:64px;width:680px;height:383px;fill:#F2F0EA;font:900 20px Disp;text-anchor:middle}
[data-a=p-battery]{top:26px}
[data-a=p-weekend]{right:0;-webkit-mask:linear-gradient(90deg,transparent,#000 22%)}''')


def shot(page):
    n, lang = page.parent.name, 'en' if page.parts[0] == 'en' else 'uk'
    h = page.read_text(encoding='utf-8')
    title = re.search(r'<h1[^>]*>(.*?)</h1>', h)[1]
    title = re.sub(r'(?i)\b(до|з|на|up|to|of|in|a) |(?<=\d) (?=₴|грн|UAH)', lambda x: x[0].rstrip() + '\u00a0', title.replace('\u00a0', ' '))
    title = title.replace(' - ', '<br>').replace(': ', ':<br>')  # the line break does the job of the sign
    pic = art(re.search(r'data-a="(p-\w+)"', h)[1])
    out = ROOT / f'static/og/promo-{n}-{lang}.png'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        src = pathlib.Path(t, 'og.html')
        src.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="l">DAXIO<b>.</b></div><h1>{title}</h1>{pic}', encoding='utf-8')
        subprocess.run([CHROME, '--headless=new', f'--user-data-dir={t}/p', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--window-size=1200,630', '--virtual-time-budget=2000', f'--screenshot={out}', src.as_uri()], check=True, capture_output=True, timeout=60)
    return out


if __name__ == '__main__':
    pages = [p for d in ('promos', 'en/promos') for p in sorted(pathlib.Path(d).glob('[0-9]*/index.html'))]
    with ThreadPoolExecutor(4) as pool:
        for f in pool.map(shot, pages):
            print(f.name, f.stat().st_size // 1024, 'KB')
