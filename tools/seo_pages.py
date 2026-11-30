"""Статические страницы направлений для Google на трёх языках:
  lamerel.ge/<slug>/ (рус), lamerel.ge/ka/<slug>/ (груз), lamerel.ge/en/<slug>/ (англ).
Собираются из services.json при каждой сборке (цены всегда актуальные). Плюс sitemap.xml с hreflang."""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://lamerel.ge'
BOOK = 'https://n235464.alteg.io/'
WA = 'https://wa.me/995555277700'
PHONE = '+995 555 27-77-00'
HIDE = {7239107, 12906474}   # восковая депиляция не показывается
LANGS = ['ru', 'ka', 'en']
PREFIX = {'ru': '', 'ka': 'ka/', 'en': 'en/'}

UI = {
 'ru': dict(book='Онлайн-запись', book2='Записаться онлайн', addr='Батуми, ул. Зураба Горгиладзе, 98', hours='Ежедневно 10:00–20:00',
            note='Цены в лари. Если указан диапазон, точная стоимость зависит от зоны, длины волос или препарата.',
            more='Другие услуги:', all='Все услуги', ask='по консультации', h='ч', m='мин', sfx='LamereL Beauty Center', loc='ru_RU'),
 'ka': dict(book='ონლაინ ჩაწერა', book2='ონლაინ ჩაწერა', addr='ბათუმი, ზურაბ გორგილაძის ქ. 98', hours='ყოველდღე 10:00–20:00',
            note='ფასები ლარშია. თუ მითითებულია დიაპაზონი, ზუსტი ფასი დამოკიდებულია ზონაზე, თმის სიგრძეზე ან პრეპარატზე.',
            more='სხვა მომსახურებები:', all='ყველა მომსახურება', ask='კონსულტაციით', h='სთ', m='წთ', sfx='LamereL Beauty Center', loc='ka_GE'),
 'en': dict(book='Book online', book2='Book online', addr='98 Zurab Gorgiladze St, Batumi', hours='Every day 10:00–20:00',
            note='Prices in GEL. Where a range is shown, the final price depends on the area, hair length or product.',
            more='Other services:', all='All services', ask='on consultation', h='h', m='min', sfx='LamereL Beauty Center', loc='en_US'),
}

# slug, категории Altegio, {язык: (H1, описание, [абзацы])}
DIRS = [
 ('laser-epilation', [7239117, 7239112, 12906472, 13644329, 13903235, 6543931], {
  'ru': ('Лазерная эпиляция в Батуми',
         'Лазерная эпиляция в Батуми в LamereL Beauty Center: александритовый и неодимовый лазер Cynosure Elite+ (США) и диодный лазер. Женские и мужские зоны, комплексы, цены, онлайн-запись.',
         ['В LamereL Beauty Center три вида лазерной эпиляции: александритовый лазер (755 нм), неодимовый лазер (1064 нм) и диодный лазер (808 нм). Александритовый и неодимовый лазеры работают на аппарате Cynosure Elite+ (США).',
          'Александритовый лазер — самый быстрый и эффективный для светлой кожи и тёмных волос, сбривать волоски перед процедурой не нужно. Неодимовый лазер проникает глубже всех и безопасен для смуглой и загорелой кожи. Диодный лазер универсальный и комфортный, подходит для большинства типов кожи и волос.',
          'Какой лазер подойдёт именно вам, специалист подберёт на консультации по типу кожи и волос.']),
  'ka': ('ლაზერული ეპილაცია ბათუმში',
         'ლაზერული ეპილაცია ბათუმში, LamereL Beauty Center: ალექსანდრიტის და ნეოდიმის ლაზერი Cynosure Elite+ (აშშ) და დიოდური ლაზერი. ქალის და მამაკაცის ზონები, კომპლექსები, ფასები, ონლაინ ჩაწერა.',
         ['LamereL Beauty Center-ში ლაზერული ეპილაციის სამი სახეობაა: ალექსანდრიტის ლაზერი (755 ნმ), ნეოდიმის ლაზერი (1064 ნმ) და დიოდური ლაზერი (808 ნმ). ალექსანდრიტის და ნეოდიმის ლაზერები მუშაობს აპარატზე Cynosure Elite+ (აშშ).',
          'ალექსანდრიტის ლაზერი ყველაზე სწრაფი და ეფექტურია ღია კანისა და მუქი თმისთვის, პროცედურამდე თმის გაპარსვა საჭირო არ არის. ნეოდიმის ლაზერი ყველაზე ღრმად აღწევს და უსაფრთხოა მუქი და გარუჯული კანისთვის. დიოდური ლაზერი უნივერსალური და კომფორტულია, შეესაბამება კანისა და თმის უმეტეს ტიპს.',
          'რომელი ლაზერი მოგერგებათ, სპეციალისტი შეარჩევს კონსულტაციაზე კანისა და თმის ტიპის მიხედვით.']),
  'en': ('Laser hair removal in Batumi',
         'Laser hair removal in Batumi at LamereL Beauty Center: alexandrite and Nd:YAG lasers on Cynosure Elite+ (USA) and a diode laser. Women’s and men’s areas, packages, prices, online booking.',
         ['LamereL Beauty Center offers three types of laser hair removal: alexandrite laser (755 nm), Nd:YAG laser (1064 nm) and diode laser (808 nm). The alexandrite and Nd:YAG lasers run on the Cynosure Elite+ system (USA).',
          'The alexandrite laser is the fastest and most effective option for fair skin and dark hair, with no need to shave before the session. The Nd:YAG laser penetrates the deepest and is safe for darker and tanned skin. The diode laser is versatile and comfortable and suits most skin and hair types.',
          'Your specialist will choose the right laser for your skin and hair type at a consultation.'])}),
 ('electro-epilation', [13234291], {
  'ru': ('Электроэпиляция в Батуми', 'Электроэпиляция в Батуми в LamereL Beauty Center: удаление светлых и седых волос, цены, онлайн-запись.',
         ['Электроэпиляция удаляет волосы любого цвета, в том числе светлые и седые, с которыми лазер не справляется.']),
  'ka': ('ელექტროეპილაცია ბათუმში', 'ელექტროეპილაცია ბათუმში, LamereL Beauty Center: ღია და ჭაღარა თმის მოცილება, ფასები, ონლაინ ჩაწერა.',
         ['ელექტროეპილაცია აშორებს ნებისმიერი ფერის თმას, მათ შორის ღია და ჭაღარას, რომელსაც ლაზერი ვერ აშორებს.']),
  'en': ('Electrolysis hair removal in Batumi', 'Electrolysis hair removal in Batumi at LamereL Beauty Center: removes light and grey hair. Prices, online booking.',
         ['Electrolysis removes hair of any colour, including light and grey hair that lasers cannot treat.'])}),
 ('collagen-solarium', [12906473], {
  'ru': ('Коллагеновый солярий в Батуми', 'Коллагеновый солярий Eva Eurosun в Батуми: новейший полуоткрытый солярий, мягкий ровный загар. Цены за минуту, онлайн-запись.',
         ['Новейший полуоткрытый солярий Eva Eurosun: в нём комфортно даже тем, кто не любит закрытые кабины. Загар ложится мягко и ровно, а коллагеновые лампы ухаживают за кожей во время сеанса.',
          'Для первого загара рекомендуем от 13 минут.']),
  'ka': ('კოლაგენური სოლარიუმი ბათუმში', 'კოლაგენური სოლარიუმი Eva Eurosun ბათუმში: უახლესი ნახევრად ღია სოლარიუმი, რბილი და თანაბარი რუჯი. ფასები, ონლაინ ჩაწერა.',
         ['უახლესი ნახევრად ღია სოლარიუმი Eva Eurosun: კომფორტულია მათთვისაც, ვისაც დახურული კაბინა არ უყვარს. რუჯი რბილად და თანაბრად ეკვრის კანს, კოლაგენის ნათურები კი სეანსის დროს კანს უვლის.',
          'პირველი რუჯისთვის გირჩევთ 13 წუთიდან.']),
  'en': ('Collagen solarium in Batumi', 'Eva Eurosun collagen solarium in Batumi: the latest semi-open tanning bed for a soft, even tan. Prices per minute, online booking.',
         ['The latest semi-open Eva Eurosun solarium — comfortable even if you don’t like closed tanning beds. The tan develops softly and evenly, while collagen lamps care for your skin during the session.',
          'For your first tan we recommend from 13 minutes.'])}),
 ('hair', [13489348, 10853988], {
  'ru': ('Парикмахерские услуги в Батуми', 'Стрижки, укладки, уходы для волос и мужские стрижки в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
         ['Женские и мужские стрижки, укладки, причёски и уходы для волос на профессиональной косметике.']),
  'ka': ('თმის მომსახურებები ბათუმში', 'თმის შეჭრა, დავარცხნა, თმის მოვლა და მამაკაცის შეჭრა ბათუმში, LamereL Beauty Center. ფასები, ონლაინ ჩაწერა.',
         ['ქალის და მამაკაცის თმის შეჭრა, დავარცხნა, ვარცხნილობები და თმის მოვლა პროფესიონალური კოსმეტიკით.']),
  'en': ('Hair salon in Batumi', 'Haircuts, styling, hair treatments and men’s haircuts in Batumi at LamereL Beauty Center. Prices, online booking.',
         ['Women’s and men’s haircuts, styling, updos and hair treatments with professional products.'])}),
 ('manicure-pedicure', [7239103], {
  'ru': ('Маникюр и педикюр в Батуми', 'Маникюр и педикюр в Батуми в LamereL Beauty Center: покрытие гель-лаком, наращивание ногтей, мужской маникюр. Цены, онлайн-запись.',
         ['Маникюр и педикюр, покрытие гель-лаком, наращивание и коррекция ногтей, мужской маникюр и педикюр.']),
  'ka': ('მანიკიური და პედიკიური ბათუმში', 'მანიკიური და პედიკიური ბათუმში, LamereL Beauty Center: გელ-ლაქით დაფარვა, ფრჩხილების დაგრძელება, მამაკაცის მანიკიური. ფასები, ონლაინ ჩაწერა.',
         ['მანიკიური და პედიკიური, გელ-ლაქით დაფარვა, ფრჩხილების დაგრძელება და კორექცია, მამაკაცის მანიკიური და პედიკიური.']),
  'en': ('Manicure and pedicure in Batumi', 'Manicure and pedicure in Batumi at LamereL Beauty Center: gel polish, nail extensions, men’s manicure. Prices, online booking.',
         ['Manicure and pedicure, gel polish, nail extensions and refills, men’s manicure and pedicure.'])}),
 ('podology', [13534059], {
  'ru': ('Подология в Батуми', 'Подология в Батуми в LamereL Beauty Center: медицинский педикюр, коррекционные системы при вросшем ногте, обработка грибкового ногтя. Цены, онлайн-запись.',
         ['Эстетический и медицинский педикюр, обработка грибкового ногтя, коррекционные системы (титановая нить, крючковая система) при вросшем ногте.']),
  'ka': ('პოდოლოგია ბათუმში', 'პოდოლოგია ბათუმში, LamereL Beauty Center: სამედიცინო პედიკიური, ჩაზრდილი ფრჩხილის კორექციის სისტემები, სოკოვანი ფრჩხილის დამუშავება. ფასები, ონლაინ ჩაწერა.',
         ['ესთეტიკური და სამედიცინო პედიკიური, სოკოვანი ფრჩხილის დამუშავება, ჩაზრდილი ფრჩხილის კორექციის სისტემები.']),
  'en': ('Podiatry in Batumi', 'Podiatry in Batumi at LamereL Beauty Center: medical pedicure, correction systems for ingrown nails, fungal nail treatment. Prices, online booking.',
         ['Aesthetic and medical pedicure, fungal nail treatment, correction systems (titanium wire, hook system) for ingrown nails.'])}),
 ('cosmetology', [7072531, 10853987, 13292037], {
  'ru': ('Косметология в Батуми', 'Косметология в Батуми в LamereL Beauty Center: чистки и пилинги, ELOS-омоложение, инъекционная косметология, микроигольчатый RF-лифтинг. Цены, онлайн-запись.',
         ['Эстетическая и аппаратная косметология, инъекционные процедуры и микроигольчатый RF-лифтинг. Программу ухода подберёт врач-косметолог на консультации.']),
  'ka': ('კოსმეტოლოგია ბათუმში', 'კოსმეტოლოგია ბათუმში, LamereL Beauty Center: სახის წმენდა და პილინგი, ELOS გაახალგაზრდავება, ინექციური კოსმეტოლოგია, მიკრონემსოვანი RF ლიფტინგი. ფასები, ონლაინ ჩაწერა.',
         ['ესთეტიკური და აპარატული კოსმეტოლოგია, ინექციური პროცედურები და მიკრონემსოვანი RF ლიფტინგი. მოვლის პროგრამას ექიმი-კოსმეტოლოგი შეარჩევს კონსულტაციაზე.']),
  'en': ('Cosmetology in Batumi', 'Cosmetology in Batumi at LamereL Beauty Center: facials and peels, ELOS rejuvenation, injectables, microneedle RF lifting. Prices, online booking.',
         ['Aesthetic and device-based cosmetology, injectable treatments and microneedle RF lifting. Our doctor-cosmetologist will design your treatment plan at a consultation.'])}),
 ('threading', [7171919], {
  'ru': ('Депиляция нитью в Батуми', 'Депиляция нитью (тридинг) в Батуми в LamereL Beauty Center: лицо, верхняя губа, подбородок. Цены, онлайн-запись.',
         ['Депиляция нитью (тридинг) аккуратно удаляет волоски на лице без воска.']),
  'ka': ('ძაფით ეპილაცია ბათუმში', 'ძაფით ეპილაცია (თრედინგი) ბათუმში, LamereL Beauty Center: სახე, ზედა ტუჩი, ნიკაპი. ფასები, ონლაინ ჩაწერა.',
         ['ძაფით ეპილაცია (თრედინგი) ფრთხილად აშორებს სახის თმას ცვილის გარეშე.']),
  'en': ('Threading in Batumi', 'Facial threading in Batumi at LamereL Beauty Center: full face, upper lip, chin. Prices, online booking.',
         ['Threading gently removes facial hair without wax.'])}),
 ('massage', [7072522], {
  'ru': ('Массаж и коррекция тела в Батуми', 'Массаж и коррекция тела в Батуми в LamereL Beauty Center: релакс-массаж, медицинский и спортивный массаж, антицеллюлитный массаж, RSL-скульптурирование. Цены, онлайн-запись.',
         ['Релакс-массаж всего тела, медицинский массаж спины, спортивный и антицеллюлитный массаж, массаж лица, аппаратная коррекция фигуры RSL (эндосфера).']),
  'ka': ('მასაჟი და სხეულის კორექცია ბათუმში', 'მასაჟი და სხეულის კორექცია ბათუმში, LamereL Beauty Center: სარელაქსაციო, სამედიცინო, სპორტული და ანტიცელულიტური მასაჟი, RSL სკულპტურირება. ფასები, ონლაინ ჩაწერა.',
         ['სხეულის სარელაქსაციო მასაჟი, ზურგის სამედიცინო მასაჟი, სპორტული და ანტიცელულიტური მასაჟი, სახის მასაჟი, აპარატული კორექცია RSL (ენდოსფერო).']),
  'en': ('Massage and body sculpting in Batumi', 'Massage and body sculpting in Batumi at LamereL Beauty Center: relaxing, medical, sports and anti-cellulite massage, RSL body sculpting. Prices, online booking.',
         ['Full-body relaxing massage, medical back massage, sports and anti-cellulite massage, facial massage and RSL body sculpting (Endospheres).'])}),
 ('brows', [7171915], {
  'ru': ('Брови в Батуми', 'Коррекция, окрашивание и ламинирование бровей в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
         ['Коррекция, окрашивание и ламинирование бровей.']),
  'ka': ('წარბები ბათუმში', 'წარბების კორექცია, შეღებვა და ლამინირება ბათუმში, LamereL Beauty Center. ფასები, ონლაინ ჩაწერა.',
         ['წარბების კორექცია, შეღებვა და ლამინირება.']),
  'en': ('Brows in Batumi', 'Eyebrow shaping, tinting and lamination in Batumi at LamereL Beauty Center. Prices, online booking.',
         ['Eyebrow shaping, tinting and lamination.'])}),
 ('lashes', [7171916], {
  'ru': ('Наращивание и ламинирование ресниц в Батуми', 'Наращивание ресниц (LED) и ламинирование ресниц в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
         ['Наращивание ресниц по технологии LED и ламинирование ресниц.']),
  'ka': ('წამწამების დაგრძელება და ლამინირება ბათუმში', 'წამწამების დაგრძელება (LED) და ლამინირება ბათუმში, LamereL Beauty Center. ფასები, ონლაინ ჩაწერა.',
         ['წამწამების დაგრძელება LED ტექნოლოგიით და წამწამების ლამინირება.']),
  'en': ('Lash extensions and lash lift in Batumi', 'LED lash extensions and lash lamination in Batumi at LamereL Beauty Center. Prices, online booking.',
         ['LED lash extensions and lash lamination.'])}),
 ('permanent-makeup', [7239104], {
  'ru': ('Перманентный макияж в Батуми', 'Перманентный макияж губ, бровей и межресничной зоны в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
         ['Перманентный макияж губ, бровей и межресничной зоны, коррекция перманента.']),
  'ka': ('პერმანენტული მაკიაჟი ბათუმში', 'ტუჩის, წარბების და წამწამებს შორის ზონის პერმანენტული მაკიაჟი ბათუმში, LamereL Beauty Center. ფასები, ონლაინ ჩაწერა.',
         ['ტუჩის, წარბების და წამწამებს შორის ზონის პერმანენტული მაკიაჟი, კორექცია.']),
  'en': ('Permanent make-up in Batumi', 'Permanent make-up for lips, brows and lash line in Batumi at LamereL Beauty Center. Prices, online booking.',
         ['Permanent make-up for lips, brows and lash line, plus touch-ups.'])}),
 ('makeup', [7239108], {
  'ru': ('Макияж в Батуми', 'Дневной, вечерний и свадебный макияж в Батуми в LamereL Beauty Center. Цены, онлайн-запись.',
         ['Дневной, вечерний, свадебный и мужской макияж.']),
  'ka': ('მაკიაჟი ბათუმში', 'დღის, საღამოს და საქორწინო მაკიაჟი ბათუმში, LamereL Beauty Center. ფასები, ონლაინ ჩაწერა.',
         ['დღის, საღამოს, საქორწინო და მამაკაცის მაკიაჟი.']),
  'en': ('Make-up in Batumi', 'Day, evening and bridal make-up in Batumi at LamereL Beauty Center. Prices, online booking.',
         ['Day, evening, bridal and men’s make-up.'])}),
]
CAT_OVERRIDE = {7171919: {'ru': 'Депиляция нитью', 'ka': 'ძაფით ეპილაცია', 'en': 'Threading'}}

CSS = """:root{--bg:#F8F3EE;--ink:#1A1716;--muted:#7A716B;--line:#E6DDD4;--accent:#681956}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Onest","Noto Sans Georgian",system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}.w{max-width:860px;margin:0 auto;padding:0 16px}
header{border-bottom:1px solid var(--line);padding:14px 0}header .w{display:flex;align-items:center;justify-content:space-between;gap:12px}
.logo{font-weight:700;font-size:20px;color:var(--accent);text-decoration:none}.langs{display:flex;gap:10px;font-size:13px;font-weight:700}
.langs a{text-decoration:none;color:var(--muted)}.langs b{color:var(--ink)}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:999px;font-size:14px}
.btn.wa{background:#25D366}h1{font-size:clamp(26px,6vw,38px);line-height:1.15;margin:28px 0 12px}
.intro p{margin:0 0 12px}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
h2{font-size:19px;margin:30px 0 6px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
ul{list-style:none;margin:0;padding:0}li{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line)}
li b{white-space:nowrap}small{color:var(--muted)}.more{margin:34px 0}.more a{display:inline-block;margin:0 14px 8px 0}
footer{border-top:1px solid var(--line);margin-top:40px;padding:22px 0 40px;color:var(--muted);font-size:14px}"""


def url_of(lang, slug):
    return f'{SITE}/{PREFIX[lang]}{slug}/'


def price(x, U):
    a, b = x.get('pmin') or 0, x.get('pmax') or 0
    if not a and not b: return U['ask']
    if b and a != b: return f'{a or 0}–{b} ₾'
    return f'{a or b} ₾'


def dur(s, U):
    m = round((s or 0) / 60)
    if not m: return ''
    if m < 60: return f"{m} {U['m']}"
    return f"{m // 60} {U['h']}" + (f" {m % 60} {U['m']}" if m % 60 else '')


def page(lang, slug, cats, txt, sv, cats_n, made):
    esc = html.escape
    U = UI[lang]
    h1, desc, intro = txt[lang]
    url = url_of(lang, slug)
    blocks, offers = [], []
    for cid in cats:
        xs = [x for x in sv if x['cat'] == cid]
        if not xs: continue
        xs.sort(key=lambda x: (-(x.get('p') or 0), x.get('w') or 0))
        lis = ''
        for x in xs:
            nm = x['n'].get(lang) or x['n'].get('ru') or ''
            d = dur(x.get('dur'), U)
            lis += f"<li><span>{esc(nm)}{(' <small>' + d + '</small>') if d else ''}</span><b>{price(x, U)}</b></li>"
            o = {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': nm}, 'priceCurrency': 'GEL'}
            if x.get('pmin') or x.get('pmax'): o['price'] = x.get('pmin') or x.get('pmax')
            offers.append(o)
        cn = CAT_OVERRIDE.get(cid, {}).get(lang) or (cats_n.get(cid) or {}).get(lang) or (cats_n.get(cid) or {}).get('ru') or ''
        blocks.append(f'<h2>{esc(cn)}</h2><ul>{lis}</ul>')
    if not blocks: return None
    ld = {'@context': 'https://schema.org', '@type': 'BeautySalon', 'name': 'LamereL Beauty Center', 'url': SITE + '/',
          'telephone': '+995555277700', 'image': SITE + '/photos/facade_roses_full.jpg',
          'address': {'@type': 'PostalAddress', 'streetAddress': 'Zurab Gorgiladze St 98', 'addressLocality': 'Batumi', 'addressCountry': 'GE'},
          'openingHours': 'Mo-Su 10:00-20:00',
          'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': h1, 'itemListElement': offers[:100]}}
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{url_of(l, slug)}">' for l in LANGS) + \
          f'<link rel="alternate" hreflang="x-default" href="{url_of("ru", slug)}">'
    langs = ''.join(f'<b>{l.upper().replace("KA", "GE")}</b>' if l == lang else f'<a href="/{PREFIX[l]}{slug}/">{l.upper().replace("KA", "GE")}</a>' for l in LANGS)
    more = ''.join(f'<a href="/{PREFIX[lang]}{s}/">{esc(t[lang][0])}</a>' for s, t in made if s != slug)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(h1)} — {U['sfx']}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{alt}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(h1)} — {U['sfx']}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/photos/facade_roses_full.jpg"><meta property="og:locale" content="{U['loc']}">
<link rel="icon" type="image/png" sizes="48x48" href="/icons/favicon-48.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head>
<body><header><div class="w"><a class="logo" href="/">LamereL</a><span class="langs">{langs}</span><a class="btn" href="{BOOK}" target="_blank" rel="noopener">{U['book']}</a></div></header>
<main class="w"><h1>{esc(h1)}</h1>
<div class="intro">{''.join(f'<p>{esc(p)}</p>' for p in intro)}<p>LamereL Beauty Center — {U['addr']}. {U['hours']}.</p></div>
<div class="cta"><a class="btn" href="{BOOK}" target="_blank" rel="noopener">{U['book2']}</a><a class="btn wa" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
{''.join(blocks)}
<p><small>{U['note']}</small></p>
<div class="more"><b>{U['more']}</b><br>{more}<a href="/#salon">{U['all']}</a></div></main>
<footer><div class="w">LamereL Beauty Center · {U['addr']} · <a href="tel:+995555277700">{PHONE}</a> · <a href="{WA}">WhatsApp</a> · <a href="/">lamerel.ge</a></div></footer>
</body></html>
"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path).read() != text: open(path, 'w').write(text)


def build():
    f = os.path.join(ROOT, 'services.json')
    if not os.path.exists(f): return
    d = json.load(open(f))
    sv = [x for x in d['services'] if x['cat'] not in HIDE]
    cats_n = {c['id']: c['n'] for c in d['categories']}
    have = {x['cat'] for x in sv}
    made = [(s, t) for s, cats, t in DIRS if any(c in have for c in cats)]
    for slug, cats, txt in DIRS:
        if (slug, txt) not in made: continue
        for lang in LANGS:
            out = page(lang, slug, cats, txt, sv, cats_n, made)
            if out: write(os.path.join(ROOT, PREFIX[lang], slug, 'index.html'), out)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    sm += f'  <url><loc>{SITE}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>\n'
    for slug, _ in made:
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url_of(l, slug)}"/>' for l in LANGS)
        for lang in LANGS:
            sm += f'  <url><loc>{url_of(lang, slug)}</loc>{alts}<changefreq>weekly</changefreq><priority>0.8</priority></url>\n'
    sm += '</urlset>\n'
    write(os.path.join(ROOT, 'sitemap.xml'), sm)
    return [s for s, _ in made]


if __name__ == '__main__':
    print(build())
