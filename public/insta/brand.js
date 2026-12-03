/* Brand data for the direct-automation emulator (insta/index.html).
   Youfix: repair and trade-in of smartphones. "Services" are fault types, "classes" are phone brands.
   Prices are the lowest "from" price per brand, taken from web/data/prices.json (demo values). */
window.BRAND = {
  name: 'Youfix',
  handle: 'youfix.minsk',
  initials: 'YF',
  category: 'Ремонт смартфонов · Trade-in',
  city: 'У вокзала',
  address: 'Минск, ул. Ленинградская 3, рядом с ж/д вокзалом',
  phone: '+375 25 749-90-52',
  phoneTel: '+375257499052',
  rating: '★ 4,8 · 84 отзыва в Google',
  // time of opening is unknown: open:0 keeps the emulator out of "night" mode, close:24 = until 00:00
  hours: { text: 'до 00:00', open: 0, close: 24 },
  masters: ['мастер'],
  masterOnDuty: 'Дежурный мастер',
  currency: 'BYN',
  priceNote: 'Цены примерные, «от».',

  links: {
    booking: '../site/#repair',
    bot: '../bot/',
    back: '../'
  },

  classes: [
    { t: 'iPhone', short: 'iPhone', keys: ['iphone', 'айфон', 'apple', 'эпл', 'эппл'] },
    { t: 'Samsung', short: 'Samsung', keys: ['samsung', 'самсунг', 'galaxy', 'галакси'] },
    { t: 'Xiaomi / Redmi', short: 'Xiaomi', keys: ['xiaomi', 'redmi', 'сяоми', 'ксиаоми', 'редми', 'poco'] }
  ],

  // order matters: "не включается" must win over "экран" in «чёрный экран, не включается»
  services: [
    { id: 'power', name: 'Не включается', short: 'Не включается', keys: ['не включ', 'не вкл', 'не грузит', 'черный экран'], p: [50, 40, 40], dur: 'до 2 дней, точнее после диагностики' },
    { id: 'screen', name: 'Замена экрана', short: 'Экран', keys: ['экран', 'дисплей', 'стекл', 'тачскрин', 'сенсор'], p: [150, 90, 90], dur: '~1 час' },
    { id: 'battery', name: 'Замена батареи', short: 'Батарея', keys: ['батар', 'аккум', 'садится', 'разряжа'], p: [60, 50, 50], dur: '~40 минут' },
    { id: 'port', name: 'Разъём зарядки', short: 'Разъём', keys: ['разъем', 'зарядк', 'не заряжа', 'гнезд'], p: [60, 40, 40], dur: '~1,5 часа' },
    { id: 'camera', name: 'Камера', short: 'Камера', keys: ['камер', 'объектив'], p: [80, 50, 50], dur: '~1,5 часа' },
    { id: 'back', name: 'Задняя крышка', short: 'Крышка', keys: ['крышк', 'задн', 'корпус'], p: [90, 30, 30], dur: '~3 часа' },
    { id: 'water', name: 'Попала вода', short: 'Вода', keys: ['вод', 'утоп', 'влаг', 'намок'], p: [50, 40, 40], dur: 'до 3 дней' }
  ],

  // visit slots for "записаться" (opening time unknown: evening slots only)
  times: ['15:00', '16:30', '18:00', '19:00', '20:00', '21:00', '22:00', '23:00'],

  quick: ['Сколько стоит замена экрана?', 'Оцените мой телефон в обмен', 'Где вы находитесь?', 'Готов мой ремонт?'],

  // extra intents, checked before the built-in ones
  intents: [
    { keys: ['обмен', 'trade', 'трейд', 'сдать', 'выкуп', 'оцените мой', 'оценить мой', 'сколько дадите'],
      html: '<p>Оценка за минуту: 5 вопросов о состоянии.</p>',
      buttons: [{ t: 'Оценить на сайте', href: '../site/#tradein', ext: true }, { t: 'Оценить в Telegram-боте', href: '../bot/', ext: true }] },
    { keys: ['готов', 'статус', 'когда забрать', 'можно забирать', 'мой ремонт'],
      html: '<p>Статус - по номеру с квитанции.</p><p>«Готово» бот пришлёт сам.</p>',
      buttons: [{ t: 'Статус на сайте', href: '../site/#status', ext: true }, { t: 'Статус в Telegram-боте', href: '../bot/', ext: true }] }
  ],

  text: {
    priceAll: 'Цены «от» по брендам 👇',
    priceDepends: ', точнее по модели',
    priceBook: 'Записать? Работаем до 00:00.',
    hoursWho: 'Сервис работает ',
    photosChip: 'Примеры работ',
    photosIntro: 'Примеры работ 👇',
    photosOutro: 'Диагностика при вас.',
    bookAsk: 'Что случилось с телефоном?',
    clsAsk: 'Какой у вас телефон?',
    clsLabel: 'Телефон',
    btnSite: 'Калькулятор на сайте',
    btnBot: 'Статус в Telegram-боте',
    afterBook: 'Статус и «Готово» - в Telegram-боте.',
    commentAsk: 'Какой у вас телефон?',
    leadsTitle: 'Заявок за вечер',
    onDuty: 'мастер на месте до 00:00',
    confirmHello: ', добрый вечер!',
    pricePrefix: 'от ',
    clsLower: false,
    asideH1: 'Спросили цену в 23:40 - ответ за 3 секунды',
    asideLead: 'Цена, адрес и запись - без мастера.',
    asideList: '<li><b>Ответ</b> с ценой за 3 секунды</li><li><b>Запись</b> прямо в переписке</li><li><b>Заявка</b> сразу у мастера</li>',
    asideHint: 'Нажмите «Смотреть сценарий». Демо, цены примерные.'
  },

  works: [
    { src: '../img/work-screen-before.svg', tag: 'ДО', cap: 'Разбитый экран при приёмке' },
    { src: '../img/work-screen-after.svg', tag: 'ПОСЛЕ', cap: 'Новый экран, ~1 час' },
    { src: '../img/work-battery.svg', cap: 'Замена батареи, ~40 минут' },
    { src: '../img/work-tradein.svg', cap: 'Trade-in: старый телефон в зачёт' }
  ],

  story: {
    img: '../img/post-screen.svg',
    text: 'Замена экрана за ~1 час · у вокзала до 00:00',
    service: 'screen',
    reply: 'А на Samsung сколько экран?',
    cls: 1
  },

  post: {
    img: '../img/post-screen.svg',
    caption: 'Разбили экран вечером? Работаем до 00:00 у вокзала. Цена по модели - в директ за пару секунд.',
    likes: 64,
    comments: [{ u: 'pasha.minsk', t: 'Быстро поменяли батарею, спасибо' }],
    comment: 'цена?',
    service: 'screen'
  },

  demo: {
    start: '23:41',
    client: { name: 'Марина', handle: 'marina.mnsk', initials: 'М', phone: '+375 29 615-48-20' }
  },

  // demo leads (invented, for the master tab)
  leads: [
    { name: 'Андрей', handle: 'andrei.by', initials: 'А', src: 'direct', time: '23:12', svc: 'battery', cls: 0, day: 1, at: '18:00',
      phone: '+375 29 703-11-58', status: 'new', quote: 'Батарея на 11-м садится к обеду, завтра вечером можно?' },
    { name: 'Ольга', handle: 'olga.mnsk', initials: 'О', src: 'comment', time: '22:16', svc: 'screen', cls: 1,
      status: 'new', quote: 'цена?', note: 'Получила цены в директ, пока без записи' },
    { name: 'Сергей', handle: 'serg_s23', initials: 'С', src: 'story', time: '21:34', svc: 'port', cls: 1, day: 2, at: '20:00',
      phone: '+375 44 582-90-17', status: 'ok', quote: 'Разъём на S23 отходит, посмотрите?' },
    { name: 'Игорь', handle: 'igor.redmi', initials: 'И', src: 'direct', time: '21:08', svc: 'water', cls: 2, day: 1, at: '19:00',
      phone: '+375 33 240-66-91', status: 'no', quote: 'Уронил в воду, не включается', note: 'Клиент принёс сам, без записи' }
  ]
};
