"""Статические страницы направлений для Google (lamerel.ge/<slug>/).
Собираются из services.json при каждой сборке (цены всегда актуальные). Плюс sitemap.xml."""
import json, os, re, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://lamerel.ge'
BOOK = 'https://n235464.alteg.io/'
WA = 'https://wa.me/995555277700'
PHONE = '+995 555 27-77-00'
ADDR = 'Батуми, ул. Зураба Горгиладзе, 98'
HIDE = {7239107, 12906474}   # восковая депиляция не показывается

# slug, категории Altegio, H1, описание (meta), вступление (абзацы)
DIRS = [
 ('laser-epilation', [7239117, 7239112, 12906472, 13644329, 13903235, 6543931],
  'Лазерная эпиляция в Батуми',
  'Лазерная эпиляция в Батуми в LamereL Beauty Center: александритовый и неодимовый лазер Cynosure Elite+ (США) и диодный лазер. Женские и мужские зоны, комплексы, цены, онлайн-запись.',
  ['В LamereL Beauty Center три вида лазерной эпиляции: александритовый лазер (755 нм), неодимовый лазер (1064 нм) и диодный лазер (808 нм). Александритовый и неодимовый лазеры работают на аппарате Cynosure Elite+ (США).',
   'Александритовый лазер — самый быстрый и эффективный для светлой кожи и тёмных волос, сбривать волоски перед процедурой не нужно. Неодимовый лазер проникает глубже всех и безопасен для смуглой и загорелой кожи. Диодный лазер универсальный и комфортный, подходит для большинства типов кожи и волос.',
   'Какой лазер подойдёт именно вам, специалист подберёт на консультации по типу кожи и волос.']),
 ('electro-epilation', [13234291], 'Электроэпиляция в Батуми',
  'Электроэпиляция в Батуми в LamereL Beauty Center: удаление светлых и седых волос, цены, онлайн-запись.',
  ['Электроэпиляция удаляет волосы любого цвета, в том числе светлые и седые, с которыми лазер не справляется.']),
 ('collagen-solarium', [12906473], 'Коллагеновый солярий в Батуми',
  'Коллагеновый солярий Eva Eurosun в Батуми: новейший полуоткрытый солярий, мягкий ровный загар. Цены за минуту, онлайн-запись.',
  ['Новейший полуоткрытый солярий Eva Eurosun: в нём комфортно даже тем, кто не любит закрытые кабины. Загар ложится мягко и ровно, а коллагеновые лампы ухаживают за кожей во время сеанса.',
   'Для первого загара рекомендуем от 13 минут.']),
 ('hair', [13489348, 10853988], 'Парикмахерские услуги в Батуми',
  'Стрижки, окрашивание, уход за волосами и мужские стрижки в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
  ['Женские и мужские стрижки, окрашивание, укладки и уходы для волос на профессиональной косметике.']),
 ('manicure-pedicure', [7239103], 'Маникюр и педикюр в Батуми',
  'Маникюр и педикюр в Батуми в LamereL Beauty Center: покрытие гель-лаком, наращивание ногтей, мужской маникюр. Цены, онлайн-запись.',
  ['Маникюр и педикюр, покрытие гель-лаком, наращивание и коррекция ногтей, мужской маникюр и педикюр.']),
 ('podology', [13534059], 'Подология в Батуми',
  'Подология в Батуми в LamereL Beauty Center: медицинский педикюр, коррекционные системы при вросшем ногте, обработка грибкового ногтя. Цены, онлайн-запись.',
  ['Эстетический и медицинский педикюр, обработка грибкового ногтя, коррекционные системы (титановая нить, крючковая система) при вросшем ногте.']),
 ('cosmetology', [7072531, 10853987, 13292037], 'Косметология в Батуми',
  'Косметология в Батуми в LamereL Beauty Center: чистки и пилинги, ELOS-омоложение, инъекционная косметология, микроигольчатый RF-лифтинг. Цены, онлайн-запись.',
  ['Эстетическая и аппаратная косметология, инъекционные процедуры и микроигольчатый RF-лифтинг. Программу ухода подберёт врач-косметолог на консультации.']),
 ('threading', [7171919], 'Депиляция нитью в Батуми',
  'Депиляция нитью (тридинг) в Батуми в LamereL Beauty Center: лицо, верхняя губа, подбородок. Цены, онлайн-запись.',
  ['Депиляция нитью (тридинг) аккуратно удаляет волоски на лице без воска.']),
 ('massage', [7072522], 'Массаж и коррекция тела в Батуми',
  'Массаж и коррекция тела в Батуми в LamereL Beauty Center: релакс-массаж, медицинский и спортивный массаж, антицеллюлитный массаж, RSL-скульптурирование. Цены, онлайн-запись.',
  ['Релакс-массаж всего тела, медицинский массаж спины, спортивный и антицеллюлитный массаж, массаж лица, аппаратная коррекция фигуры RSL (эндосфера).']),
 ('brows', [7171915], 'Брови в Батуми',
  'Коррекция, окрашивание и ламинирование бровей в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
  ['Коррекция, окрашивание и ламинирование бровей.']),
 ('lashes', [7171916], 'Наращивание и ламинирование ресниц в Батуми',
  'Наращивание ресниц (LED) и ламинирование ресниц в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
  ['Наращивание ресниц по технологии LED и ламинирование ресниц.']),
 ('permanent-makeup', [7239104], 'Перманентный макияж в Батуми',
  'Перманентный макияж губ, бровей и межресничной зоны в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
  ['Перманентный макияж губ, бровей и межресничной зоны, коррекция перманента.']),
 ('makeup', [7239108], 'Макияж в Батуми',
  'Дневной, вечерний и свадебный макияж в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
  ['Дневной, вечерний, свадебный и мужской макияж.']),
]

CSS = """:root{--bg:#F8F3EE;--ink:#1A1716;--muted:#7A716B;--line:#E6DDD4;--accent:#681956}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Onest",system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}.w{max-width:860px;margin:0 auto;padding:0 16px}
header{border-bottom:1px solid var(--line);padding:14px 0}header .w{display:flex;align-items:center;justify-content:space-between;gap:12px}
.logo{font-weight:700;font-size:20px;color:var(--accent);text-decoration:none}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:999px;font-size:14px}
.btn.wa{background:#25D366}h1{font-size:clamp(26px,6vw,38px);line-height:1.15;margin:28px 0 12px}
.intro p{margin:0 0 12px}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
h2{font-size:19px;margin:30px 0 6px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
ul{list-style:none;margin:0;padding:0}li{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line)}
li b{white-space:nowrap}small{color:var(--muted)}.more{margin:34px 0}.more a{display:inline-block;margin:0 14px 8px 0}
footer{border-top:1px solid var(--line);margin-top:40px;padding:22px 0 40px;color:var(--muted);font-size:14px}"""

def split_ru(t):
    parts = [p.strip() for p in re.sub(r'[←-⇿⌀-⏿☀-➿️‍\U0001F000-\U0001FAFF]', '', t).split('/')]
    ru = next((p for p in parts if re.search('[А-Яа-яЁё]', p)), '')
    en = next((p for p in parts if re.search('[A-Za-z]', p) and not re.search('[А-Яа-яЁёႠ-ჿ]', p)), '')
    return ru or en or t.strip()

def price(x):
    a, b = x.get('pmin') or 0, x.get('pmax') or 0
    if not a and not b: return 'по консультации'
    if b and a != b: return f'{a or 0}–{b} ₾'
    return f'{a or b} ₾'

def dur(s):
    m = round((s or 0) / 60)
    if not m: return ''
    return f'{m // 60} ч {m % 60} мин'.replace(' 0 мин', '') if m >= 60 else f'{m} мин'

def page(slug, cats, h1, desc, intro, sv, catname, all_dirs):
    esc = html.escape
    url = f'{SITE}/{slug}/'
    blocks, offers = [], []
    for cid in cats:
        xs = [x for x in sv if x['cat'] == cid]
        if not xs: continue
        xs.sort(key=lambda x: (-(x.get('p') or 0), x.get('w') or 0))
        lis = ''.join(f"<li><span>{esc(x['n'].get('ru') or '')}{(' <small>' + dur(x.get('dur')) + '</small>') if dur(x.get('dur')) else ''}</span><b>{price(x)}</b></li>" for x in xs)
        blocks.append(f'<h2>{esc(catname.get(cid, ""))}</h2><ul>{lis}</ul>')
        for x in xs:
            o = {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': x['n'].get('ru')}, 'priceCurrency': 'GEL'}
            if x.get('pmin') or x.get('pmax'): o['price'] = x.get('pmin') or x.get('pmax')
            offers.append(o)
    if not blocks: return None
    ld = {'@context': 'https://schema.org', '@type': 'BeautySalon', 'name': 'LamereL Beauty Center', 'url': SITE + '/',
          'telephone': '+995555277700', 'image': SITE + '/photos/facade_roses_full.jpg',
          'address': {'@type': 'PostalAddress', 'streetAddress': 'Zurab Gorgiladze St 98', 'addressLocality': 'Batumi', 'addressCountry': 'GE'},
          'openingHours': 'Mo-Su 10:00-20:00',
          'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': h1, 'itemListElement': offers[:100]}}
    more = ''.join(f'<a href="/{s}/">{esc(t)}</a>' for s, t in all_dirs if s != slug)
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(h1)} — LamereL Beauty Center</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(h1)} — LamereL Beauty Center">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/photos/facade_roses_full.jpg"><meta property="og:locale" content="ru_RU">
<link rel="icon" type="image/png" sizes="48x48" href="/icons/favicon-48.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head>
<body><header><div class="w"><a class="logo" href="/">LamereL</a><a class="btn" href="{BOOK}" target="_blank" rel="noopener">Онлайн-запись</a></div></header>
<main class="w"><h1>{esc(h1)}</h1>
<div class="intro">{''.join(f'<p>{esc(p)}</p>' for p in intro)}<p>LamereL Beauty Center — {ADDR}. Ежедневно 10:00–20:00.</p></div>
<div class="cta"><a class="btn" href="{BOOK}" target="_blank" rel="noopener">Записаться онлайн</a><a class="btn wa" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
{''.join(blocks)}
<p><small>Цены в лари. Если указан диапазон, точная стоимость зависит от зоны, длины волос или препарата.</small></p>
<div class="more"><b>Другие услуги:</b><br>{more}<a href="/#salon">Все услуги</a></div></main>
<footer><div class="w">LamereL Beauty Center · {ADDR} · <a href="tel:+995555277700">{PHONE}</a> · <a href="{WA}">WhatsApp</a> · <a href="/">lamerel.ge</a></div></footer>
</body></html>
"""

def build():
    f = os.path.join(ROOT, 'services.json')
    if not os.path.exists(f): return
    d = json.load(open(f))
    sv = [x for x in d['services'] if x['cat'] not in HIDE]
    catname = {}
    for c in d['categories']:
        catname[c['id']] = c['n'].get('ru') or ''
    catname[7171919] = 'Депиляция нитью'
    made = []
    all_dirs = [(s, h) for s, _, h, _, _ in DIRS]
    for slug, cats, h1, desc, intro in DIRS:
        out = page(slug, cats, h1, desc, intro, sv, catname, all_dirs)
        if not out: continue
        os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
        p = os.path.join(ROOT, slug, 'index.html')
        if not os.path.exists(p) or open(p).read() != out: open(p, 'w').write(out)
        made.append(slug)
    urls = [SITE + '/'] + [f'{SITE}/{s}/' for s in made]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         ''.join(f'  <url><loc>{u}</loc><changefreq>weekly</changefreq><priority>{"1.0" if u == SITE + "/" else "0.8"}</priority></url>\n' for u in urls) + '</urlset>\n'
    sp = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(sp) or open(sp).read() != sm: open(sp, 'w').write(sm)
    return made

if __name__ == '__main__':
    print(build())
