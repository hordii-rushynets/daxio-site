"""SEO stage 1: fact pages (/prices/, /drivers/earnings/) + FAQ additions.

Pages reuse the shell (head, header, footer) of /terms/ so the site style stays as is.
Fares are computed with the dispatch formula (services/dispatch/dispatch/pricing.py compute_fare)
and the live tariffs read on AS_OF. Re-run after a tariff change: python3 tools/build_fact_pages.py
Text rule: no long dashes, no city or country names.
"""
import html, json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
AS_OF = '8 грудня 2026'
# class: (pickup/base, per km, per min, min fare), from core Tariff on AS_OF
TARIFF = {'Стандарт': (45, 13.5, 1.8, 80), 'Комфорт': (55, 17, 2.2, 110)}
LONG_KM, LONG_PCT, PEAK, NIGHT = 10, 20, 30, 10
TRIPS = [(3, 10), (5, 14), (8, 20), (12, 26), (20, 35), (30, 45)]  # km, minutes (daytime city traffic)


def fare(cls, km, mins, mult=1.0):
    base, per_km, per_min, min_fare = TARIFF[cls]
    far = max(0, km - LONG_KM)
    raw = base + per_km * (km - far) + per_km * (1 - LONG_PCT / 100) * far + per_min * mins
    return math.floor(max(min_fare, raw) * mult + 0.5)


def uah(x):
    return f'{x:g}'.replace('.', ',')


SHELL = (ROOT / 'terms/index.html').read_text(encoding='utf-8')
EN_SHELL = (ROOT / 'en/terms/index.html').read_text(encoding='utf-8')


def night(text):
    """Street scene: a car drives in and its headlights light the text (static/website/motion.js, site.css)."""
    return (f'<div class="night"><p>{text}</p><div class="ev" aria-hidden="true">'
            '<img src="/static/website/ev.webp" alt="" width="960" height="352" loading="lazy" decoding="async">'
            '<i class="w"></i><i class="w"></i><i class="stop"></i><i class="beam"></i><i class="lamp"></i></div></div>')


# page -> line in the headlights; blog pages without an own line get the rider one
STREET = {
    'prices/': f"5 км Стандартом: {fare('Стандарт', 5, 14)} ₴",
    'prices/peak/': f'Пік: не більше +{PEAK}%',
    'drivers/earnings/': 'До 190 ₴ з кожних 200 ₴ ваші',
    'drivers/tax-2027/': 'Податок 2027: 10% з усієї суми',
    'drivers/start/': '5 кроків до першої поїздки',
    'blog/fop-chy-10-vidsotkiv-2027/': 'До 190 ₴ з кожних 200 ₴ ваші',
    'blog/yak-pochaty-pratsyuvaty-v-taksi/': 'До 190 ₴ з кожних 200 ₴ ваші',
    'en/prices/': f"5 km in Standard: {fare('Стандарт', 5, 14)} UAH",
    'en/drivers/earnings/': 'Up to 190 of every 200 UAH is yours',
}


def street(path, body):
    """Fact pages: scene before the first h2. Blog: right before the last call to action."""
    text = STREET.get(path) or ('Ціну видно до замовлення' if path.startswith('blog/') else '')
    at = body.rfind('<div class="card dark cta">') if path.startswith('blog/') else body.find('<h2')
    return body[:at] + night(text) + '\n' + body[at:] if text and at > 0 else body


def page(path, title, og_title, desc, body, alt=None):
    """alt = path of the other-language version (uk <-> en), adds hreflang and the UK/EN switch."""
    body = street(path, body)
    en = path.startswith('en/')
    url = f'https://daxio.taxi/{path}'
    h = EN_SHELL if en else SHELL
    h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h)
    hl = ''
    if alt:
        uk, enu = (f'https://daxio.taxi/{alt}', url) if en else (url, f'https://daxio.taxi/{alt}')
        hl = (f'<link rel="alternate" hreflang="uk" href="{uk}"><link rel="alternate" hreflang="en" href="{enu}">'
              f'<link rel="alternate" hreflang="x-default" href="{uk}">')
    h = re.sub(r'<link rel="alternate" hreflang="uk".*?x-default" href="[^"]*">', hl, h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(og_title)}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">', h)
    sw = ''
    if alt:
        sw = (f'<a class="lang" href="https://daxio.taxi/{alt}" hreflang="uk" lang="uk">UK</a>' if en else
              f'<a class="lang" href="https://daxio.taxi/{alt}" hreflang="en" lang="en">EN</a>')
    h = re.sub(r'<a class="lang" href="[^"]*"[^>]*>(EN|UK)</a>', sw, h)
    h = re.sub(r'<main>.*</main>', f'<main>{body}</main>', h, flags=re.S)
    assert '—' not in h and '«' not in body and '»' not in body, path
    out = ROOT / path / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h, encoding='utf-8')


def table(head, rows):
    th = ''.join(f'<th>{c}</th>' for c in head)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


# ---------- /prices/ ----------
s5 = fare('Стандарт', 5, 14)
rows = [[f'{km} км, ~{m} хв'] + sum(([f'{fare(c, km, m)} ₴', f'{fare(c, km, m, 1 + PEAK / 100)} ₴'] for c in TARIFF), [])
        for km, m in TRIPS]
tariff_li = ''.join(
    f'<li><b>{c}:</b> подача {uah(b)} ₴ + {uah(k)} ₴ за км + {uah(mn)} ₴ за хвилину в дорозі, мінімальна поїздка {uah(mf)} ₴.</li>'
    for c, (b, k, mn, mf) in TARIFF.items())
prices = f'''<section><div class="wrap legal">
<h1>Скільки коштує таксі Daxio</h1>
<p class="lead">Поїздка на 5 км (близько 14 хвилин) у класі Стандарт коштує {s5} ₴, а в години пік не більше {fare('Стандарт', 5, 14, 1.3)} ₴. Точну суму застосунок показує до замовлення, і після замовлення вона не змінюється.</p>
<p class="label">Дані станом на {AS_OF}. Приклади вдень, без опцій і промокодів.</p>
<h2>Приклади цін</h2>
{table(['Поїздка', 'Стандарт', 'пік, до', 'Комфорт', 'пік, до'], rows)}
<p>Вночі (23:00-6:00) до ціни додається 10%. Надбавка в пік і нічна надбавка разом не перевищують +43%: наприклад, 5 км Стандартом вночі в пік коштуватимуть не більше {fare('Стандарт', 5, 14, 1.43)} ₴.</p>
<h2>З чого складається ціна</h2>
<ul>{tariff_li}
<li>Після {LONG_KM} км кожен наступний кілометр на {LONG_PCT}% дешевший, тому довгі поїздки не дорожчають пропорційно.</li>
<li>Пік: коли поруч мало вільних авто, ціна зростає, але не більше ніж на {PEAK}%. Більшої надбавки в Daxio немає. Докладніше: <a href="/prices/peak/">Чому таксі дорожчає в пік</a>.</li>
<li>Далека подача: якщо найближче вільне авто далі ніж за 3 км, додається 5 ₴ за кожен наступний кілометр, не більше 40 ₴. Ця сума вже входить у ціну, яку ви бачите до замовлення.</li>
</ul>
<h2>Що може додатися до ціни</h2>
<ul>
<li>Очікування: 3 хвилини безкоштовно, далі 3 ₴ за кожну розпочату хвилину, не більше 60 ₴ за поїздку.</li>
<li>Скасування: безкоштовно протягом 2 хвилин після того, як водій прийняв замовлення, пізніше 40 ₴.</li>
<li>Проміжна зупинка: 20 ₴, до 2 зупинок.</li>
<li>Опції: дитяче крісло 50 ₴, тварина 40 ₴, великий багаж 30 ₴. Тиха поїздка безкоштовно.</li>
</ul>
<h2>Як ми рахували</h2>
<p>Приклади пораховані за тією ж формулою, що й у застосунку: подача + кілометри + хвилини в дорозі, але не менше мінімальної поїздки. Час у дорозі взято для звичайного денного руху. Реальна ціна залежить від маршруту й заторів, тому орієнтуйтеся на суму в застосунку.</p>
<p><a class="btn" href="/#download">Завантажити застосунок</a> <a class="btn ghost" href="/faq/">Часті питання</a></p>
</div></section>'''
page('prices/', 'Скільки коштує таксі Daxio: приклади цін · Daxio', 'Скільки коштує таксі Daxio',
     f'Приклади цін Daxio: 5 км Стандартом {s5} ₴, у пік не більше +30%. Тарифи, нічна надбавка, очікування, скасування, опції. Станом на {AS_OF}.',
     prices, alt='en/prices/')

# ---------- /drivers/earnings/ ----------
REV, KM, GAS, WEAR = 2000, 100, 600, 200
TAX = REV * 10 // 100
def left(pct, tax=TAX):
    return REV - REV * pct // 100 - tax - GAS - WEAR
model = [['Виручка за зміну', f'{REV} ₴'],
         ['Комісія сервісу 20%', f'-{REV * 20 // 100} ₴'],
         ['Податок 10% з усієї суми (з 01.01.2027, водій без ФОП)', f'-{TAX} ₴'],
         [f'Газ: ~{KM} км, 10 л на 100 км по ~60 ₴', f'-{GAS} ₴'],
         ['Шини, масло, гальма: ~2 ₴ за км', f'-{WEAR} ₴'],
         ['<b>Лишається водію</b>', f'<b>{left(20)} ₴</b>']]
by_pct = [[f'{p}%' + note, f'{left(p)} ₴'] for p, note in
          [(25, ''), (20, ''), (12, ' (Daxio, своє авто)'), (10, ' (Daxio, від 50 поїздок на тиждень)'), (5, ' (Daxio, від 100 поїздок на тиждень)')]]
earn = f'''<section><div class="wrap legal">
<h1>Скільки лишається водію таксі з 2000 ₴ за зміну</h1>
<p class="lead">З 2000 ₴ виручки на своєму авто після комісії 20%, податку, газу і зносу лишається близько {left(20)} ₴. З комісією 5% лишилось би {left(5)} ₴. Найбільше забирає не комісія, а пальне.</p>
<p class="label">Розрахунок станом на {AS_OF}. Це модель для порівняння, а не середній заробіток.</p>
<h2>Модель однієї зміни</h2>
{table(['Стаття', 'Сума'], model)}
<p>Щоб наїздити 2000 ₴, водій проїжджає близько {KM} км разом з дорогою до пасажирів, яку ніхто не оплачує. Тому витрати на газ і знос ростуть разом з виручкою.</p>
<h2>Як комісія змінює результат</h2>
<p>Усе, крім комісії, у списку однакове для будь-якого сервісу. Комісію водій обирає сам, коли обирає сервіс. Комісія сервісів таксі буває від 5 до 25%.</p>
{table(['Комісія', 'Лишається з 2000 ₴'], by_pct)}
<h2>Податок з 1 січня 2027 року</h2>
<ul>
<li>За законом 4903-IX з 01.01.2027 платформа сама утримує податок з виплат водію: 10% (у межах 834 мінімальних зарплат доходу за рік, понад це 23%).</li>
<li>Податок рахують з усієї суми, яку заплатив пасажир, разом з комісією сервісу, а не з того, що дійшло до водія.</li>
<li>Водію, зареєстрованому на платформі як ФОП, платформа податок не утримує: ФОП сплачує свій єдиний податок сам.</li>
</ul>
<p>Докладніше з прикладом: <a href="/drivers/tax-2027/">Податок для водіїв таксі з 2027 року</a>.</p>
<h2>Комісія в Daxio</h2>
<ul>
<li>Своє авто: 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. З кожних 200 ₴ лишається до 190 ₴.</li>
<li>Авто Daxio (електромобіль в оренду): 1-9 поїздок за день 5%, 10-14 поїздок 3%, 15-19 поїздок 2%, від 20 поїздок 1%. Оренда окремо, витрат на газ немає.</li>
<li>Чайові повністю ваші, збору за виведення коштів немає.</li>
</ul>
<h2>Як ми рахували</h2>
<p>Пробіг ~{KM} км за 2000 ₴ виручки, витрата газу 10 л на 100 км, ціна газу ~60 ₴ за літр, знос ~2 ₴ за км. Ваші цифри можуть відрізнятися: підставте свої витрати замість наших.</p>
<p class="label">Джерела: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон 4903-IX, ст. 178-1 ПКУ</a> · <a href="https://forbes.ua/innovations/borotba-za-vodiiv-u-kievi-tarifi-na-taksi-uklon-zrosli-na-14-seredniy-chek-bolt-na-3-5-shcho-shtovkhae-tsinu-vgoru-01102025-33032">Forbes Україна, 01.10.2025 (комісії до 25%)</a></p>
<p><a class="btn" href="/drivers/start/">Як стати водієм</a> <a class="btn ghost" href="/drivers/terms/">Умови для водіїв</a></p>
</div></section>'''
page('drivers/earnings/', 'Скільки лишається водію таксі з 2000 ₴ за зміну · Daxio', 'Скільки лишається водію з 2000 ₴ за зміну',
     f'Модель зміни таксиста: з 2000 ₴ після комісії 20%, податку 10% з 2027 року, газу і зносу лишається ~{left(20)} ₴, з комісією 5% ~{left(5)} ₴. Станом на {AS_OF}.',
     earn, alt='en/drivers/earnings/')

# ---------- /press/ ----------
press = f"""<section><div class="wrap legal">
<h1>Daxio для медіа</h1>
<p class="lead">Daxio це сервіс таксі, де ціна відома до замовлення, надбавка в пік не більше {PEAK}%, а водію лишається до 190 ₴ з кожних 200 ₴.</p>
<p class="label">Факти станом на {AS_OF}.</p>
<h2>Головне</h2>
<ul>
<li>Ціна фіксується в момент замовлення і змінюється лише якщо пасажир змінить маршрут, додасть зупинку або водій чекатиме довше 3 безкоштовних хвилин.</li>
<li>Надбавка в пік не більше +{PEAK}%, вночі (23:00-6:00) +{NIGHT}%. Приклади цін: <a href="/prices/">Скільки коштує таксі Daxio</a>.</li>
<li>Оплата карткою, Apple Pay, Google Pay або готівкою. SOS 112 і посилання на поїздку для близьких.</li>
<li>Водії на своєму авто: комісія 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. Оренда електромобілів Daxio з комісією від 1%.</li>
<li>Розрахунок для водіїв з урахуванням податку з 2027 року: <a href="/drivers/earnings/">Скільки лишається водію з 2000 ₴ за зміну</a>.</li>
<li>Застосунок зараз у закритому тестуванні на Android та iPhone.</li>
</ul>
<h2>Зображення</h2>
<p><a href="/static/og/daxio-uk.png">Банер 1200x630 (укр.)</a> · <a href="/static/og/daxio-en.png">Banner 1200x630 (EN)</a>. Назву пишемо "Daxio", не "Daxio Taxi".</p>
<h2>Контакти для медіа</h2>
<p>Гордій-Юрій Рушинець, засновник. Телефон +380 93 303 16 41. Або <a href="/support/">напишіть нам</a>.</p>
</div></section>"""
page('press/', 'Daxio для медіа: факти, цифри, контакти · Daxio', 'Daxio для медіа',
     f'Daxio для медіа: ціна відома до замовлення, пік не більше +30%, водію до 190 ₴ з 200 ₴. Факти, зображення, контакти. Станом на {AS_OF}.',
     press)

# ---------- FAQ additions ----------
faq_p = ROOT / 'faq/index.html'
f = faq_p.read_text(encoding='utf-8')
NEW_RIDER = [
    ('Скільки коштує таксі Daxio?', f'Поїздка на 5 км у класі Стандарт коштує близько {s5} ₴, мінімальна поїздка 80 ₴. Точну ціну застосунок показує до замовлення. Більше прикладів на сторінці <a href="/prices/">Скільки коштує таксі Daxio</a>.'),
    ('Наскільки дорожчає таксі в години пік?', f'Не більше ніж на {PEAK}%. Вночі (23:00-6:00) діє окрема надбавка 10%. Ціну з усіма надбавками видно до замовлення.'),
]
NEW_DRIVER = [
    ('Скільки лишається водію з 2000 ₴ за зміну?', f'На своєму авто з комісією 20% після податку, газу і зносу лишається близько {left(20)} ₴, з комісією Daxio 12% близько {left(12)} ₴, з 5% близько {left(5)} ₴. Розрахунок на сторінці <a href="/drivers/earnings/">Скільки лишається водію з 2000 ₴</a>.'),
    ('Чи утримує платформа податок з водія з 2027 року?', 'Так. За законом 4903-IX з 01.01.2027 платформа утримує 10% з усієї суми поїздки, якщо водій не зареєстрований на платформі як ФОП. Водію-ФОП податок не утримують: він сплачує єдиний податок сам.'),
]
f = f.replace('<summary>Чи потрібен ФОП?</summary><div class="a">Так, водії працюють як ФОП і самі сплачують податки. Зареєструватися можна онлайн у "Дії"; якщо маєте питання - напишіть у підтримку.</div>',
              '<summary>Чи потрібен ФОП?</summary><div class="a">ФОП рекомендований, але не обов\'язковий. З 01.01.2027 платформа утримує 10% з виплат водіям без ФОП, а водію-ФОП не утримує. Зареєструватися можна онлайн у "Дії"; якщо маєте питання, напишіть у підтримку.</div>')
def qa(q, a):
    return f'<details class="q"><summary>{q}</summary><div class="a">{a}</div></details>'
for q, a in NEW_RIDER:
    if q not in f:
        f = f.replace('<details class="q"><summary>Як замовити поїздку?', qa(q, a) + '<details class="q"><summary>Як замовити поїздку?', 1)
for q, a in NEW_DRIVER:
    if q not in f:
        f = f.replace('<details class="q"><summary>Хто може стати водієм?', qa(q, a) + '<details class="q"><summary>Хто може стати водієм?', 1)
# FAQPage JSON-LD mirrors the visible questions
m = re.search(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "FAQPage".*?)</script>', f, flags=re.S)
data = json.loads(m.group(1))
have = {e['name'] for e in data['mainEntity']}
strip = lambda s: re.sub(r'<[^>]+>', '', s)
for q, a in NEW_RIDER + NEW_DRIVER:
    if q not in have:
        data['mainEntity'].append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}})
for e in data['mainEntity']:
    if e['name'] == 'Чи потрібен ФОП?':
        e['acceptedAnswer']['text'] = strip(re.search(r'<summary>Чи потрібен ФОП\?</summary><div class="a">(.*?)</div>', f).group(1))
f = f.replace(m.group(1), json.dumps(data, ensure_ascii=False))
assert '—' not in f
faq_p.write_text(f, encoding='utf-8')
print('ok', s5, left(20), left(12), left(5))

# ---------- ФОП is recommended, not required (founder 2026-12-01) ----------
FOP = {
    'drivers/index.html': [
        ('<li>Реєстрація ФОП (можна онлайн у "Дії")</li>', '<li>ФОП бажано, але не обов\'язково (можна онлайн у "Дії")</li>'),
        ('<div class="a">Так, водії працюють як ФОП і самі сплачують податки. Зареєструватися можна онлайн у "Дії"; якщо маєте питання - напишіть у підтримку.</div>',
         '<div class="a">ФОП рекомендований, але не обов\'язковий. З 01.01.2027 платформа утримує 10% з виплат водіям без ФОП, а водію-ФОП не утримує. Зареєструватися можна онлайн у "Дії"; якщо маєте питання, напишіть у підтримку.</div>'),
    ],
    'en/drivers/index.html': [
        ('<li>Registered sole proprietor (FOP), can be done online in Diia</li>', '<li>Sole proprietor (FOP) recommended, not required (online in Diia)</li>'),
        ('<div class="a">Yes, drivers work as sole proprietors (FOP) and pay their own taxes. You can register online in Diia; contact support if you have questions.</div>',
         '<div class="a">Recommended, not required. From 1 January 2027 the platform withholds 10% from payouts to drivers without FOP status and withholds nothing from FOP drivers. You can register online in Diia; contact support if you have questions.</div>'),
    ],
}
for rel, pairs in FOP.items():
    p = ROOT / rel
    t = p.read_text(encoding='utf-8')
    for old, new in pairs:
        t = t.replace(old, new)
    p.write_text(t, encoding='utf-8')

# ---------- internal links to the fact pages ----------
LINKS = {
    'index.html': [('<div class="sec-h"><h2>Як ми рахуємо ціну</h2></div>',
                    '<div class="sec-h"><h2>Як ми рахуємо ціну</h2><a class="label" href="/prices/">Приклади цін →</a></div>')],
    'drivers/index.html': [('<div class="sec-h"><h2>Чому з Daxio</h2></div>',
                            '<div class="sec-h"><h2>Чому з Daxio</h2><a class="label" href="/drivers/earnings/">Скільки лишається з 2000 ₴ →</a></div>')],
}
for rel, pairs in LINKS.items():
    p = ROOT / rel
    t = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if new not in t:
            t = t.replace(old, new)
    p.write_text(t, encoding='utf-8')
FOOT_OLD = '<span class="label">Сервіс</span><a href="/drivers/">Стати водієм</a>'
PRESS_OLD = '<a href="/contacts/">Контакти</a></div>'
PRESS_NEW = '<a href="/contacts/">Контакти</a><a href="/press/">Для медіа</a></div>'
FOOT_NEW = FOOT_OLD + '<a href="/prices/">Ціни</a><a href="/drivers/earnings/">Заробіток водія</a>'
for p in ROOT.glob('**/index.html'):
    t = p.read_text(encoding='utf-8')
    if FOOT_OLD in t and FOOT_NEW not in t:
        t = t.replace(FOOT_OLD, FOOT_NEW)
    if PRESS_OLD in t and PRESS_NEW not in t:
        t = t.replace(PRESS_OLD, PRESS_NEW)
    p.write_text(t, encoding='utf-8')

# ---------- /prices/peak/ ----------
PEAK_TRIPS = [(3, 10), (5, 14), (8, 20), (12, 26)]
peak_rows = [[f'{km} км'] + [f"{fare('Стандарт', km, m, k)} ₴" for k in (1, 1 + NIGHT / 100, 1 + PEAK / 100, 1.43)]
             for km, m in PEAK_TRIPS]
peak = f'''<section><div class="wrap legal">
<h1>Чому таксі дорожчає в пік і на скільки</h1>
<p class="lead">Таксі дорожчає в пік, коли замовлень більше, ніж вільних авто поруч: надбавка допомагає швидше знайти водія. У Daxio надбавка в пік не більше +{PEAK}%, вночі +{NIGHT}%, а разом не більше +43%. Поїздка на 5 км у класі Стандарт коштує {s5} ₴, у пік не більше {fare('Стандарт', 5, 14, 1 + PEAK / 100)} ₴.</p>
<p class="label">Дані станом на {AS_OF}.</p>
<h2>Коли буває пік</h2>
<ul>
<li>Ранок буднього дня, коли всі їдуть на роботу, і вечір, коли повертаються.</li>
<li>Дощ, сніг і мороз: пішки йти не хочеться, замовлень стає більше.</li>
<li>Свята, вечір п'ятниці й суботи, кінець концертів і матчів.</li>
<li>Місця, де всі виходять одночасно: вокзал після прибуття потяга, торговий центр перед закриттям.</li>
</ul>
<h2>Скільки коштує поїздка в пік у Daxio</h2>
{table(['Поїздка, Стандарт', 'звичайно', 'вночі', 'пік, до', 'пік вночі, до'], peak_rows)}
<p>Це максимум. Здебільшого надбавка менша або її немає зовсім. Ціну з усіма надбавками застосунок показує до замовлення.</p>
<h2>Чи може ціна змінитися після замовлення</h2>
<p>Ні. Ціна фіксується в момент замовлення і змінюється, лише якщо ви змінили маршрут, додали зупинку або водій чекав довше 3 безкоштовних хвилин. Якщо пік почався, поки ви їдете, ваша ціна не росте.</p>
<h2>Як заплатити менше в пік</h2>
<ul>
<li>Подивіться ціну до замовлення: вона вже з надбавкою, без сюрпризів наприкінці.</li>
<li>Зачекайте 10-15 хвилин. Пік часто спадає так само швидко, як почався.</li>
<li>Відійдіть від людного місця на сусідню вулицю: там вільних авто може бути більше.</li>
<li>Оберіть Стандарт замість Комфорту, якщо їдете без багажу.</li>
</ul>
<p><a class="btn" href="/prices/">Усі приклади цін</a> <a class="btn ghost" href="/faq/">Часті питання</a></p>
</div></section>'''
page('prices/peak/', 'Чому таксі дорожчає в пік і на скільки · Daxio', 'Чому таксі дорожчає в пік і на скільки',
     f'Чому таксі дорожчає в пік і як заплатити менше. У Daxio пік не більше +{PEAK}%, вночі +{NIGHT}%, ціна фіксується при замовленні. Станом на {AS_OF}.',
     peak)

# ---------- /drivers/tax-2027/ ----------
COM20, COM12 = REV * 20 // 100, REV * 12 // 100
tax_rows = [['Ставка в межах 834 мінімальних зарплат доходу за рік', '10%'],
            ['Ставка з суми понад цей поріг', '23% (через річну декларацію)'],
            ['Військовий збір', 'не сплачується окремо'],
            ['З якої суми', 'уся сума за поїздки разом з комісією і зборами сервісу'],
            ['Хто сплачує до бюджету', 'сервіс як податковий агент, щомісяця'],
            ['З якої дати', '1 січня 2027 року']]
tax_ex = [['Виручка за зміну', f'{REV} ₴', f'{REV} ₴'],
          ['Комісія сервісу', f'-{COM20} ₴ (20%)', f'-{COM12} ₴ (12%)'],
          ['Податок 10% з усієї суми', f'-{TAX} ₴', f'-{TAX} ₴'],
          ['<b>Водію до витрат на пальне</b>', f'<b>{REV - COM20 - TAX} ₴</b>', f'<b>{REV - COM12 - TAX} ₴</b>']]
tax = f'''<section><div class="wrap legal">
<h1>Податок для водіїв таксі з 2027 року</h1>
<p class="lead">З 1 січня 2027 року сервіс таксі сам утримує з водія 10% податку з усієї суми поїздок, разом з комісією сервісу. Зі зміни на 2000 ₴ це {TAX} ₴. Військовий збір окремо не сплачується, а водію, зареєстрованому на платформі як ФОП, податок не утримують.</p>
<p class="label">Станом на {AS_OF}.</p>
<p>За текстом Закону 4903-IX від 09.06.2026 (нова стаття 178-1 Податкового кодексу). Це пояснення, а не податкова консультація.</p>
<h2>Головне в цифрах</h2>
{table(['Що', 'Як'], tax_rows)}
<h2>Приклад: зміна на 2000 ₴</h2>
{table(['', 'Комісія 20%', 'Комісія 12% (Daxio)'], tax_ex)}
<p>Податок однаковий: {TAX} ₴ з 2000 ₴ за будь-якої комісії. Тому різниця між сервісами для водія тепер лише в комісії. Повний розрахунок з пальним і зносом: <a href="/drivers/earnings/">Скільки лишається водію з 2000 ₴ за зміну</a>.</p>
<h2>Чому податок рахують з усієї суми</h2>
<p>За пунктом 178-1.2 базою оподаткування є винагорода водія разом з будь-якими зборами, комісіями і податками, які утримав сервіс. Тобто 10% рахують не з того, що дійшло водію, а з того, що заплатив пасажир.</p>
<h2>Умови для ставки 10%</h2>
<ul>
<li>Водій є резидентом України.</li>
<li>Має рахунок в українському банку або платіжній установі, повідомив його сервісу і розраховується через нього.</li>
<li>Не наймає працівників для цієї роботи.</li>
<li>Працює через сервіс, зареєстрований у податковій як оператор платформи.</li>
</ul>
<p>Якщо умову порушено, ставка 10% втрачається щонайменше до кінця року: дохід декларується, а податок рахується за ставкою 23% з вирахуванням уже утриманого.</p>
<h2>Водії-ФОП</h2>
<ul>
<li>Якщо водій зареєстрований на платформі як самозайнята особа (ФОП), сервіс податок не утримує (пункт 178-1.11). ФОП сплачує свій єдиний податок сам.</li>
<li>Дохід через платформи враховується в ліміт доходу для єдиного податку (пункт 292.17).</li>
</ul>
<h2>Що робити водію вже зараз</h2>
<ul>
<li>Порахувати свою зміну з податком: підставте свою виручку і витрати.</li>
<li>Вирішити, чи реєструватися як ФОП. Зробити це можна онлайн у "Дії".</li>
<li>Порівнювати сервіси за комісією: податок і пальне для всіх однакові.</li>
</ul>
<p class="label">Джерело: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон України 4903-IX від 09.06.2026</a>, стаття 178-1 і пункт 167.6 Податкового кодексу в його редакції.</p>
<p><a class="btn" href="/drivers/start/">Як стати водієм Daxio</a> <a class="btn ghost" href="/drivers/earnings/">Розрахунок зміни</a></p>
</div></section>'''
page('drivers/tax-2027/', 'Податок для водіїв таксі з 2027 року: 10% з усієї суми · Daxio', 'Податок для водіїв таксі з 2027 року',
     f'З 01.01.2027 сервіс таксі утримує з водія 10% з усієї суми поїздок разом з комісією, зі зміни на 2000 ₴ це {TAX} ₴. ФОП, поріг 834 мінімалки, 23%. Станом на {AS_OF}.',
     tax)

# ---------- /drivers/start/ ----------
start = f'''<section><div class="wrap legal">
<h1>Як стати водієм таксі на своєму авто</h1>
<p class="lead">Щоб возити пасажирів з Daxio на своєму авто, потрібні вік від 23 років, посвідчення категорії B зі стажем від 2 років, паспорт або ID-картка і чинна автоцивілка. Заявка подається в застосунку водія, перевірка зазвичай займає 1-2 робочі дні.</p>
<p class="label">Умови станом на {AS_OF}.</p>
<h2>Вимоги до водія</h2>
<ul>
<li>Вік від 23 років.</li>
<li>Посвідчення водія категорії B, стаж від 2 років.</li>
<li>Паспорт або ID-картка.</li>
<li>ФОП бажано, але не обов'язково (про податок нижче).</li>
</ul>
<h2>Вимоги до авто</h2>
<ul>
<li>4-5 дверей, технічно справне, в охайному стані.</li>
<li>Чинний поліс автоцивілки (ОСЦПВ).</li>
</ul>
<h2>5 кроків до першої поїздки</h2>
<ol>
<li>Встановіть застосунок водія Daxio і увійдіть за номером телефону.</li>
<li>Оберіть "Своє авто" і заповніть анкету.</li>
<li>Завантажте фото паспорта або ID-картки і посвідчення водія (JPG, PNG або PDF до 10 МБ), дані авто і поліс.</li>
<li>Дочекайтеся перевірки: зазвичай 1-2 робочі дні. Статус видно в застосунку, а якщо заявку відхилено, ви побачите причину і зможете подати її знову.</li>
<li>Виходьте на лінію, коли зручно: графік ви обираєте самі.</li>
</ol>
<h2>Скільки лишається водію</h2>
<p>Комісія Daxio на своєму авто 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. З кожних 200 ₴ лишається до 190 ₴. Чайові повністю ваші, збору за виведення коштів немає. Зі зміни на 2000 ₴ з комісією 12% після податку, газу і зносу лишається близько {left(12)} ₴: <a href="/drivers/earnings/">повний розрахунок</a>.</p>
<h2>Чи потрібен ФОП</h2>
<p>Ні, але з 1 січня 2027 року сервіс утримує 10% податку з усієї суми поїздок у водіїв без ФОП. Водію, зареєстрованому на платформі як ФОП, податок не утримують: він сплачує єдиний податок сам. Докладніше: <a href="/drivers/tax-2027/">Податок для водіїв таксі з 2027 року</a>.</p>
<h2>Немає свого авто</h2>
<p>Можна орендувати електромобіль Daxio: тижнева оренда від 3500 ₴, комісія з поїздок від 1%, витрат на пальне немає. Моделі й ціни на <a href="/drivers/">сторінці для водіїв</a>.</p>
<p><a class="btn" href="/drivers/">Стати водієм Daxio</a> <a class="btn ghost" href="/drivers/terms/">Умови для водіїв</a></p>
</div></section>'''
page('drivers/start/', 'Як стати водієм таксі на своєму авто: вимоги і кроки · Daxio', 'Як стати водієм таксі на своєму авто',
     'Як стати водієм таксі на своєму авто: вік від 23 років, категорія B і стаж від 2 років, автоцивілка, перевірка 1-2 дні. Комісія 12%, до 190 ₴ з 200 ₴.',
     start)

# ---------- EN: /en/prices/ ----------
en_rows = [[f'{km} km, ~{m} min'] + sum(([f'{fare(c, km, m)} UAH', f'{fare(c, km, m, 1 + PEAK / 100)} UAH'] for c in TARIFF), [])
           for km, m in TRIPS]
EN_CLS = {'Стандарт': 'Standard', 'Комфорт': 'Comfort'}
en_tariff = ''.join(
    f'<li><b>{EN_CLS[c]}:</b> pickup {uah(b)} UAH + {uah(k)} UAH per km + {uah(mn)} UAH per minute of the ride, minimum fare {uah(mf)} UAH.</li>'
    for c, (b, k, mn, mf) in TARIFF.items())
en_prices = f'''<section><div class="wrap legal">
<h1>How much a Daxio ride costs</h1>
<p class="lead">A 5 km ride (about 14 minutes) in Standard costs {s5} UAH, and at peak times no more than {fare('Стандарт', 5, 14, 1.3)} UAH. The app shows the exact price before you book, and it does not change after booking.</p>
<p class="label">As of 8 December 2026. Daytime examples, without options or promo codes.</p>
<h2>Price examples</h2>
{table(['Ride', 'Standard', 'peak, up to', 'Comfort', 'peak, up to'], en_rows)}
<p>At night (23:00-6:00) 10% is added. Peak and night surcharges together never exceed +43%: a 5 km Standard ride at night during peak costs at most {fare('Стандарт', 5, 14, 1.43)} UAH.</p>
<h2>What the price is made of</h2>
<ul>{en_tariff}
<li>After {LONG_KM} km every further kilometre is {LONG_PCT}% cheaper, so long rides do not get proportionally more expensive.</li>
<li>Peak: when few cars are free nearby the price goes up, but by no more than {PEAK}%. Daxio has no higher surcharge.</li>
<li>Far pickup: if the nearest free car is more than 3 km away, 5 UAH is added per extra kilometre, up to 40 UAH. This is already included in the price you see before booking.</li>
</ul>
<h2>What can be added</h2>
<ul>
<li>Waiting: 3 minutes free, then 3 UAH per started minute, up to 60 UAH per ride.</li>
<li>Cancellation: free within 2 minutes after the driver accepts, later 40 UAH.</li>
<li>Extra stop: 20 UAH, up to 2 stops.</li>
<li>Options: child seat 50 UAH, pet 40 UAH, large luggage 30 UAH. Quiet ride is free.</li>
</ul>
<h2>How we calculated</h2>
<p>The examples use the same formula as the app: pickup + kilometres + minutes of the ride, but not less than the minimum fare. Ride time is for normal daytime traffic. The real price depends on the route and traffic, so rely on the amount in the app.</p>
<p><a class="btn" href="/en/#download">Get the app</a> <a class="btn ghost" href="/en/faq/">FAQ</a></p>
</div></section>'''
page('en/prices/', 'How much a Daxio ride costs: price examples · Daxio', 'How much a Daxio ride costs',
     f'Daxio price examples: 5 km in Standard {s5} UAH, peak capped at +30%. Tariffs, night surcharge, waiting, cancellation, options. As of 8 December 2026.',
     en_prices, alt='prices/')

# ---------- EN: /en/drivers/earnings/ ----------
en_model = [['Revenue per shift', f'{REV} UAH'],
            ['Service commission 20%', f'-{REV * 20 // 100} UAH'],
            ['Tax 10% of the full amount (from 1 Jan 2027, driver without FOP)', f'-{TAX} UAH'],
            [f'Gas: ~{KM} km, 10 l per 100 km at ~60 UAH', f'-{GAS} UAH'],
            ['Tyres, oil, brakes: ~2 UAH per km', f'-{WEAR} UAH'],
            ['<b>Left for the driver</b>', f'<b>{left(20)} UAH</b>']]
en_pct = [[f'{p}%' + note, f'{left(p)} UAH'] for p, note in
          [(25, ''), (20, ''), (12, ' (Daxio, own car)'), (10, ' (Daxio, from 50 rides a week)'), (5, ' (Daxio, from 100 rides a week)')]]
en_earn = f'''<section><div class="wrap legal">
<h1>How much a taxi driver keeps from 2000 UAH per shift</h1>
<p class="lead">From 2000 UAH of revenue in your own car, after a 20% commission, tax, gas and wear, about {left(20)} UAH is left. With a 5% commission it would be {left(5)} UAH. Fuel takes more than the commission.</p>
<p class="label">As of 8 December 2026.</p>
<p>This is a model for comparison, not average earnings.</p>
<h2>One shift model</h2>
{table(['Item', 'Amount'], en_model)}
<p>To make 2000 UAH a driver covers about {KM} km, including unpaid driving to pick up riders. So gas and wear grow together with revenue.</p>
<h2>How the commission changes the result</h2>
<p>Everything except the commission is the same for any service. The driver chooses the commission by choosing the service. Taxi service commissions range from 5 to 25%.</p>
{table(['Commission', 'Left from 2000 UAH'], en_pct)}
<h2>Tax from 1 January 2027</h2>
<ul>
<li>Under Law 4903-IX, from 1 January 2027 the platform itself withholds 10% tax from driver income (up to 834 minimum wages of income a year, 23% above that). No separate military levy.</li>
<li>The tax is calculated on the full amount paid by the rider, including the service commission, not on what reaches the driver.</li>
<li>Drivers registered on the platform as sole proprietors (FOP) have no tax withheld: they pay their single tax themselves.</li>
</ul>
<h2>Daxio commission</h2>
<ul>
<li>Own car: 12%, from 50 rides a week 10%, from 100 rides 5%. Up to 190 UAH of every 200 UAH stays with you.</li>
<li>Daxio car (electric car rental): 1-9 rides a day 5%, 10-14 rides 3%, 15-19 rides 2%, from 20 rides 1%. Rent is separate, no fuel costs.</li>
<li>Tips are fully yours, no withdrawal fee.</li>
</ul>
<h2>How we calculated</h2>
<p>~{KM} km for 2000 UAH of revenue, gas use 10 l per 100 km, gas price ~60 UAH per litre, wear ~2 UAH per km. Your numbers may differ: put in your own costs.</p>
<p class="label">Sources: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Law 4903-IX, Article 178-1 of the Tax Code</a></p>
<p><a class="btn" href="/en/drivers/">Drive with Daxio</a> <a class="btn ghost" href="/en/drivers/terms/">Driver terms</a></p>
</div></section>'''
page('en/drivers/earnings/', 'How much a taxi driver keeps from 2000 UAH per shift · Daxio', 'How much a driver keeps from 2000 UAH per shift',
     f'Taxi driver shift model: from 2000 UAH after a 20% commission, 10% tax from 2027, gas and wear about {left(20)} UAH is left, with a 5% commission about {left(5)} UAH.',
     en_earn, alt='drivers/earnings/')

# ---------- footer links to the new pages ----------
FOOT2_OLD = '<a href="/drivers/earnings/">Заробіток водія</a>'
FOOT2_NEW = FOOT2_OLD + '<a href="/drivers/tax-2027/">Податок 2027</a>'
EN_FOOT_OLD = '<span class="label">Service</span><a href="/en/drivers/">Become a driver</a>'
EN_FOOT_NEW = EN_FOOT_OLD + '<a href="/en/prices/">Prices</a><a href="/en/drivers/earnings/">Driver earnings</a>'
for p in ROOT.glob('**/index.html'):
    t = p.read_text(encoding='utf-8')
    if FOOT2_OLD in t and FOOT2_NEW not in t:
        t = t.replace(FOOT2_OLD, FOOT2_NEW)
    if EN_FOOT_OLD in t and EN_FOOT_NEW not in t:
        t = t.replace(EN_FOOT_OLD, EN_FOOT_NEW)
    p.write_text(t, encoding='utf-8')
print('guide pages ok')
