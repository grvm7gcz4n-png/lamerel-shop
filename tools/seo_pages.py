"""Статические страницы направлений для Google на трёх языках:
  lamerel.ge/<slug>/ (рус), lamerel.ge/ka/<slug>/ (груз), lamerel.ge/en/<slug>/ (англ).
Собираются из services.json при каждой сборке (цены всегда актуальные). Плюс sitemap.xml с hreflang."""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://lamerel.ge'
BOOK = 'https://n235464.alteg.io/'
WA = 'https://wa.me/995555277700'
PHONE = '+995 555 27-77-00'
ALT_ORDER = {7239103}   # маникюр и педикюр: порядок как в Altegio (как ALT_ORDER в src/script.js)
HIDE = {7239107, 12906474}   # восковая депиляция не показывается
LANGS = ['ru', 'ka', 'en']
PREFIX = {'ru': '', 'ka': 'ka/', 'en': 'en/'}

UI = {
 'ru': dict(book='Онлайн-запись', book2='Записаться онлайн', addr='Батуми, ул. Зураба Горгиладзе, 98', hours='Ежедневно 10:00–20:00',
            note='Цены в лари. Если указан диапазон, точная стоимость зависит от зоны, длины волос или препарата.',
            more='Другие услуги:', all='Все услуги', ask='по консультации', h='ч', m='мин', sfx='LamereL Beauty Center', loc='ru_RU',
            ann='Бесплатная доставка по Грузии от 300 ₾ · Самовывоз: ул. Зураба Горгиладзе, 98', home='Главная', salon='Услуги', shop='Магазин', bshort='Запись',
            search='Найти услугу', addrL='Адрес', hoursL='Часы работы', phoneL='Телефон', payL='Оплата', payV='Карта, перевод, наличные', coopL='Сотрудничество', coopM='Менеджер',
            wa='Здравствуйте! Хочу записаться на услугу.'),
 'ka': dict(book='ონლაინ ჩაწერა', book2='ონლაინ ჩაწერა', addr='ბათუმი, ზურაბ გორგილაძის ქ. 98', hours='ყოველდღე 10:00–20:00',
            note='ფასები ლარშია. თუ მითითებულია დიაპაზონი, ზუსტი ფასი დამოკიდებულია ზონაზე, თმის სიგრძეზე ან პრეპარატზე.',
            more='სხვა მომსახურებები:', all='ყველა მომსახურება', ask='კონსულტაციით', h='სთ', m='წთ', sfx='LamereL Beauty Center', loc='ka_GE',
            ann='უფასო მიწოდება საქართველოში 300 ₾-დან · თვითგატანა: ზურაბ გორგილაძის ქ. 98', home='მთავარი', salon='მომსახურებები', shop='მაღაზია', bshort='ჩაწერა',
            search='მომსახურების ძებნა', addrL='მისამართი', hoursL='სამუშაო საათები', phoneL='ტელეფონი', payL='გადახდა', payV='ბარათი, გადარიცხვა, ნაღდი', coopL='თანამშრომლობა', coopM='მენეჯერი',
            wa='გამარჯობა! მინდა ჩავეწერო მომსახურებაზე.'),
 'en': dict(book='Book online', book2='Book online', addr='98 Zurab Gorgiladze St, Batumi', hours='Every day 10:00–20:00',
            note='Prices in GEL. Where a range is shown, the final price depends on the area, hair length or product.',
            more='Other services:', all='All services', ask='on consultation', h='h', m='min', sfx='LamereL Beauty Center', loc='en_US',
            ann='Free delivery across Georgia on orders over 300 ₾ · Pickup: 98 Zurab Gorgiladze St.', home='Home', salon='Services', shop='Shop', bshort='Book',
            search='Find a service', addrL='Address', hoursL='Opening hours', phoneL='Phone', payL='Payment', payV='Card, transfer, cash', coopL='Partnerships', coopM='Manager',
            wa='Hello! I would like to book a service.'),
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

SEO_CSS = """.solc{background-image:linear-gradient(180deg,rgba(28,8,22,0) 0%,rgba(28,8,22,.15) 28%,rgba(28,8,22,.82) 52%,rgba(28,8,22,.92) 100%),url(/photos/solarium_eva.jpg)!important}
@media (min-width:761px){.solc{background:linear-gradient(90deg,rgba(28,8,22,.92) 0%,rgba(28,8,22,.8) 45%,rgba(28,8,22,.1) 100%),url(/photos/solarium_eva.jpg) right center/58% auto no-repeat,#1c0816!important}}
.seo .lzh{border:0;margin:26px 0 0;padding:0}.seo .svcat h3{margin:0}
.seo{padding-block:8px 40px;max-width:860px}
.seo h1{font-family:var(--wordmark);font-weight:600;font-size:clamp(24px,5.5vw,36px);line-height:1.15;margin:22px 0 12px;letter-spacing:-.01em}
.seo .intro p{margin:0 0 12px;font-size:16px;line-height:1.55}.seo .cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
.seo .btn{border-radius:999px}.seo .btn.wa{background:#25D366;border-color:#25D366;color:#fff}
.seo h2{font-size:17px;margin:30px 0 4px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
.seo small{color:var(--muted)}.seo .note{color:var(--muted);font-size:13px;margin-top:14px}
.seo .more{margin:30px 0 10px}.seo .more a{display:inline-block;margin:0 14px 8px 0;color:var(--accent)}
.announce .langs a{color:inherit;text-decoration:none;opacity:.6;padding:0 4px;font-weight:600}.announce .langs a[aria-current="true"]{opacity:1;text-decoration:underline;text-underline-offset:4px}
.search input{width:100%}"""

def main_assets():
    page = open(os.path.join(ROOT, 'src/page.html')).read()
    fonts = '\n'.join(l for l in page.splitlines() if 'fonts.googleapis' in l)
    css = page[page.index('<style>') + 7:page.index('</style>')]
    js = open(os.path.join(ROOT, 'src/script.js')).read()
    m = re.search(r"const WA_ICON='([^']*)'", js); wa_icon = m.group(1) if m else ''
    m = re.search(r"const CARD_ICON='([^']*)'", js); card = m.group(1) if m else ''
    return fonts, css, wa_icon, card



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
    UIJ = SEO_UI
    bookS = {'ru': 'Записаться', 'ka': 'ჩაწერა', 'en': 'Book'}[lang]
    wa_txt = WA + '?text='

    def svc_list(cid):
        xs = [x for x in sv if x['cat'] == cid]
        def rank(x):   # лазер: сначала комплексы XL, L, M, S, XS, затем наборы зон, затем отдельные зоны (как на главной)
            if slug != 'laser-epilation': return 99
            t = (x['n'].get('ru') or '') + ' ' + (x['n'].get('en') or '')
            m = re.search(r'(^|\s)(XL|XS|L|M|S)\s+(комплекс|complex)', t, re.I)
            if m: return ['XL', 'L', 'M', 'S', 'XS'].index(m.group(2).upper())
            return 10 if '+' in t else 99
        xs.sort(key=lambda x: (rank(x), -(x.get('pmin') or 0) if rank(x) == 10 else 0, -(x.get('p') or 0), x.get('w') or 0))
        if cid in ALT_ORDER: xs.sort(key=lambda x: -(x.get('w') or 0))   # порядок как в Altegio
        lis = ''
        for x in xs:
            nm = x['n'].get(lang) or x['n'].get('ru') or ''
            d = dur(x.get('dur'), U)
            href = (WA + '?text=' + __import__('urllib.parse', fromlist=['quote']).quote(U['wa'] + ' ' + nm)) if x.get('nob') else f'{BOOK}company/231935/personal/select-master?o=s{x["id"]}'
            lis += (f'<li><div class="svn">{esc(nm)}{("<small>" + d + "</small>") if d else ""}</div><div class="svp">{price(x, U)}</div>'
                    f'<a class="svb" href="{href}" target="_blank" rel="noopener">{bookS}</a></li>')
            o = {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': nm}, 'priceCurrency': 'GEL'}
            if x.get('pmin') or x.get('pmax'): o['price'] = x.get('pmin') or x.get('pmax')
            offers.append(o)
        return xs, lis

    def cat_name(cid):
        return CAT_OVERRIDE.get(cid, {}).get(lang) or (cats_n.get(cid) or {}).get(lang) or (cats_n.get(cid) or {}).get('ru') or ''

    def sex(cid):
        return '♂' if re.search('мужск|мужчин|♂', (cats_n.get(cid) or {}).get('ru', '')) else '♀'

    present = [c for c in cats if any(x['cat'] == c for x in sv)]
    if slug == 'laser-epilation':
        LH = UIJ['LH'][lang]
        cards, zones = '', ''
        for l in UIJ['LASERS']:
            lc = [c for c in l['c'] if c in present]
            n = sum(1 for x in sv if x['cat'] in lc)
            dev = l.get('dev')
            btn = (f'<button class="lz-b" data-lsub="{l["k"]}">{LH["see"]} ({n}) →</button>' if n
                   else f'<a class="lz-b" href="tel:+995555277700">{LH["phone"]} →</a>')
            cards += (f'<div class="lz-c{" hasdev" if dev else ""}" data-l="{l["k"]}">'
                      + (f'<img class="lz-dev" src="/{dev["img"]}" alt="{esc(dev["n"])}" loading="lazy">' if dev else '')
                      + f'<span class="lz-w">{l["w"]}</span><h4>{esc(l["n"][lang])}</h4>'
                      + (f'<span class="lz-dn">{UIJ["LZDEV"][lang]} <b>{esc(dev["n"])}</b></span>' if dev else '')
                      + f'<p>{esc(l["d"][lang])}</p>{btn}</div>')
            z = ''
            for c in lc:
                xs, lis = svc_list(c)
                z += f'<details class="svcat"><summary><h3>{UIJ["LZS"][sex(c)][lang]}<span>{len(xs)}</span></h3></summary><ul class="svl">{lis}</ul></details>'
            if z: zones += f'<div class="lzz" data-l="{l["k"]}" hidden><h2 class="lzh">{esc(l["n"][lang])}</h2>{z}</div>'
        blocks.append(f'<div class="lz"><h3 class="lz-t">{LH["t"]}</h3><p class="lz-p">{LH["p"]}</p><div class="lz-g">{cards}</div></div>{zones}')
    else:
        if slug == 'collagen-solarium':
            L = UIJ['SOLD'][lang]
            blocks.append(f'<div class="lz"><div class="lz-c solc"><span class="lz-w">Eva Eurosun</span><h4>{esc(L["t"])}</h4>'
                          + ''.join(f'<p>{esc(x)}</p>' for x in L['p']) + f'<p><b>{esc(L["r"])}</b></p></div></div>')
        for c in present:
            xs, lis = svc_list(c)
            blocks.append(f'<details class="svcat"{" open" if len(present) == 1 and slug != "collagen-solarium" else ""}><summary><h3>{esc(cat_name(c))}<span>{len(xs)}</span></h3></summary><ul class="svl">{lis}</ul></details>')
    if not present: return None
    ld = {'@context': 'https://schema.org', '@type': 'BeautySalon', 'name': 'LamereL Beauty Center', 'url': SITE + '/',
          'telephone': '+995555277700', 'image': SITE + '/photos/facade_roses_full.jpg',
          'address': {'@type': 'PostalAddress', 'streetAddress': 'Zurab Gorgiladze St 98', 'addressLocality': 'Batumi', 'addressCountry': 'GE'},
          'openingHours': 'Mo-Su 10:00-20:00',
          'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': h1, 'itemListElement': offers[:100]}}
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{url_of(l, slug)}">' for l in LANGS) + \
          f'<link rel="alternate" hreflang="x-default" href="{url_of("ru", slug)}">'
    langs = ''.join(f'<b>{l.upper().replace("KA", "GE")}</b>' if l == lang else f'<a href="/{PREFIX[l]}{slug}/">{l.upper().replace("KA", "GE")}</a>' for l in LANGS)
    more = ''.join(f'<a href="/{PREFIX[lang]}{s}/">{esc(t[lang][0])}</a>' for s, t in made if s != slug)
    fonts, css, wa_icon, card = ASSETS
    from urllib.parse import quote
    wa = WA + '?text=' + quote(U['wa'])
    srch = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
    heart = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 20.5s-8-4.9-8-11A4.5 4.5 0 0 1 12 6.6a4.5 4.5 0 0 1 8 2.9c0 6.1-8 11-8 11z"/></svg>'
    cart = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 3.5h2.6l2.4 11.2a1.6 1.6 0 0 0 1.6 1.3h8.3a1.6 1.6 0 0 0 1.5-1.2l1.6-6.8H6.2"/><circle cx="9.5" cy="20" r="1.4"/><circle cx="17.5" cy="20" r="1.4"/></svg>'
    langs_a = ''.join(f'<a href="/{PREFIX[l]}{slug}/" aria-current="{str(l == lang).lower()}">{l.upper().replace("KA", "GE")}</a>' for l in LANGS)
    form = lambda cls: f'<form class="search{cls}" action="/" method="get" onsubmit="if(!this.q.value.trim())return false">{srch}<input name="q" type="search" placeholder="{esc(U["search"])}" aria-label="Search"><input type="hidden" name="lang" value="{lang}"></form>'
    nav = (f'<a href="/" >{U["home"]}</a><a href="/#salon" aria-current="page">{U["salon"]}</a><a href="/#shop">{U["shop"]}</a>'
           f'<a class="booklink" href="{BOOK}" target="_blank" rel="noopener"><span class="blf">{U["book"]}</span><span class="bls">{U["bshort"]}</span></a>')
    MAP = 'https://www.google.com/maps/search/?api=1&query=' + quote('LamereL Beauty Center, Zurab Gorgiladze St 98, Batumi')
    foot = (f'<div class="fl"><b>LamereL</b><p style="margin-top:10px"><a href="{BOOK}" target="_blank" rel="noopener">{U["book"]} →</a></p></div>'
            f'<div><h4>{U["addrL"]}</h4><p><a href="{MAP}" target="_blank" rel="noopener">{U["addr"]}</a></p><h4 style="margin-top:14px">{U["hoursL"]}</h4><p>{U["hours"]}</p></div>'
            f'<div><h4>{U["phoneL"]}</h4><p><a href="tel:+995555277700">{PHONE}</a></p><p><a href="{wa}" target="_blank" rel="noopener">WhatsApp</a></p>'
            f'<h4 style="margin-top:14px">{U["payL"]}</h4><div class="paybadges"><span class="pb">{card}Visa</span><span class="pb">{card}Mastercard</span></div><p>{U["payV"]}</p></div>'
            f'<div><h4>{U["coopL"]}</h4><p>{U["coopM"]}</p><p><a class="fwa" href="https://wa.me/995558655656" target="_blank" rel="noopener">{wa_icon}WhatsApp +995 558 655 656</a></p></div>')
    fab = wa_icon.replace('width="20" height="20"', 'width="30" height="30"')
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(h1)} — {U['sfx']}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{alt}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(h1)} — {U['sfx']}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/photos/facade_roses_full.jpg"><meta property="og:locale" content="{U['loc']}">
<meta name="theme-color" content="#681956"><link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" sizes="48x48" href="/icons/favicon-48.png"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
{fonts}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>body{{margin:0}}img{{max-width:100%}}{css}
{SEO_CSS}</style>
<script>try{{if(!localStorage.getItem('lml-lang'))localStorage.setItem('lml-lang',JSON.stringify('{lang}'))}}catch(e){{}}</script></head>
<body>
<div class="announce"><div class="wrap"><span>{esc(U['ann'])}</span><div class="langs">{langs_a}</div></div></div>
<header class="top">
  <div class="wrap hrow">{form('')}
    <a class="logo" href="/" aria-label="LamereL"><img src="/logo.png" alt="LamereL" width="900" height="339"><small>Beauty Center</small></a>
    <div class="icons"><a class="ib" href="/#shop" aria-label="Favourites">{heart}</a><a class="ib" href="/#shop" aria-label="Cart">{cart}</a></div>
  </div>
  <div class="wrap">{form(' msearch')}</div>
  <nav class="sitenav" aria-label="Site"><div class="wrap">{nav}</div></nav>
</header>
<main class="wrap seo"><h1>{esc(h1)}</h1>
<div class="intro">{''.join(f'<p>{esc(p)}</p>' for p in ([] if slug in ('laser-epilation', 'collagen-solarium') else intro))}<p>LamereL Beauty Center — {U['addr']}. {U['hours']}.</p></div>
<div class="cta"><a class="btn pri" href="{BOOK}" target="_blank" rel="noopener">{U['book2']}</a><a class="btn wa" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></div>
{''.join(blocks)}
<div class="more"><b>{U['more']}</b><br>{more}<a href="/#salon">{U['all']}</a></div></main>
<footer><div class="wrap">{foot}</div></footer>
<script>document.addEventListener('click',function(e){{var b=e.target.closest('[data-lsub]');if(!b)return;var k=b.dataset.lsub;
document.querySelectorAll('.lzz').forEach(function(z){{z.hidden=z.dataset.l!==k}});document.querySelectorAll('.lz-c').forEach(function(c){{c.classList.toggle('on',c.dataset.l===k)}});
var z=document.querySelector('.lzz[data-l="'+k+'"]');if(z)z.scrollIntoView({{behavior:'smooth',block:'start'}})}});</script>
<a id="waFab" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp">{fab}</a>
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
    global ASSETS, SEO_UI
    ASSETS = main_assets()
    SEO_UI = json.load(open(os.path.join(ROOT, 'tools/seo_ui.json')))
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
