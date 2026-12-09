"""Blog (/blog/): index + posts, same shell and checks as the fact pages.

Importing build_fact_pages re-runs it (idempotent) and gives us page(), fare(), table() and the tariffs.
Run: python3 tools/build_blog.py && python3 tools/seo_patch.py
Writing rules: ~/claude-memory/projects/daxio-taxi/marketing/Blog rules.md
Text rule: no long dashes, no «», no city or country names, no competitor names.
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_fact_pages import ROOT, PEAK, NIGHT, TARIFF, LONG_KM, LONG_PCT, page, fare, table  # noqa: E402

# ---- the one switch: after the store release put the store links here and rebuild ----
# App Store: add campaign tokens (?pt=...&ct=blog-<slug>), Google Play: &referrer=utm_source%3Dblog
APP_CTA = ('/#download', 'Отримати доступ до застосунку',
           'Застосунок зараз у закритому тестуванні. Залиште запит, і ми надішлемо посилання для встановлення.')
DRIVER_CTA = ('/drivers/', 'Стати водієм Daxio', '')
TIKTOK = 'https://www.tiktok.com/@daxio.official'

POSTS = []  # (slug, title, date_iso, date_uk, summary)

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


def post(slug, title, desc, date_iso, date_uk, summary, body):
    url = f'https://daxio.taxi/blog/{slug}/'
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': title, 'description': desc,
          'datePublished': date_iso, 'dateModified': date_iso, 'inLanguage': 'uk', 'mainEntityOfPage': url,
          'author': {'@type': 'Organization', 'name': 'Daxio', 'url': 'https://daxio.taxi/'},
          'publisher': {'@type': 'Organization', 'name': 'Daxio', 'url': 'https://daxio.taxi/'}}
    html = (f'<section><div class="wrap legal">\n<nav class="crumbs" aria-label="breadcrumb"><a href="/blog/">Блог</a> · {date_uk}</nav>\n'
            f'<h1>{title}</h1>\n{body}\n<p><a class="btn ghost" href="/blog/">Усі статті</a></p>\n</div></section>\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n{SHARE_JS}')
    page(f'blog/{slug}/', f'{title} · Daxio', title, desc, html)
    POSTS.append((slug, title, date_iso, date_uk, summary))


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
     'Звідки береться різниця в ціні, калькулятор вашої поїздки і 7 порад, як доїхати без нервів.', snow)

# ---------- drivers: FOP or 10% ----------
MIN_WAGE, ESV = 9546, 2100.12  # draft budget 2027 (bill 16000), not adopted as of 09.12.2026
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
<p class="note">Податок на місяць. ФОП: 5% + 1% + ЄСВ {g(ESV)} ₴ (проєкт бюджету-2027). Без ФОП: 10%.</p>
<a class="btn" href="{DRIVER_CTA[0]}">{DRIVER_CTA[1]}</a>
</div>
<script>(()=>{{const E={ESV},$=i=>document.getElementById(i),fmt=x=>Math.round(x).toLocaleString('uk-UA')+' ₴';
const r=()=>{{const R=(+$('sh').value||0)*(+$('rev').value||0),a=R*.1,b=R*.06+E;
$('o1').textContent=fmt(a);$('o2').textContent=fmt(b);
$('v').textContent='Виручка '+fmt(R)+' на місяць: '+(a<=b?'без ФОП дешевше на '+fmt(b-a):'ФОП дешевший на '+fmt(a-b))+'.'}};
['sh','rev'].forEach(i=>$(i).addEventListener('input',r));r()}})()</script>'''
fop = f'''<p class="lead">З 1 січня сервіси таксі самі забиратимуть податок з кожної поїздки. І в чатах водіїв зараз одне питання: відкривати ФОП чи ні?</p>
<p>Коротка відповідь: якщо ви виїжджаєте 22 зміни на місяць по 2000 ₴, ФОП не потрібен. Без ФОП податок {g(no_fop(44000))} ₴ на місяць, з ФОП {g(fop3(44000))} ₴. ФОП починає вигравати лише з виручки близько {g(BREAK)} ₴ на місяць.</p>
<p class="note">Станом на 9 грудня 2026. Мінімальна зарплата і ЄСВ на 2027 рік поки з проєкту бюджету: перерахуємо, щойно його ухвалять. Це пояснення, а не податкова консультація.</p>
<h2>Чому так виходить</h2>
<p>Без ФОП ви платите 10%, і все. Немає виручки, немає податку.</p>
<p>ФОП 3 групи платить менший відсоток, 5% єдиного податку і 1% військового збору. Але ще щомісяця ЄСВ: за проєктом бюджету {g(ESV)} ₴, навіть якщо ви цілий місяць не виїжджали. Ця фіксована сума й з'їдає всю економію, поки виручка невелика.</p>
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
<p class="note">Для обох варіантів податок рахуємо з тієї ж суми, яку заплатили пасажири. ФОП: 5% + 1% від виручки + ЄСВ {g(ESV)} ₴ на місяць (22% від мінімалки {g(MIN_WAGE)} ₴ за проєктом бюджету). Без ФОП: 10% від виручки. Джерела: <a href="https://zakon.rada.gov.ua/laws/show/4903-20">Закон 4903-IX, ст. 178-1 і п. 292.17 ПКУ</a> · <a href="https://news.dtkt.ua/labor/compensation/112083-minimalna-zarplata-prozitkovii-minimum-jesv-vz-i-limiti-dlia-fop-analiz-projektu-derzbiudzetu-2027">Дебет-Кредит: проєкт Держбюджету-2027</a> · <a href="https://www.rada.gov.ua/news/news_kom/277309.html">Верховна Рада, 08.12.2026</a> · <a href="https://forbes.ua/innovations/borotba-za-vodiiv-u-kievi-tarifi-na-taksi-uklon-zrosli-na-14-seredniy-chek-bolt-na-3-5-shcho-shtovkhae-tsinu-vgoru-01102025-33032">Forbes Україна, 01.10.2025 (комісії до 25%)</a></p>'''
post('fop-chy-10-vidsotkiv-2027', 'ФОП чи 10% з 2027 року: що вигідніше водію таксі',
     f'Податок водія таксі з 2027 року: без ФОП 10% з усієї суми, ФОП 3 групи 5% + 1% + ЄСВ. ФОП вигідніший лише від ~{g(BREAK)} ₴ виручки на місяць. Калькулятор. Станом на 9 грудня 2026.',
     '2026-12-09', '9 грудня 2026',
     f'Коротка відповідь, таблиця і калькулятор: з якої виручки ФОП стає вигіднішим (~{g(BREAK)} ₴ на місяць).', fop)

# ---------- /blog/ index (newest first) ----------
items = ''.join(f'<li><a href="/blog/{s}/"><b>{t}</b></a><br><span class="label">{d}</span> {sm}</li>'
                for s, t, _, d, sm in sorted(POSTS, key=lambda p: p[2], reverse=True))
page('blog/', 'Блог Daxio: корисне для пасажирів і водіїв таксі · Daxio', 'Блог Daxio',
     'Корисні статті про таксі: як рахується ціна, як доїхати швидше і дешевше, податки і заробіток водія. З калькуляторами, джерелами і датами.',
     f'<section><div class="wrap legal">\n<h1>Блог Daxio</h1>\n<p class="lead">Про таксі по-людськи: з цифрами, джерелами і калькуляторами, де можна порахувати своє.</p>\n'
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
print('blog ok:', len(POSTS), 'posts')
