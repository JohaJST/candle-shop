"""Демо-каталог по постам KE Candles. Переводы всегда в порядке (ru, uz, en).

Из постов взяты фото, цены, описания, объём 65 мл и список книг.
Список ароматов и наборы цветов — пример, их нужно заменить настоящими в админке.
"""

SITE = {
    "telegram_channel": "https://t.me/kecandels_tashkent",
    "order_username": "khamraeva_e",
    "hero_title": (
        "Добро пожаловать в пространство тепла и уюта",
        "Iliqlik va shinamlik maskaniga xush kelibsiz",
        "Welcome to a place of warmth and comfort",
    ),
    "hero_text": (
        "Авторские ароматические свечи и подарочные боксы. Они помогают замедлиться, расслабиться и подарить себе или близким немного тепла.",
        "Mualliflik xushbo‘y shamlari va sovg‘a qutilari. Ular bir oz sekinlashishga, dam olishga hamda o‘zingizga va yaqinlaringizga iliqlik ulashishga yordam beradi.",
        "Handmade scented candles and gift boxes that help you slow down, unwind and share a little warmth with someone you love.",
    ),
    "about_title": (
        "Каждая свеча — особенная история",
        "Har bir sham — alohida bir hikoya",
        "Every candle is a story of its own",
    ),
    "about_text": (
        "Мы только начинаем свой путь, поэтому для нас важны каждая свеча, каждый подарочный бокс и каждый заказ. Мы вкладываем душу в каждую деталь и ежедневно становимся лучше.\n\nМы открыты к вашим отзывам и пожеланиям: именно благодаря вам мы растём и создаём всё более красивые изделия. Спасибо, что решили стать частью нашего пути.",
        "Biz yo‘limizni endigina boshladik, shuning uchun har bir sham, har bir sovg‘a qutisi va har bir buyurtma biz uchun qadrli. Har bir detalga mehrimizni beramiz va kundan kunga yaxshilanib boramiz.\n\nFikr va istaklaringizni doim kutamiz: aynan siz tufayli o‘samiz va yanada chiroyli buyumlar yaratamiz. Yo‘limizning bir qismi bo‘lganingiz uchun rahmat.",
        "We are only at the start of our journey, so every candle, every gift box and every order matters to us. We put our heart into each detail and get a little better every day.\n\nWe welcome your feedback and wishes: it is thanks to you that we grow and make ever more beautiful things. Thank you for becoming part of our journey.",
    ),
    "delivery_text": (
        "Доставляем по Ташкенту.\nСтоимость и время доставки согласуем в Telegram после заказа.\nКаждую свечу бережно упаковываем, чтобы она доехала целой.",
        "Toshkent bo‘ylab yetkazib beramiz.\nYetkazib berish narxi va vaqtini buyurtmadan so‘ng Telegram orqali kelishamiz.\nHar bir shamni butun yetib borishi uchun ehtiyotkorlik bilan o‘raymiz.",
        "We deliver within Tashkent.\nThe delivery price and time are agreed in Telegram after you order.\nEvery candle is wrapped with care so it arrives in one piece.",
    ),
    "care_text": (
        "При первом зажигании дайте воску расплавиться до краёв.\nПодрезайте фитиль до 5 мм перед каждым зажиганием.\nНе оставляйте горящую свечу без присмотра, рядом с детьми и животными.",
        "Birinchi marta yoqqanda mum chetlarigacha erishini kuting.\nHar safar yoqishdan oldin pilikni 5 mm gacha qisqartiring.\nYonayotgan shamni qarovsiz, bolalar va hayvonlar yonida qoldirmang.",
        "On the first burn, let the wax melt all the way to the edges.\nTrim the wick to 5 mm before each lighting.\nNever leave a burning candle unattended or near children and pets.",
    ),
    "city": ("Ташкент", "Toshkent", "Tashkent"),
}

CATEGORIES = {
    "in-glass": ("Свечи в стекле", "Shisha idishdagi shamlar", "Candles in glass"),
    "shaped": ("Фигурные свечи", "Shaklli shamlar", "Sculpted candles"),
    "mini": ("Мини-свечи", "Mini shamlar", "Mini candles"),
    "gift-boxes": ("Подарочные боксы", "Sovg‘a qutilari", "Gift boxes"),
}

# код: (название, вид, фильтр, {ключ: (название, подпись, цвет)})
GROUPS = {
    "aroma": (
        ("Аромат", "Hid", "Scent"),
        "chip",
        True,
        {
            "vanilla": (("Ваниль", "Vanil", "Vanilla"), ("мягкий, сливочный", "mayin, qaymoqli", "soft and creamy"), ""),
            "lavender": (("Лаванда", "Lavanda", "Lavender"), ("спокойный, травяной", "tinch, giyohli", "calm and herbal"), ""),
            "cinnamon": (("Корица и апельсин", "Dolchin va apelsin", "Cinnamon and orange"), ("пряный, зимний", "ziravorli, qishki", "spicy and wintry"), ""),
            "rose": (("Роза", "Atirgul", "Rose"), ("цветочный, нежный", "gulli, nozik", "floral and gentle"), ""),
            "cotton": (("Свежий хлопок", "Toza paxta", "Fresh cotton"), ("чистый, лёгкий", "toza, yengil", "clean and light"), ""),
        },
    ),
    "color": (
        ("Цвет", "Rang", "Colour"),
        "swatch",
        True,
        {
            "milk": (("Молочный", "Sutrang", "Milk"), None, "#F3E8D2"),
            "powder": (("Пудровый", "Kukunrang pushti", "Powder pink"), None, "#B8707C"),
            "scarlet": (("Алый", "Qirmizi", "Scarlet"), None, "#A3122A"),
            "chocolate": (("Шоколадный", "Shokolad", "Chocolate"), None, "#5A3828"),
        },
    ),
    "flower": (
        ("Цветок внутри", "Ichidagi gul", "Flower inside"),
        "swatch",
        True,
        {
            "violet": (("Синие цветы", "Ko‘k gullar", "Blue flowers"), None, "#4B3A8C"),
            "pink": (("Розовые цветы", "Pushti gullar", "Pink flowers"), None, "#C2394F"),
            "golden": (("Золотистые цветы", "Tillarang gullar", "Golden flowers"), None, "#C39A3E"),
        },
    ),
    "decor": (
        ("Декор", "Bezak", "Decoration"),
        "chip",
        False,
        {
            "none": (("Без декора", "Bezaksiz", "No decoration"), None, ""),
            "yellow": (("Жёлтый", "Sariq", "Yellow"), None, ""),
            "blue": (("Голубой", "Havorang", "Light blue"), None, ""),
            "custom": (("Другой оттенок", "Boshqa rang", "Another shade"), ("уточним в Telegram", "Telegramda aniqlashtiramiz", "we will agree in Telegram"), ""),
        },
    ),
    "book": (
        ("Книга в боксе", "Qutidagi kitob", "Book in the box"),
        "chip",
        False,
        {
            "walk": (("Спеши любить", "Спеши любить", "A Walk to Remember"), ("Николас Спаркс", "Nikolas Sparks", "Nicholas Sparks"), ""),
            "notebook": (("Дневник памяти", "Дневник памяти", "The Notebook"), ("Николас Спаркс", "Nikolas Sparks", "Nicholas Sparks"), ""),
            "haven": (("Тихая гавань", "Тихая гавань", "Safe Haven"), ("Николас Спаркс", "Nikolas Sparks", "Nicholas Sparks"), ""),
            "choice": (("Выбор", "Выбор", "The Choice"), ("Николас Спаркс", "Nikolas Sparks", "Nicholas Sparks"), ""),
            "pride": (("Гордость и предубеждение", "Гордость и предубеждение", "Pride and Prejudice"), ("Джейн Остин", "Jeyn Osten", "Jane Austen"), ""),
            "eyre": (("Джейн Эйр", "Джейн Эйр", "Jane Eyre"), ("Шарлотта Бронте", "Sharlotta Bronte", "Charlotte Brontë"), ""),
            "worlds": (("Такие разные миры", "Такие разные миры", "Такие разные миры"), ("Фэя Моран", "Feya Moran", "Faya Moran"), ""),
        },
    ),
}

AROMAS = ["vanilla", "lavender", "cinnamon", "rose", "cotton"]


def aromas(default):
    return [("aroma", key, 0, key == default) for key in AROMAS]


# Фото других цветов, цветов внутри и книг — примерка: перекрашенные исходные снимки, не настоящая съёмка.
# images: (файл, фитиль x%, фитиль y%, "группа:ключ" варианта или None); options: (группа, ключ, доплата, по умолчанию)
PRODUCTS = [
    {
        "category": "shaped",
        "price": 150_000,
        "is_new": True,
        "name": ("Зимняя шишка", "Qishki qarag‘ay g‘uddasi", "Winter Pinecone"),
        "summary": (
            "Свеча в форме шишки в нежном пудровом оттенке",
            "Nozik kukunrang pushti tusdagi g‘udda shaklidagi sham",
            "A pinecone candle in a gentle powder shade",
        ),
        "description": (
            "Когда за окном становится холоднее, особенно хочется окружить себя теплом, уютом и красивыми деталями.\n\nСвеча в форме шишки — маленькое напоминание о праздниках. Нежный пудровый оттенок и изящная форма дополнят ваш зимний интерьер.\n\nДобавьте немного праздничного настроения в свой дом или подарите частичку зимнего волшебства близким.",
            "Tashqarida sovuq tushganda o‘zingizni iliqlik, shinamlik va chiroyli detallar bilan o‘ragingiz keladi.\n\nG‘udda shaklidagi sham — bayramlarni eslatuvchi kichik buyum. Nozik kukunrang tus va nafis shakl qishki interyeringizni to‘ldiradi.\n\nUyingizga bayram kayfiyatini qo‘shing yoki yaqinlaringizga qish sehridan bir parcha sovg‘a qiling.",
            "When it gets colder outside, you want to surround yourself with warmth, comfort and beautiful details.\n\nThis pinecone candle is a small reminder of the holidays. Its gentle powder shade and graceful shape complete a winter interior.\n\nBring a festive mood into your home or give someone close a little winter magic.",
        ),
        "images": [
            ("pinecone", 47.2, 22.9, "color:powder"),
            ("pinecone-milk", 47.2, 22.9, "color:milk"),
            ("pinecone-chocolate", 47.2, 22.9, "color:chocolate"),
        ],
        "options": [("color", "powder", 0, True), ("color", "milk", 0, False), ("color", "chocolate", 0, False), *aromas("cinnamon")],
    },
    {
        "category": "in-glass",
        "price": 110_000,
        "name": ("Алая роза", "Qirmizi atirgul", "Scarlet Rose"),
        "summary": (
            "Вдохновлена сказкой «Красавица и Чудовище»",
            "«Go‘zal va Maxluq» ertagidan ilhomlangan",
            "Inspired by the tale of Beauty and the Beast",
        ),
        "description": (
            "Эта свеча словно хранит в себе частичку волшебства.\n\nНежные молочные оттенки, розовая основа и алая роза в центре напоминают о сказочной истории любви, красоты и настоящего чуда.\n\nПусть немного сказки поселится и в вашем доме.",
            "Bu sham go‘yo o‘zida sehrning bir parchasini saqlaydi.\n\nNozik sutrang tuslar, pushti asos va markazdagi qirmizi atirgul sevgi, go‘zallik va haqiqiy mo‘jiza haqidagi ertakni eslatadi.\n\nErtakning bir parchasi sizning uyingizda ham yashasin.",
            "This candle seems to hold a little piece of magic.\n\nSoft milky tones, a pink base and a scarlet rose at its heart recall a fairy tale of love, beauty and real wonder.\n\nLet a little of that tale settle in your home.",
        ),
        "images": [("rose", 53.2, 27.2, "color:scarlet"), ("rose-powder", 53.2, 27.2, "color:powder")],
        "options": [("color", "scarlet", 0, True), ("color", "powder", 0, False), *aromas("rose")],
    },
    {
        "category": "in-glass",
        "price": 120_000,
        "is_new": True,
        "name": ("Осень встречает зиму", "Kuz qish bilan uchrashganda", "Autumn Meets Winter"),
        "summary": (
            "Корица, сушёный апельсин и нежная зелень",
            "Dolchin, quritilgan apelsin va nozik ko‘kat",
            "Cinnamon, dried orange and delicate greenery",
        ),
        "description": (
            "Сочетание натуральных декоративных элементов: корицы, сушёного апельсина и нежной зелени.\n\nЕсли вам хочется чего-то атмосферного, с нотками осеннего уюта и предвкушением зимних вечеров, этот вариант точно заслуживает внимания.\n\nТёплая эстетика и маленькая деталь, которая преобразит ваш интерьер.",
            "Tabiiy bezaklar uyg‘unligi: dolchin, quritilgan apelsin va nozik ko‘kat.\n\nKuz shinamligi va qish oqshomlarini kutish hissini istasangiz, bu sham aynan siz uchun.\n\nIliq estetika va interyeringizni o‘zgartiradigan kichik detal.",
            "A blend of natural decoration: cinnamon, dried orange and delicate greenery.\n\nIf you want something atmospheric, with autumn comfort and the promise of winter evenings, this one deserves your attention.\n\nA warm look and a small detail that transforms a room.",
        ),
        "images": [("autumn-winter", 49.1, 28.6, None)],
        "options": aromas("cinnamon"),
    },
    {
        "category": "shaped",
        "price": 140_000,
        "is_new": True,
        "name": ("Bubble Candle", "Bubble Candle", "Bubble Candle"),
        "summary": (
            "Необычная форма и нежный молочный оттенок",
            "G‘ayrioddiy shakl va nozik sutrang tus",
            "An unusual shape in a soft milky shade",
        ),
        "description": (
            "Одна из самых востребованных и популярных моделей появилась в KE Candles.\n\nНеобычная форма, нежный молочный оттенок и минималистичный дизайн, который дополнит любой интерьер.\n\nЕсли вы давно хотели такую свечу, самое время порадовать себя или близких.",
            "Eng ommabop modellardan biri nihoyat KE Candles’da.\n\nG‘ayrioddiy shakl, nozik sutrang tus va har qanday interyerga mos minimalistik dizayn.\n\nAnchadan beri shunday sham istagan bo‘lsangiz, o‘zingizni yoki yaqinlaringizni xursand qilish vaqti keldi.",
            "One of the most loved and requested shapes has arrived at KE Candles.\n\nAn unusual form, a soft milky shade and a minimalist design that suits any interior.\n\nIf you have wanted one for a while, now is the time to treat yourself or someone close.",
        ),
        "images": [
            ("bubble", 48.9, 30.0, "color:milk"),
            ("bubble-powder", 48.9, 30.0, "color:powder"),
            ("bubble-chocolate", 48.9, 30.0, "color:chocolate"),
        ],
        "options": [("color", "milk", 0, True), ("color", "powder", 0, False), ("color", "chocolate", 0, False), *aromas("vanilla")],
    },
    {
        "category": "in-glass",
        "price": 130_000,
        "name": ("Синий луг", "Ko‘k o‘tloq", "Blue Meadow"),
        "summary": (
            "Свеча с авторским декором из сухоцветов",
            "Quritilgan gullardan mualliflik bezagi bilan sham",
            "A candle with handmade dried-flower decoration",
        ),
        "description": (
            "Натуральный воск и сухоцветы, застывшие в прозрачном слое на дне стакана.\n\nНасыщенный аромат наполняет всю комнату.\n\nИдеально для уютных вечеров и в подарок.",
            "Tabiiy mum va stakan tubidagi shaffof qatlamda qotgan quritilgan gullar.\n\nTo‘yingan hid butun xonani to‘ldiradi.\n\nShinam oqshomlar va sovg‘a uchun juda mos.",
            "Natural wax with dried flowers suspended in a clear layer at the bottom of the glass.\n\nIts rich scent fills the whole room.\n\nPerfect for cosy evenings and as a gift.",
        ),
        "images": [("violet-meadow", 51.9, 14.3, "flower:violet"), ("violet-meadow-pink", 51.9, 14.3, "flower:pink")],
        "options": [("flower", "violet", 0, True), ("flower", "pink", 0, False), *aromas("lavender")],
    },
    {
        "category": "in-glass",
        "price": 130_000,
        "is_new": True,
        "name": ("Нежность", "Noziklik", "Tenderness"),
        "summary": (
            "Розовые цветы внутри и деревянная крышка",
            "Ichida pushti gullar va yog‘och qopqoq",
            "Pink flowers inside and a wooden lid",
        ),
        "description": (
            "Нежность в каждой детали. Наша любимая свеча с декоративными цветочками в новом исполнении.\n\nРаньше она была только с синими цветочками, а теперь мы добавили нежный розовый оттенок. Два варианта — два разных настроения, но одинаково уютная атмосфера.\n\nИдеальный акцент для интерьера или милый подарок для близкого человека.",
            "Har bir detalda noziklik. Bezakli gulchalari bor sevimli shamimiz yangi ko‘rinishda.\n\nIlgari u faqat ko‘k gulchalar bilan edi, endi esa nozik pushti tusni qo‘shdik. Ikki variant — ikki xil kayfiyat, lekin bir xil shinam muhit.\n\nInteryer uchun ajoyib urg‘u yoki yaqin insoningizga yoqimli sovg‘a.",
            "Tenderness in every detail. Our favourite flower candle has a new look.\n\nIt used to come only with blue flowers, and now we have added a gentle pink. Two versions, two moods, the same cosy atmosphere.\n\nA lovely accent for your interior or a sweet gift for someone close.",
        ),
        "images": [("tenderness", 52.6, 29.6, "flower:pink"), ("tenderness-violet", 52.6, 29.6, "flower:violet")],
        "options": [("flower", "pink", 0, True), ("flower", "violet", 0, False), *aromas("rose")],
    },
    {
        "category": "in-glass",
        "price": 120_000,
        "name": ("Золотой венок", "Oltin gulchambar", "Golden Wreath"),
        "summary": (
            "Венок из сухоцветов по краю стакана",
            "Stakan chetida quritilgan gullardan gulchambar",
            "A wreath of dried flowers around the rim",
        ),
        "description": (
            "Новый авторский декор: золотистые сухоцветы выложены венком вокруг фитиля.\n\nНатуральный воск и насыщенный аромат на всю комнату.\n\nИдеально для уютных вечеров и в подарок.",
            "Yangi mualliflik bezagi: tillarang quritilgan gullar pilik atrofida gulchambar qilib terilgan.\n\nTabiiy mum va butun xonaga yetadigan to‘yingan hid.\n\nShinam oqshomlar va sovg‘a uchun juda mos.",
            "Our new handmade decoration: golden dried flowers laid in a wreath around the wick.\n\nNatural wax and a rich scent that fills the room.\n\nPerfect for cosy evenings and as a gift.",
        ),
        "images": [("golden-wreath", None, None, "flower:golden")],
        "options": [("flower", "golden", 0, True), *aromas("vanilla")],
    },
    {
        "category": "mini",
        "price": 35_000,
        "volume_ml": 65,
        "is_new": True,
        "name": ("Мини-свеча", "Mini sham", "Mini Candle"),
        "summary": (
            "Для кухни, шкафа и автомобиля",
            "Oshxona, shkaf va avtomobil uchun",
            "For the kitchen, the wardrobe and the car",
        ),
        "description": (
            "Ароматическая свеча в мини-стаканчике. Создаёт приятный, лёгкий аромат без излишней приторности.\n\nА дизайн — на ваш вкус. Можно выбрать жёлтое или голубое оформление, любой другой оттенок или вовсе оставить свечу без декора. Мы создадим вариант вместе с вами!",
            "Mini stakandagi xushbo‘y sham. Ortiqcha o‘tkir bo‘lmagan yoqimli, yengil hid taratadi.\n\nDizayn esa sizning didingizga ko‘ra. Sariq yoki havorang bezak, istalgan boshqa tus yoki umuman bezaksiz variantni tanlash mumkin. Variantni siz bilan birga yaratamiz!",
            "A scented candle in a tiny glass. It gives a pleasant, light scent that is never too sweet.\n\nThe design is up to you. Choose yellow or light blue decoration, any other shade, or leave the candle plain. We will create it together with you!",
        ),
        "images": [
            ("mini-decor", None, None, "decor:yellow"),
            ("mini-blue", None, None, "decor:blue"),
            ("mini-custom", None, None, "decor:custom"),
            ("mini-plain", 48.9, 37.5, "decor:none"),
        ],
        "options": [("decor", "yellow", 10_000, True), ("decor", "blue", 10_000, False), ("decor", "custom", 10_000, False), ("decor", "none", 0, False), *aromas("cotton")],
    },
    {
        "category": "gift-boxes",
        "price": 320_000,
        "name": ("Подарочный бокс", "Sovg‘a qutisi", "Gift Box"),
        "summary": (
            "Свеча с сухоцветами и книга на ваш выбор",
            "Quritilgan gulli sham va siz tanlagan kitob",
            "A dried-flower candle and a book of your choice",
        ),
        "description": (
            "Не просто подарок, а готовая атмосфера. Аромат, любимая история и уют, красиво собранные в одном боксе.\n\nВыберите книгу, а мы соберём бокс и перевяжем его лентой.\n\nИдеально для особенных людей и особенных моментов.",
            "Shunchaki sovg‘a emas, tayyor muhit. Hid, sevimli hikoya va shinamlik bitta qutida chiroyli jamlangan.\n\nKitobni tanlang, biz esa qutini yig‘ib, lenta bilan bog‘laymiz.\n\nAlohida insonlar va alohida lahzalar uchun juda mos.",
            "More than a gift: a whole atmosphere. Scent, a favourite story and comfort, beautifully packed in one box.\n\nChoose the book, and we will put the box together and tie it with a ribbon.\n\nPerfect for special people and special moments.",
        ),
        "images": [
            ("gift-box", None, None, "book:walk"),
            *((f"gift-{key}", None, None, f"book:{key}") for key in GROUPS["book"][3] if key != "walk"),
        ],
        "options": [("book", key, 0, key == "walk") for key in GROUPS["book"][3]] + aromas("lavender"),
    },
]
