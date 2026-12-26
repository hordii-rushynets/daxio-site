"""Blog (/blog/): index + posts, same shell and checks as the fact pages.

Importing build_fact_pages re-runs it (idempotent) and gives us page(), fare(), table() and the tariffs.
Run: python3 tools/build_blog.py && python3 tools/seo_patch.py
Writing rules: ~/claude-memory/projects/daxio-taxi/marketing/Blog rules.md
Text rule: no long dashes, no «», no city or country names, no competitor names.
"""
import datetime, json, os, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_fact_pages import ROOT, PEAK, NIGHT, TARIFF, LONG_KM, LONG_PCT, TRIPS, left, page, fare, table, uah  # noqa: E402

# ---- the one switch: after the store release put the store links here and rebuild ----
# App Store: add campaign tokens (?pt=...&ct=blog-<slug>), Google Play: &referrer=utm_source%3Dblog
APP_CTA = ('/#download', 'Отримати доступ до застосунку',
           'Застосунок зараз у закритому тестуванні. Залиште запит, і ми надішлемо посилання для встановлення.')
DRIVER_CTA = ('/drivers/', 'Стати водієм Daxio', '')
TIKTOK = 'https://www.tiktok.com/@daxio.official'

POSTS = []  # dicts, see post()
TODAY = os.environ.get('BLOG_TODAY') or datetime.date.today().isoformat()  # BLOG_TODAY=2026-12-31 previews scheduled posts

SHARE_JS = '''<script>document.querySelectorAll('[data-share]').forEach(b=>b.addEventListener('click',async()=>{
const d={title:document.title,url:location.href};
try{if(navigator.share){await navigator.share(d)}else{await navigator.clipboard.writeText(d.url);b.textContent='Посилання скопійовано'}}catch(e){}}))</script>'''


def cta(title, text, main, soft=None):
    href, label, note = main
    btns = f'<a class="btn" href="{href}">{label}</a>'
    if soft:
        btns += f' <a class="btn ghost" href="{soft[0]}">{soft[1]}</a>'
    note = f'<p class="note">{note}</p>' if note else ''
    return f'<div class="card dark cta"><h2>{title}</h2><p>{text}</p>{btns}{note}</div>'


def share(text):
    return (f'<p>{text}</p><p><button class="btn ghost" type="button" data-share>Надіслати</button> '
            f'<a class="btn ghost" href="{TIKTOK}">Коротко щодня в TikTok</a></p>')


def _plain(x):
    return re.sub(r'<[^>]+>', '', x)


def post(slug, title, desc, date_iso, date_uk, summary, body, faq=(), related=(), crumb=None, updated=None):
    """Register a post. It is rendered at the end (needs prev/next) and only once date_iso <= today."""
    POSTS.append(dict(slug=slug, title=title, desc=desc, date_iso=date_iso, date_uk=date_uk, summary=summary,
                      body=body, faq=faq, related=related, crumb=crumb or title, updated=updated))


def render(i, pub):
    p = pub[i]
    slug, title = p['slug'], p['title']
    url = f'https://daxio.taxi/blog/{slug}/'
    body, toc, n = p['body'], [], 0

    def anchor(m):
        nonlocal n
        n += 1
        toc.append((f'z{n}', m.group(1)))
        return f'<h2 id="z{n}">{m.group(1)}</h2>'
    body = re.sub(r'(?m)^<h2>(.*?)</h2>', anchor, body)
    toc_html = ('<nav class="card toc" aria-label="Зміст"><b>Зміст</b><ol>' +
                ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc + ([('faq', 'Часті питання')] if p['faq'] else [])) +
                '</ol></nav>') if len(toc) >= 3 else ''
    faq_html = ''
    lds = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': title, 'description': p['desc'],
            'datePublished': p['date_iso'], 'dateModified': (p['updated'] or (p['date_iso'],))[0], 'inLanguage': 'uk', 'mainEntityOfPage': url,
            'image': 'https://daxio.taxi/static/og/daxio-uk.png',
            'author': {'@type': 'Organization', 'name': 'Daxio', 'url': 'https://daxio.taxi/'},
            'publisher': {'@type': 'Organization', 'name': 'Daxio', 'url': 'https://daxio.taxi/'}},
           {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
               {'@type': 'ListItem', 'position': 1, 'name': 'Головна', 'item': 'https://daxio.taxi/'},
               {'@type': 'ListItem', 'position': 2, 'name': 'Блог', 'item': 'https://daxio.taxi/blog/'},
               {'@type': 'ListItem', 'position': 3, 'name': p['crumb'], 'item': url}]}]
    if p['faq']:
        faq_html = ('<h2 id="faq">Часті питання</h2>\n' +
                    ''.join(f'<details class="q"><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in p['faq']))
        lds.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': _plain(a)}} for q, a in p['faq']]})
    live = {f"/blog/{x['slug']}/" for x in pub}
    rel = [(h, t) for h, t in p['related'] if not h.startswith('/blog/') or h in live]
    rel_html = ('<h2>Читайте також</h2><ul>' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in rel) + '</ul>') if rel else ''
    nav = []
    if i > 0:
        nav.append(f'<a class="btn ghost" href="/blog/{pub[i - 1]["slug"]}/" rel="prev">← {pub[i - 1]["crumb"]}</a>')
    nav.append('<a class="btn ghost" href="/blog/">Усі статті</a>')
    if i + 1 < len(pub):
        nav.append(f'<a class="btn ghost" href="/blog/{pub[i + 1]["slug"]}/" rel="next">{pub[i + 1]["crumb"]} →</a>')
    upd = f' · оновлено <time datetime="{p["updated"][0]}">{p["updated"][1]}</time>' if p['updated'] else ''
    html = (f'<section><div class="wrap legal">\n<nav class="crumbs" aria-label="breadcrumb"><a href="/">Головна</a> › '
            f'<a href="/blog/">Блог</a> › {p["crumb"]}</nav>\n<h1>{title}</h1>\n'
            f'<p class="note">Daxio · <time datetime="{p["date_iso"]}">{p["date_uk"]}</time>{upd}</p>\n'
            f'{toc_html}\n{body}\n{faq_html}\n{rel_html}\n<p class="pnav">{" ".join(nav)}</p>\n</div></section>\n' +
            ''.join(f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' for ld in lds) + SHARE_JS)
    page(f'blog/{slug}/', f'{title} · Daxio', title, p['desc'], html)


# ---------- passengers: snow ----------
N, S = fare('Стандарт', 5, 14), fare('Стандарт', 5, 25)
NP, SP = fare('Стандарт', 5, 14, 1 + PEAK / 100), fare('Стандарт', 5, 25, 1 + PEAK / 100)
snow_rows = [['Звичайний день, ~14 хв', f'{N} ₴', f'{NP} ₴'], ['Снігопад, ~25 хв', f'{S} ₴', f'{SP} ₴']]
tariff_js = json.dumps({c: list(v) for c, v in TARIFF.items()}, ensure_ascii=False)
opts = ''.join(f'<option>{c}</option>' for c in TARIFF)
ride_calc = f'''<div class="card dark calc" id="calc">
<h2>Порахуйте свою поїздку</h2>
<div class="row"><label>Кілометрів<input id="km" type="number" min="1" max="100" value="5" inputmode="decimal"></label>
<label>Хвилин у дорозі<input id="min" type="number" min="1" max="240" value="25" inputmode="numeric"></label>
<label>Клас<select id="cls">{opts}</select></label></div>
<div class="out"><div>Звичайно<b id="o1">{S} ₴</b></div><div>У пік, не більше<b id="o2">{SP} ₴</b></div><div>Вночі<b id="o3"></b></div></div>
<p class="note">За формулою застосунку, тарифи станом на 8 грудня 2026. Точну суму застосунок показує до замовлення.</p>
<a class="btn" href="{APP_CTA[0]}">{APP_CTA[1]}</a>
</div>
<script>(()=>{{const T={tariff_js},L={LONG_KM},D={LONG_PCT}/100,$=i=>document.getElementById(i);
const f=(c,km,m,k)=>{{const[b,pk,pm,mf]=T[c],far=Math.max(0,km-L),raw=b+pk*(km-far)+pk*(1-D)*far+pm*m;return Math.floor(Math.max(mf,raw)*k+.5)}};
const r=()=>{{const km=+$('km').value||0,m=+$('min').value||0,c=$('cls').value;
$('o1').textContent=f(c,km,m,1)+' ₴';$('o2').textContent=f(c,km,m,1+{PEAK}/100)+' ₴';$('o3').textContent=f(c,km,m,1+{NIGHT}/100)+' ₴'}};
['km','min','cls'].forEach(i=>$(i).addEventListener('input',r));r()}})()</script>'''
snow = f'''<p class="lead">Восьма ранку, сніг іде з ночі. Відкриваєте таксі, а там ціна, ніби вам на інший кінець міста.</p>
<p>Чому так? Бо в снігопад таксі хочуть усі одразу, а машини повзуть. І ці дві речі складаються.</p>
<p>У Daxio 5 км Стандартом у звичайний день коштують {N} ₴. У снігопад, коли та сама дорога займає 25 хвилин замість 14, близько {S} ₴. Навіть у найсильніший пік не більше {SP} ₴. І цю суму ви бачите до замовлення.</p>
<h2>Звідки береться різниця</h2>
<p>Тут дві окремі причини, і їх варто не плутати.</p>
<p><b>Перша: хвилини.</b> Ціна складається з подачі, кілометрів і хвилин у дорозі. Кілометрів не побільшало, а хвилин стало на 11 більше. Це плюс {S - N} ₴. Ніхто нічого не "накручує": стільки ж ви заплатили б у звичайний затор.</p>
<p><b>Друга: пік.</b> Коли замовлень більше, ніж вільних авто поруч, з'являється надбавка. Вона потрібна, щоб водії з сусідніх районів їхали саме до вас, а не стояли там, де тихо. У Daxio ця надбавка не більше +{PEAK}%. Не ×2.</p>
{table(['5 км, Стандарт', 'ціна', 'у пік, не більше'], snow_rows)}
<p>І ще одне. Ціна фіксується в момент замовлення. Якщо затор почнеться вже в дорозі, ваша сума не зросте.</p>
{ride_calc}
<h2>Чому довше чекати машину</h2>
<p>Вільних авто поруч менше, а ті, що є, їдуть до вас повільніше. Частина водіїв узагалі не виїжджає, особливо ті, хто не встиг перевзутися. Тому в снігопад закладайте на 10-15 хвилин більше, ніж зазвичай. Вранці й увечері буднього дня ще трохи.</p>
<h2>Як доїхати без нервів</h2>
<ul>
<li>Замовляйте, поки ще вдома. Виходьте, коли машина вже під'їжджає: перші 3 хвилини очікування безкоштовні.</li>
<li>Вийдіть туди, де розчищено. Водію легше зупинитися на прибраній дорозі, ніж пробиватися у двір із заметами.</li>
<li>Напишіть у коментарі під'їзд або орієнтир. У снігопад номери будинків майже не видно.</li>
<li>Не біжіть до машини по льоду. Водій почекає.</li>
<li>Пристебніться і ззаду. На слизькій дорозі гальмівний шлях довший.</li>
<li>Їдете з дитиною? Додайте дитяче крісло в замовленні (50 ₴).</li>
<li>Надішліть близьким посилання на поїздку, щоб вони бачили, де ви.</li>
</ul>
<h2>А якщо хочеться заплатити менше</h2>
<p>Найпростіше: зачекати 10-15 хвилин. Пік часто спадає так само швидко, як почався. Ще варіант: відійти з людного місця на сусідню вулицю, там вільних машин буває більше. А Комфорт у снігопад потрібен хіба що з великим багажем.</p>
{cta('Daxio скоро у вашому телефоні', f'Ціна до замовлення, пік не більше +{PEAK}%, оплата карткою або готівкою.', APP_CTA, ('/prices/', 'Усі приклади цін'))}
{share('Сніг цієї зими ще буде не раз. Надішліть цю сторінку тому, хто сьогодні ввечері їде додому.')}
<h2>Як ми рахували</h2>
<p class="note">Формула застосунку: подача {TARIFF['Стандарт'][0]} ₴ + {str(TARIFF['Стандарт'][1]).replace('.', ',')} ₴ за км + {str(TARIFF['Стандарт'][2]).replace('.', ',')} ₴ за хвилину в дорозі. Для снігопаду взяли 25 хвилин на 5 км замість 14. Реальний час залежить від заторів. Тарифи станом на 8 грудня 2026. Чому взагалі буває пік: <a href="/prices/peak/">Чому таксі дорожчає в пік і на скільки</a>.</p>'''
post('taksi-v-snihopad', 'Таксі в снігопад: чому дорожче, чому довше чекати і як доїхати без нервів',
     f'Чому таксі в снігопад дорожчає і довше їде. Приклад Daxio: 5 км {N} ₴ звичайно, ~{S} ₴ у снігопад, у пік не більше {SP} ₴. Калькулятор поїздки і 7 порад.',
     '2026-12-09', '9 грудня 2026',
     'Звідки береться різниця в ціні, калькулятор вашої поїздки і 7 порад, як доїхати без нервів.', snow,
     faq=[('Чому таксі в снігопад дорожче?', f'Через дві речі: поїздка триває довше, а хвилини входять у ціну, і з\'являється надбавка в пік, бо замовлень більше, ніж вільних машин. У Daxio надбавка не більше +{PEAK}%.'),
          ('Чи зміниться ціна, якщо в дорозі почнеться затор?', 'Ні. Ціна фіксується в момент замовлення і в дорозі не зростає.'),
          ('Скільки чекати таксі в снігопад?', 'Закладайте на 10-15 хвилин більше, ніж зазвичай, а вранці й увечері буднього дня ще трохи.')],
     related=[('/prices/', 'Скільки коштує таксі Daxio: приклади цін'), ('/prices/peak/', 'Чому таксі дорожчає в пік і на скільки'),
              ('/blog/skilky-koshtuye-1-km-taksi/', 'Скільки коштує 1 км таксі')],
     crumb='Таксі в снігопад')

# ---------- drivers: FOP or 10% ----------
MIN_WAGE, ESV = 9546, 2100.12  # State Budget 2027, law 5119-IX of 10.12.2026, published 24.12.2026
def no_fop(r): return r * 10 / 100
def fop3(r): return r * 6 / 100 + ESV  # 5% single tax + 1% military levy + ESV
def g(x): return f'{x:,.0f}'.replace(',', ' ')
def shifts(n): return f'{n} {"зміни" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "змін"}'
BREAK = round(ESV / 0.04, -2)  # 10% = 6% + ESV
fop_rows = [[f'{g(r)} ₴ ({shifts(n)} по 2000 ₴)', f'{g(no_fop(r))} ₴', f'{g(fop3(r))} ₴',
             'без ФОП' if no_fop(r) < fop3(r) else 'ФОП'] for r, n in [(30000, 15), (44000, 22), (60000, 30)]]
tax_calc = f'''<div class="card dark calc" id="calc">
<h2>Порахуйте свій варіант</h2>
<div class="row"><label>Змін на місяць<input id="sh" type="number" min="1" max="31" value="22" inputmode="numeric"></label>
<label>Виручка за зміну, ₴<input id="rev" type="number" min="100" max="20000" step="100" value="2000" inputmode="numeric"></label></div>
<div class="out"><div>Без ФОП<b id="o1"></b></div><div>ФОП 3 група<b id="o2"></b></div></div>
<p class="verdict" id="v"></p>
<p class="note">Податок на місяць. ФОП: 5% + 1% + ЄСВ {g(ESV)} ₴. Без ФОП: 10%.</p>
<a class="btn" href="{DRIVER_CTA[0]}">{DRIVER_CTA[1]}</a>
</div>
<script>(()=>{{const E={ESV},$=i=>document.getElementById(i),fmt=x=>Math.round(x).toLocaleString('uk-UA')+' ₴';
const r=()=>{{const R=(+$('sh').value||0)*(+$('rev').value||0),a=R*.1,b=R*.06+E;
$('o1').textContent=fmt(a);$('o2').textContent=fmt(b);
$('v').textContent='Виручка '+fmt(R)+' на місяць: '+(a<=b?'без ФОП дешевше на '+fmt(b-a):'ФОП дешевший на '+fmt(a-b))+'.'}};
['sh','rev'].forEach(i=>$(i).addEventListener('input',r));r()}})()</script>'''
fop = f'''<p class="lead">З 1 січня сервіси таксі самі забиратимуть податок з кожної поїздки. І в чатах водіїв зараз одне питання: відкривати ФОП чи ні?</p>
<p>Коротка відповідь: якщо ви виїжджаєте 22 зміни на місяць по 2000 ₴, ФОП не потрібен. Без ФОП податок {g(no_fop(44000))} ₴ на місяць, з ФОП {g(fop3(44000))} ₴. ФОП починає вигравати лише з виручки близько {g(BREAK)} ₴ на місяць.</p>
<p class="note">Станом на 26 грудня 2026. Мінімальна зарплата і ЄСВ за ухваленим Держбюджетом-2027: закон опубліковано 24 грудня. Це пояснення, а не податкова консультація.</p>
<h2>Чому так виходить</h2>
<p>Без ФОП ви платите 10%, і все. Немає виручки, немає податку.</p>
<p>ФОП 3 групи платить менший відсоток, 5% єдиного податку і 1% військового збору. Але ще щомісяця ЄСВ: у 2027 році {g(ESV)} ₴, навіть якщо ви цілий місяць не виїжджали. Ця фіксована сума й з'їдає всю економію, поки виручка невелика.</p>
{table(['Виручка за місяць', 'Без ФОП (10%)', 'ФОП 3 група', 'Дешевше'], fop_rows)}
{tax_calc}
<h2>Що варто знати про 10% без ФОП</h2>
<ul>
<li>Сервіс сам утримує податок і сплачує його. Декларацію подавати не треба.</li>
<li>10% рахують з усієї суми, яку заплатив пасажир, разом з комісією сервісу. Не з того, що дійшло вам.</li>
<li>Військового збору окремо немає.</li>
<li>Ставка діє в межах 834 мінімальних зарплат доходу за рік. Для таксі це недосяжна межа, але з суми понад неї вже 23%.</li>
<li>ЄСВ тут не сплачується, тож у страховий стаж ці місяці не йдуть.</li>
</ul>
<p>Докладніше з прикладом зміни: <a href="/drivers/tax-2027/">Податок для водіїв таксі з 2027 року</a>.</p>
<h2>Коли ФОП все ж має сенс</h2>
<p>Якщо їздите майже щодня і виручка вище {g(BREAK)} ₴ на місяць. Якщо вам важливий стаж для пенсії: ЄСВ іде саме туди. Або якщо ФОП у вас уже є для іншої роботи, тоді дохід з таксі просто додасться до вашого ліміту. Тільки пам'ятайте про квартальну декларацію: сервіс за ФОП нічого не платить.</p>
<p>Є ще ФОП 2 групи з фіксованим податком. Чи можна на ньому працювати через конкретний сервіс таксі, краще уточнити в самому сервісі та в податковій до реєстрації.</p>
<h2>Що важить більше за ФОП</h2>
<p>Чесно? Комісія і пальне. Податок однаковий у будь-якому сервісі, а от комісія буває від 5 до 25%. На зміні в 2000 ₴ різниця між 20% і 5% це 300 ₴. За місяць це більше, ніж уся суперечка про ФОП.</p>
{cta('У Daxio до 190 ₴ з кожних 200 ₴ лишається вам', 'Своє авто: комісія 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. Податок для всіх однаковий, різниця тільки тут.', DRIVER_CTA, ('/drivers/earnings/', 'Розрахунок зміни'))}
{share('Знаєте колегу, який досі вирішує, чи відкривати ФОП? Надішліть йому цю сторінку.')}
<h2>Як ми рахували</h2>
<p class="note">Для обох варіантів податок рахуємо з тієї ж суми, яку заплатили пасажири. ФОП: 5% + 1% від виручки + ЄСВ {g(ESV)} ₴ на місяць (22% від мінімалки {g(MIN_WAGE)} ₴ з 1 січня 2027 року). Без ФОП: 10% від виручки. Джерела: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон 4903-IX, ст. 178-1 і п. 292.17 ПКУ</a> · <a href="https://zakon.rada.gov.ua/laws/show/5119-20">Закон 5119-IX про Держбюджет-2027</a> · <a href="https://7eminar.ua/news/21396-golovni-pokazniki-dlya-buxgaltera-2026-2027-mzp-prozitkovii-minimum-jesv">7eminar: показники на 2027 рік</a> · <a href="https://forbes.ua/innovations/borotba-za-vodiiv-u-kievi-tarifi-na-taksi-uklon-zrosli-na-14-seredniy-chek-bolt-na-3-5-shcho-shtovkhae-tsinu-vgoru-01102025-33032">Forbes Україна, 01.10.2025 (комісії до 25%)</a></p>'''
post('fop-chy-10-vidsotkiv-2027', 'ФОП чи 10% з 2027 року: що вигідніше водію таксі',
     f'Податок водія таксі з 2027 року: без ФОП 10% з усієї суми, ФОП 3 групи 5% + 1% + ЄСВ. ФОП вигідніший лише від ~{g(BREAK)} ₴ виручки на місяць. Калькулятор. Станом на 26 грудня 2026.',
     '2026-12-09', '9 грудня 2026',
     f'Коротка відповідь, таблиця і калькулятор: з якої виручки ФОП стає вигіднішим (~{g(BREAK)} ₴ на місяць).', fop,
     faq=[('З якої виручки ФОП вигідніший за 10%?', f'Приблизно з {g(BREAK)} ₴ виручки на місяць. Нижче цієї суми без ФОП платити менше, бо ФОП щомісяця сплачує ЄСВ навіть без поїздок.'),
          ('Чи треба подавати декларацію, якщо працюю без ФОП?', 'Ні. Сервіс сам утримує 10% і сплачує податок.'),
          ('З якої суми рахують 10%?', 'З усієї суми, яку заплатив пасажир, разом з комісією сервісу, а не з того, що дійшло водію.')],
     related=[('/drivers/tax-2027/', 'Податок для водіїв таксі з 2027 року'), ('/drivers/earnings/', 'Скільки лишається водію з 2000 ₴ за зміну'),
              ('/blog/yak-pochaty-pratsyuvaty-v-taksi/', 'Як почати працювати в таксі')],
     crumb='ФОП чи 10% з 2027 року', updated=('2026-12-26', '26 грудня 2026'))


# ---------- passengers: price of 1 km (scheduled 23.12.2026) ----------
SK, CK = TARIFF['Стандарт'][1], TARIFF['Комфорт'][1]
def per_km(c, km, m): return uah(round(fare(c, km, m) / km, 1))
s5, s2 = fare('Стандарт', 5, 14), fare('Стандарт', 2, 7)
km_rows = [[f'{km} км, ~{m} хв', f'{fare("Стандарт", km, m)} ₴', f'{per_km("Стандарт", km, m)} ₴',
            f'{fare("Комфорт", km, m)} ₴', f'{per_km("Комфорт", km, m)} ₴'] for km, m in [(2, 7)] + TRIPS]
km_calc = f"""<div class="card dark calc" id="calc">
<h2>Порахуйте свою поїздку</h2>
<div class="row"><label>Кілометрів<input id="km" type="number" min="1" max="100" value="5" inputmode="decimal"></label>
<label>Хвилин у дорозі<input id="min" type="number" min="1" max="240" value="14" inputmode="numeric"></label>
<label>Клас<select id="cls">{opts}</select></label></div>
<div class="out"><div>Поїздка<b id="o1"></b></div><div>Виходить за 1 км<b id="o2"></b></div><div>У пік, не більше<b id="o3"></b></div></div>
<p class="note">За формулою застосунку, тарифи станом на 8 грудня 2026. Точну суму застосунок показує до замовлення.</p>
<a class="btn" href="{APP_CTA[0]}">{APP_CTA[1]}</a>
</div>
<script>(()=>{{const T={tariff_js},L={LONG_KM},D={LONG_PCT}/100,$=i=>document.getElementById(i);
const f=(c,km,m,k)=>{{const[b,pk,pm,mf]=T[c],far=Math.max(0,km-L),raw=b+pk*(km-far)+pk*(1-D)*far+pm*m;return Math.floor(Math.max(mf,raw)*k+.5)}};
const r=()=>{{const km=+$('km').value||0,m=+$('min').value||0,c=$('cls').value,p=f(c,km,m,1);
$('o1').textContent=p+' ₴';$('o2').textContent=km?(p/km).toFixed(1).replace('.',',')+' ₴':'';$('o3').textContent=f(c,km,m,1+{PEAK}/100)+' ₴'}};
['km','min','cls'].forEach(i=>$(i).addEventListener('input',r));r()}})()</script>"""
km_tariffs = ''.join(f'<li><b>{c}:</b> подача {uah(b)} ₴ + {uah(k)} ₴ за км + {uah(mn)} ₴ за хвилину в дорозі, але не менше {uah(mf)} ₴ за поїздку.</li>'
                     for c, (b, k, mn, mf) in TARIFF.items())
km = f"""<p class="lead">Бачите в застосунку {s5} ₴ за 5 км і рахуєте в голові: це ж майже {round(s5 / 5)} ₴ за кілометр?</p>
<p>Ні. Кілометр у Daxio коштує {uah(SK)} ₴ у класі Стандарт і {uah(CK)} ₴ у Комфорті. Решта суми це подача і хвилини в дорозі, тому на короткій поїздці кілометр виходить дорожче, а на довгій дешевше.</p>
<p class="note">Тарифи станом на 8 грудня 2026, вдень, без опцій і промокодів.</p>
<h2>Кілометр і ціна за кілометр поїздки</h2>
<p>Ціна поїздки складається з трьох частин:</p>
<ul>{km_tariffs}</ul>
<p>Подачу ви платите один раз, хоч їдете 2 км, хоч 20. Тому, якщо поділити суму поїздки на кілометри, виходить зовсім різна ціна за кілометр:</p>
{table(['Поїздка', 'Стандарт', 'за 1 км', 'Комфорт', 'за 1 км'], km_rows)}
{cta('Ціну видно до замовлення', f'У застосунку Daxio ви бачите суму ще до того, як натиснете кнопку. Пік не більше +{PEAK}%.', APP_CTA, ('/prices/', 'Усі приклади цін'))}
<h2>Чому короткий кілометр дорожчий</h2>
<p>2 км за 7 хвилин коштують {s2} ₴, тобто {per_km('Стандарт', 2, 7)} ₴ за кілометр. Подача {uah(TARIFF['Стандарт'][0])} ₴ ділиться лише на два кілометри.</p>
<p>А ще є мінімальна поїздка: {uah(TARIFF['Стандарт'][3])} ₴ у Стандарті. Дешевше за неї поїздка не буває, навіть якщо їхати один квартал.</p>
<h2>Довга поїздка: після {LONG_KM} км кілометр дешевший</h2>
<p>Кожен кілометр після {LONG_KM}-го на {LONG_PCT}% дешевший: {uah(round(SK * (1 - LONG_PCT / 100), 2))} ₴ замість {uah(SK)} ₴ у Стандарті і {uah(round(CK * (1 - LONG_PCT / 100), 2))} ₴ замість {uah(CK)} ₴ у Комфорті. Тому 30 км коштують не втричі більше за 10 км, а помітно менше.</p>
{km_calc}
<h2>Що може додати до ціни</h2>
<ul>
<li>Пік: коли вільних машин поруч мало, ціна зростає, але не більше ніж на {PEAK}%. Чому так: <a href="/prices/peak/">Чому таксі дорожчає в пік</a>.</li>
<li>Ніч, з 23:00 до 6:00: +{NIGHT}%. Пік і ніч разом не більше +43%.</li>
<li>Очікування: перші 3 хвилини безкоштовно, далі 3 ₴ за кожну розпочату хвилину, не більше 60 ₴.</li>
<li>Додаткова зупинка 20 ₴, опції: дитяче крісло 50 ₴, тварина 40 ₴, великий багаж 30 ₴.</li>
</ul>
<p>Якщо найближча вільна машина далі ніж за 3 км, додається 5 ₴ за кожен зайвий кілометр, але не більше 40 ₴. Це вже є в сумі, яку ви бачите до замовлення.</p>
<h2>Як заплатити менше за кілометр</h2>
<ul>
<li>Їдьте компанією. Ціна за машину, а не за людину, тож на трьох кілометр утричі дешевший.</li>
<li>Якщо ціна зараз з піком, зачекайте 10-15 хвилин. Пік часто спадає так само швидко, як почався.</li>
<li>Стандарт замість Комфорту: різниця {uah(CK - SK)} ₴ на кожному кілометрі.</li>
<li>Замовляйте, поки ще вдома, і виходьте, коли машина під'їжджає: так очікування лишиться безкоштовним.</li>
</ul>
{cta('Daxio скоро у вашому телефоні', f'Кілометр {uah(SK)} ₴, ціна до замовлення, пік не більше +{PEAK}%.', APP_CTA, ('/blog/taksi-v-snihopad/', 'Таксі в снігопад'))}
{share('Хтось із друзів знову сперечається, скільки має коштувати таксі? Надішліть йому цю сторінку.')}
<h2>Як ми рахували</h2>
<p class="note">Формула застосунку: подача + кілометри + хвилини в дорозі, але не менше мінімальної поїздки. Після {LONG_KM} км кілометр на {LONG_PCT}% дешевший. Час у дорозі взяли для звичайного денного руху. Ціну за 1 км поїздки рахуємо як суму поїздки, поділену на кілометри. Тарифи станом на 8 грудня 2026.</p>"""
post('skilky-koshtuye-1-km-taksi', 'Скільки коштує 1 км таксі і чому коротка поїздка виходить дорожче',
     f'Скільки коштує 1 км таксі: у Daxio {uah(SK)} ₴ у Стандарті і {uah(CK)} ₴ у Комфорті. Чому кілометр короткої поїздки дорожчий, таблиця і калькулятор. Станом на 8 грудня 2026.',
     '2026-12-23', '23 грудня 2026',
     f'Кілометр {uah(SK)} ₴, а поїздка на 5 км {s5} ₴: звідки різниця, таблиця ціни за кілометр і калькулятор.', km,
     faq=[('Скільки коштує 1 км таксі в Daxio?', f'{uah(SK)} ₴ у класі Стандарт і {uah(CK)} ₴ у Комфорті, після {LONG_KM} км на {LONG_PCT}% дешевше. До цього додаються подача і хвилини в дорозі.'),
          ('Скільки коштує найкоротша поїздка?', f'Мінімальна поїздка {uah(TARIFF["Стандарт"][3])} ₴ у Стандарті і {uah(TARIFF["Комфорт"][3])} ₴ у Комфорті.'),
          ('Чи дорожчає таксі вночі?', f'Так, з 23:00 до 6:00 додається {NIGHT}%. Разом з піком не більше +43%.'),
          ('Чи може ціна змінитися в дорозі?', 'Ні. Ціна фіксується в момент замовлення. Вона зміниться, лише якщо ви зміните маршрут, додасте зупинку або водій чекатиме довше 3 безкоштовних хвилин.')],
     related=[('/prices/', 'Скільки коштує таксі Daxio: приклади цін'), ('/prices/peak/', 'Чому таксі дорожчає в пік і на скільки'),
              ('/blog/taksi-v-snihopad/', 'Таксі в снігопад: чому дорожче і як доїхати без нервів')],
     crumb='Скільки коштує 1 км таксі')

# ---------- drivers: how to start (scheduled 26.12.2026) ----------
start_rows = [['Виручка за зміну', '2000 ₴'], ['Комісія Daxio 12%', '-240 ₴'],
              ['Податок 10% з усієї суми (з 01.01.2027, без ФОП)', '-200 ₴'],
              ['Газ: ~100 км, 10 л на 100 км по ~60 ₴', '-600 ₴'], ['Шини, масло, гальма: ~2 ₴ за км', '-200 ₴'],
              ['<b>Лишається вам</b>', f'<b>{left(12)} ₴</b>']]
week_calc = f"""<div class="card dark calc" id="calc">
<h2>Порахуйте свій тиждень</h2>
<div class="row"><label>Змін на тиждень<input id="sh" type="number" min="1" max="7" value="5" inputmode="numeric"></label>
<label>Виручка за зміну, ₴<input id="rev" type="number" min="100" max="20000" step="100" value="2000" inputmode="numeric"></label>
<label>Поїздок на тиждень<input id="rides" type="number" min="1" max="400" value="60" inputmode="numeric"></label>
<label>Газ і знос за зміну, ₴<input id="cost" type="number" min="0" max="10000" step="50" value="800" inputmode="numeric"></label></div>
<div class="out"><div>Комісія <span id="pr"></span><b id="o1"></b></div><div>Податок 10%<b id="o2"></b></div><div>Лишається за тиждень<b id="o3"></b></div></div>
<p class="note">Комісія Daxio на своєму авто: 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. Податок 10% з усієї суми для водіїв без ФОП з 01.01.2027.</p>
<a class="btn" href="{DRIVER_CTA[0]}">{DRIVER_CTA[1]}</a>
</div>
<script>(()=>{{const $=i=>document.getElementById(i),fmt=x=>Math.round(x).toLocaleString('uk-UA')+' ₴';
const r=()=>{{const n=+$('sh').value||0,R=n*(+$('rev').value||0),k=+$('rides').value||0,p=k>=100?5:k>=50?10:12,c=R*p/100,t=R*.1;
$('o1').textContent=fmt(c);$('pr').textContent=p+'%';$('o2').textContent=fmt(t);$('o3').textContent=fmt(R-c-t-n*(+$('cost').value||0))}};
['sh','rev','rides','cost'].forEach(i=>$(i).addEventListener('input',r));r()}})()</script>"""
startp = f"""<p class="lead">Є авто, вільні вечори і думка: а може, спробувати таксі?</p>
<p>Щоб почати, потрібні вік від 23 років, посвідчення категорії B зі стажем від 2 років, паспорт або ID-картка і чинна автоцивілка. А рахувати варто не виручку, а те, що лишається: зі зміни на 2000 ₴ на своєму авто з комісією 12% після податку, газу і зносу виходить близько {left(12)} ₴.</p>
<p class="note">Умови Daxio станом на 8 грудня 2026, податок за законом з 1 січня 2027 року.</p>
<h2>Що потрібно, щоб почати</h2>
<ul>
<li>Вік від 23 років.</li>
<li>Посвідчення водія категорії B, стаж від 2 років.</li>
<li>Паспорт або ID-картка.</li>
<li>Авто з 4-5 дверима, справне і охайне, з чинним полісом автоцивілки.</li>
</ul>
<p>Заявку подаєте в застосунку водія, перевірка зазвичай займає 1-2 робочі дні. Покроково: <a href="/drivers/start/">Як стати водієм таксі на своєму авто</a>.</p>
<h2>Своє авто чи оренда</h2>
<p><b>Своє авто.</b> Нічого не платите наперед, але газ і знос ваші. Комісія Daxio 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%, тоді з кожних 200 ₴ лишається до 190 ₴.</p>
<p><b>Електромобіль Daxio в оренду.</b> Тижнева оренда від 3500 ₴, комісія з поїздок від 1%, витрат на пальне немає. Моделі й ціни на <a href="/drivers/">сторінці для водіїв</a>.</p>
<p>Якщо авто вже є і воно економне, почніть на своєму: так ви зрозумієте, чи подобається вам ця робота, нічого не вкладаючи. Оренда має сенс, коли свого авто немає або воно їсть багато пального.</p>
<h2>Скільки лишається зі зміни</h2>
<p>Модель однієї зміни на своєму авто з комісією 12%:</p>
{table(['Стаття', 'Сума'], start_rows)}
<p>Найбільше забирає не комісія і не податок, а газ: щоб наїздити 2000 ₴, проїжджаєте близько 100 км разом з дорогою до пасажирів. З комісією 5% лишилось би {left(5)} ₴. Повний розрахунок: <a href="/drivers/earnings/">Скільки лишається водію з 2000 ₴ за зміну</a>.</p>
{cta('Почніть з Daxio', 'Своє авто: комісія 12%, від 50 поїздок на тиждень 10%, від 100 поїздок 5%. Графік обираєте самі.', DRIVER_CTA, ('/drivers/start/', 'Вимоги і кроки'))}
{week_calc}
<h2>Чи потрібен ФОП</h2>
<p>Для старту ні. З 1 січня 2027 року сервіс сам утримує 10% з усієї суми поїздок у водіїв без ФОП, і декларацію подавати не треба. ФОП стає вигіднішим приблизно з {g(BREAK)} ₴ виручки на місяць: <a href="/blog/fop-chy-10-vidsotkiv-2027/">ФОП чи 10% з 2027 року</a>.</p>
<h2>Перший тиждень: 5 порад</h2>
<ul>
<li>Записуйте пробіг і витрати на газ кожної зміни. Без цього не зрозуміти, скільки ви насправді заробили.</li>
<li>Рахуйте, скільки лишається за годину, а не виручку за день.</li>
<li>Почніть з коротких змін у години, коли таксі шукають найбільше: ранок і вечір буднів.</li>
<li>Чистий салон і зарядка для телефону пасажира: дрібниці, які помічають.</li>
<li>Стежте за кількістю поїздок на тиждень: від 50 поїздок комісія Daxio 10%, від 100 поїздок 5%.</li>
</ul>
{cta('Готові спробувати?', 'Залиште заявку на сторінці для водіїв. Перевірка зазвичай 1-2 робочі дні.', DRIVER_CTA, ('/drivers/earnings/', 'Розрахунок зміни'))}
{share('Знаєте когось, хто думає піти в таксі? Надішліть йому цю сторінку.')}
<h2>Як ми рахували</h2>
<p class="note">Модель зміни: виручка 2000 ₴, пробіг ~100 км разом з дорогою до пасажирів, газ 10 л на 100 км по ~60 ₴, знос ~2 ₴ за км, комісія Daxio 12%, податок 10% з усієї суми за законом 4903-IX з 01.01.2027. Ваші цифри можуть відрізнятися: підставте свої в калькулятор. Джерело: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон 4903-IX, ст. 178-1 ПКУ</a>.</p>"""
post('yak-pochaty-pratsyuvaty-v-taksi', 'Як почати працювати в таксі: документи, авто і скільки лишиться за тиждень',
     f'Як почати працювати в таксі: вік від 23 років, категорія B і стаж від 2 років, автоцивілка. Своє авто чи оренда, скільки лишається зі зміни на 2000 ₴ (~{left(12)} ₴), калькулятор тижня.',
     '2026-12-26', '26 грудня 2026',
     f'Що потрібно для старту, своє авто чи оренда, скільки лишається зі зміни і калькулятор вашого тижня.', startp,
     faq=[('Чи потрібен ФОП, щоб почати працювати в таксі?', f'Ні. З 1 січня 2027 року сервіс утримує 10% з усієї суми поїздок у водіїв без ФОП. ФОП вигідніший приблизно з {g(BREAK)} ₴ виручки на місяць.'),
          ('Скільки триває перевірка водія?', 'Зазвичай 1-2 робочі дні. Статус видно в застосунку водія, а якщо заявку відхилено, ви побачите причину і зможете подати її знову.'),
          ('Чи можна працювати в таксі без свого авто?', 'Так, можна орендувати електромобіль Daxio: тижнева оренда від 3500 ₴, комісія з поїздок від 1%, витрат на пальне немає.'),
          ('Скільки можна заробити за зміну?', f'Зі зміни на 2000 ₴ на своєму авто після комісії 12%, податку, газу і зносу лишається близько {left(12)} ₴. Від 100 поїздок на тиждень, з комісією 5%, близько {left(5)} ₴.')],
     related=[('/drivers/start/', 'Як стати водієм таксі на своєму авто'), ('/drivers/earnings/', 'Скільки лишається водію з 2000 ₴ за зміну'),
              ('/blog/fop-chy-10-vidsotkiv-2027/', 'ФОП чи 10% з 2027 року'), ('/drivers/tax-2027/', 'Податок для водіїв таксі з 2027 року')],
     crumb='Як почати працювати в таксі')

# ---------- render published posts (date_iso <= today), oldest first for prev/next ----------
pub = sorted((p for p in POSTS if p['date_iso'] <= TODAY), key=lambda p: p['date_iso'])
for i in range(len(pub)):
    render(i, pub)

# ---------- /blog/ index (newest first) ----------
items = ''.join(f'<li><a href="/blog/{p["slug"]}/"><b>{p["title"]}</b></a><br><span class="label">{p["date_uk"]}</span> {p["summary"]}</li>'
                for p in reversed(pub))
page('blog/', 'Блог Daxio: корисне для пасажирів і водіїв таксі · Daxio', 'Блог Daxio',
     'Корисні статті про таксі: як рахується ціна, скільки коштує кілометр, як почати працювати водієм, податки і заробіток. З калькуляторами, джерелами і датами.',
     f'<section><div class="wrap legal">\n<nav class="crumbs" aria-label="breadcrumb"><a href="/">Головна</a> › Блог</nav>\n<h1>Блог Daxio</h1>\n<p class="lead">Про таксі по-людськи: з цифрами, джерелами і калькуляторами, де можна порахувати своє.</p>\n'
     f'<ul>{items}</ul>\n{cta("Daxio скоро у вашому телефоні", "Ціна до замовлення, пік не більше +" + str(PEAK) + "%.", APP_CTA, DRIVER_CTA[:2])}\n</div></section>')

# ---------- header + footer link on every UK page ----------
NAV_OLD, NAV_NEW = '<a href="/faq/">FAQ</a>\n  <a href="/contacts/">', '<a href="/faq/">FAQ</a>\n  <a href="/blog/">Блог</a>\n  <a href="/contacts/">'
FOOT_OLD = '<a href="/drivers/tax-2027/">Податок 2027</a>'
FOOT_NEW = FOOT_OLD + '<a href="/blog/">Блог</a>'
for p in ROOT.glob('**/index.html'):
    t = p.read_text(encoding='utf-8')
    if NAV_NEW not in t:
        t = t.replace(NAV_OLD, NAV_NEW)
    if FOOT_NEW not in t:
        t = t.replace(FOOT_OLD, FOOT_NEW)
    p.write_text(t, encoding='utf-8')
print('blog ok:', len(pub), 'published of', len(POSTS), [p['slug'] for p in POSTS if p not in pub], 'scheduled')
