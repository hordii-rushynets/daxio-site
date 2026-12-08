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


def page(path, title, og_title, desc, body):
    url = f'https://daxio.taxi/{path}'
    h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', SHELL)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h)
    h = re.sub(r'<link rel="alternate" hreflang="uk".*?x-default" href="[^"]*">', '', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(og_title)}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">', h)
    h = re.sub(r'<a class="lang" href="[^"]*"[^>]*>EN</a>', '', h)
    h = re.sub(r'<main>.*</main>', f'<main>{body}</main>', h, flags=re.S)
    assert '—' not in h, path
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
<li>Пік: коли поруч мало вільних авто, ціна зростає, але не більше ніж на {PEAK}%. Більшої надбавки в Daxio немає.</li>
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
     prices)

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
<h2>Комісія в Daxio</h2>
<ul>
<li>Своє авто: 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. З кожних 200 ₴ лишається до 190 ₴.</li>
<li>Авто Daxio (електромобіль в оренду): 1-9 поїздок за день 5%, 10-14 поїздок 3%, 15-19 поїздок 2%, від 20 поїздок 1%. Оренда окремо, витрат на газ немає.</li>
<li>Чайові повністю ваші, збору за виведення коштів немає.</li>
</ul>
<h2>Як ми рахували</h2>
<p>Пробіг ~{KM} км за 2000 ₴ виручки, витрата газу 10 л на 100 км, ціна газу ~60 ₴ за літр, знос ~2 ₴ за км. Ваші цифри можуть відрізнятися: підставте свої витрати замість наших.</p>
<p class="label">Джерела: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон 4903-IX, ст. 178-1 ПКУ</a> · <a href="https://forbes.ua/innovations/borotba-za-vodiiv-u-kievi-tarifi-na-taksi-uklon-zrosli-na-14-seredniy-chek-bolt-na-3-5-shcho-shtovkhae-tsinu-vgoru-01102025-33032">Forbes Україна, 01.10.2025 (комісії до 25%)</a></p>
<p><a class="btn" href="/drivers/">Стати водієм Daxio</a> <a class="btn ghost" href="/drivers/terms/">Умови для водіїв</a></p>
</div></section>'''
page('drivers/earnings/', 'Скільки лишається водію таксі з 2000 ₴ за зміну · Daxio', 'Скільки лишається водію з 2000 ₴ за зміну',
     f'Модель зміни таксиста: з 2000 ₴ після комісії 20%, податку 10% з 2027 року, газу і зносу лишається ~{left(20)} ₴, з комісією 5% ~{left(5)} ₴. Станом на {AS_OF}.',
     earn)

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
<p><a href="/static/og/daxio-uk.png">Банер 1200x630 (укр.)</a> · <a href="/static/og/daxio-en.png">Banner 1200x630 (EN)</a>. Назву пишемо «Daxio», не «Daxio Taxi».</p>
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
