"""Stage 0 SEO patch for daxio-site (static export). Run from repo root. Idempotent."""
import hashlib, json, pathlib, re, subprocess, datetime
from scenes import art

ROOT = pathlib.Path('.')
BASE = 'https://daxio.taxi/'
TODAY = datetime.date.today().isoformat()

DESC = {
    'faq': 'Відповіді про Daxio: як рахується ціна, чи може вона змінитися, пік не більше +30%, очікування, скасування, оплата карткою чи готівкою, безпека.',
    'promos': 'Акції Daxio для пасажирів і водіїв: знижка на першу поїздку, вікенд, замовлення наперед, бонуси водіям.',
    'contacts': "Контакти Daxio: телефон і пошта підтримки, реквізити, як зв'язатися з нами.",
    'support': 'Напишіть у підтримку Daxio: питання про поїздку, оплату, акаунт або роботу водієм.',
    'privacy': 'Політика конфіденційності Daxio: які дані ми збираємо, навіщо, скільки зберігаємо і як їх видалити.',
    'terms': 'Публічна оферта Daxio для пасажирів: умови замовлення, ціна, оплата, скасування і відповідальність.',
    'drivers/terms': 'Умови для водіїв-партнерів Daxio: комісія, виплати, вимоги до авто і документів, бонуси.',
    'drivers/consent': 'Згода водія Daxio на обробку персональних даних: які дані, мета, строки, права.',
    'drivers/rental-agreement': "Типовий договір оренди електромобіля Daxio для водія: оплата, страхування, обов'язки сторін.",
    'account/delete': 'Як видалити акаунт Daxio і що відбувається з вашими даними після видалення.',
    'payment/return': 'Оплату оброблено. Поверніться в застосунок Daxio.',
    'en/faq': 'Answers about Daxio: how the price is calculated, whether it can change, peak capped at +30%, waiting, cancellation, card or cash, safety.',
    'en/promos': 'Daxio promos for riders and drivers: first ride discount, weekend, booking ahead, driver bonuses.',
    'en/contacts': 'Daxio contacts: support phone and email, company details, how to reach us.',
    'en/support': 'Write to Daxio support: questions about a ride, payment, your account or driving with Daxio.',
    'en/privacy': 'Daxio privacy policy: what data we collect, why, how long we keep it and how to delete it.',
    'en/terms': 'Daxio public offer for riders: booking terms, price, payment, cancellation and liability.',
    'en/drivers/terms': 'Daxio driver partner terms: commission, payouts, car and document requirements, bonuses.',
    'en/drivers/consent': 'Daxio driver consent to personal data processing: what data, purpose, retention, rights.',
    'en/drivers/rental-agreement': 'Daxio electric car rental agreement template for drivers: payments, insurance, duties of both sides.',
    'en/account/delete': 'How to delete your Daxio account and what happens to your data afterwards.',
}
# pages where «» and – are also normalised (marketing copy; legal texts keep their quotes)
MARKETING = re.compile(r'^(en/)?(|drivers|faq|promos(/\d+)?|contacts|support)$')
NOINDEX = {'payment/return'}


def key(p):
    return str(p.parent).replace('\\', '/').strip('.').strip('/')


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


def fix_dashes(s):
    return s.replace(' — ', ' - ').replace('—', '-')


def fix_text_quotes(html):
    """«» -> "" and – -> - in text nodes only (not inside tags or <script>)."""
    out, pos = [], 0
    for m in re.finditer(r'<script\b.*?</script>|<[^>]+>', html, flags=re.S):
        out.append(html[pos:m.start()].replace('«', '"').replace('»', '"').replace('–', '-'))
        tag = m.group(0)
        if tag.startswith('<script') and 'application/ld+json' in tag:
            head, body = re.match(r'(<script[^>]*>)(.*)</script>', tag, flags=re.S).groups()
            norm = lambda v: (v.replace('«', '"').replace('»', '"').replace('–', '-') if isinstance(v, str)
                              else [norm(x) for x in v] if isinstance(v, list)
                              else {k: norm(x) for k, x in v.items()} if isinstance(v, dict) else v)
            tag = head + json.dumps(norm(json.loads(body)), ensure_ascii=False) + '</script>'
        elif not tag.startswith('<script'):
            tag = tag.replace('–', '-')  # attributes: en dash only, quotes would break them
        out.append(tag)
        pos = m.end()
    out.append(html[pos:].replace('«', '"').replace('»', '"').replace('–', '-'))
    return ''.join(out)


pages = sorted(ROOT.glob('**/index.html'))
urls = {}
for p in pages:
    k = key(p)
    h = p.read_text(encoding='utf-8')
    en = k == 'en' or k.startswith('en/')
    if k in DESC:
        h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(DESC[k])}">', h)
    desc = re.search(r'<meta name="description" content="([^"]*)">', h).group(1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', h)
    h = re.sub(r'(<meta property="og:title" content="[^"]*?) — ', r'\1 · ', h)
    img = BASE + ('static/og/daxio-en.png' if en else 'static/og/daxio-uk.png')
    if promo := re.fullmatch(r'(?:en/)?promos/(\d+)', k):  # own picture from og_promos.py; the hash makes messengers fetch a new one
        f = f'static/og/promo-{promo[1]}-{"en" if en else "uk"}.png'
        img = f'{BASE}{f}?v={hashlib.md5((ROOT / f).read_bytes()).hexdigest()[:8]}'
        h = re.sub(r'<meta property="og:image(:\w+)?" content="[^"]*">(<meta name="twitter:card"[^>]*>)?\n?', '', h)
    if 'og:image' not in h:
        tags = (f'<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200">'
                f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">')
        h = h.replace('<meta property="og:locale"', tags + '\n<meta property="og:locale"', 1)
    if k in NOINDEX and 'name="robots"' not in h:
        h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex">', 1)
    h = re.sub(r'<svg class="art[^"]*" data-a="([\w-]+)".*?</svg>', lambda x: art(x[1]), h, flags=re.S)
    if 'motion.js' not in h:
        h = h.replace('</head>', '<script src="/static/website/motion.js" defer></script>\n</head>', 1)
    if not k.endswith('faq'):  # build_fact_pages finds its FAQ entries by exact text
        h = re.sub(r'(\d) (₴|грн\b|UAH\b)', '\\1\u00a0\\2', h)  # a price never breaks across lines
    for a in ('site.css', 'motion.js'):  # content hash: returning visitors never mix new HTML with cached old styles
        v = hashlib.md5((ROOT / 'static/website' / a).read_bytes()).hexdigest()[:8]
        h = re.sub(rf'/static/website/{re.escape(a)}(\?v=\w+)?"', f'/static/website/{a}?v={v}"', h)
    cyr = '<link rel="preload" href="/static/fonts/unbounded-900-cyrillic.woff2" as="font" type="font/woff2" crossorigin>'
    lat = cyr.replace('cyrillic', 'latin')
    if lat not in h:  # English headings need only the latin file
        h = h.replace(cyr, lat if en else cyr + '\n' + lat, 1)
    h = fix_dashes(h)
    if MARKETING.match(k):
        h = fix_text_quotes(h)
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, flags=re.S):
        json.loads(s)  # every JSON-LD block must still parse
    p.write_text(h, encoding='utf-8')
    if k not in NOINDEX:
        urls[k] = BASE + (k + '/' if k else '')

# sitemap with uk/en alternates
def alt(k):
    return k[3:] if k.startswith('en/') else ('' if k == 'en' else None)

rows = []
for k, u in urls.items():
    uk_k = alt(k) if (k == 'en' or k.startswith('en/')) else k
    en_k = 'en' if uk_k == '' else 'en/' + uk_k
    links = ''
    if uk_k in urls and en_k in urls:
        links = (f'<xhtml:link rel="alternate" hreflang="uk" href="{urls[uk_k]}"/>'
                 f'<xhtml:link rel="alternate" hreflang="en" href="{urls[en_k]}"/>'
                 f'<xhtml:link rel="alternate" hreflang="x-default" href="{urls[uk_k]}"/>')
    rows.append(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod>{links}</url>')
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n', encoding='utf-8')

(ROOT / 'robots.txt').write_text(
    'User-agent: *\nContent-Signal: search=yes, ai-input=yes\nAllow: /\nDisallow: /payment/\n\n'
    'Sitemap: https://daxio.taxi/sitemap.xml\n', encoding='utf-8')
print(len(pages), 'pages,', len(urls), 'in sitemap')
