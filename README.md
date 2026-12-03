# Youfix: предложение, сайт и Telegram-бот (демо)

Демо для сервиса ремонта и trade-in смартфонов Youfix («Честный сервис»), Минск, ул. Ленинградская 3, у ж/д вокзала. Сделано без участия бизнеса, чтобы показать идею.

Живая ссылка: https://guzerchuk.site/demo/youfix/

| Путь | Что это | URL |
| --- | --- | --- |
| `public/index.html` | КП: что вижу, что предлагаю (сайт, бот, директ), три живых демо, цена $490, план | `/demo/youfix/` |
| `public/tokens.css` | Палитра Youfix (графит + электрический синий #2F6BFF), шрифты Onest + JetBrains Mono. Те же значения в `web/app/globals.css` | |
| `public/bot/index.html` | Веб-эмулятор Telegram-бота: вид клиента и мастера, сценарий | `/demo/youfix/bot/` |
| `public/insta/` | Эмулятор директа Instagram: `index.html` из akvamir (добавлены необязательные `B.text` и `B.intents`), данные Youfix в `brand.js` | `/demo/youfix/insta/` |
| `public/img/` | OG-картинка и нарисованные SVG-иллюстрации для директа (без фото) | |
| `public/site/` | Статический экспорт Next.js (собирается, руками не править) | `/demo/youfix/site/` |
| `public/data/` | Копия `web/data/*.json` для эмулятора бота (собирается) | |
| `web/` | Исходники сайта: Next.js 14 (App Router), Tailwind, TypeScript | |
| `web/data/` | **Единый источник данных**: цены, модели, б/у, контакты, демо-заказы | |
| `bot/` | Настоящий бот: Python 3.11, aiogram 3, SQLite, HTTP API заявок. См. `bot/README.md` | |
| `SHOWCASE.md` | Сценарий показа на 2 минуты и вопросы владельцу | |

## Запуск за 5 минут

Сайт:

```bash
cd web
npm i
npm run dev        # http://localhost:3000/demo/youfix/site/
```

Бот (нужен токен от @BotFather):

```bash
cd bot
uv venv -p 3.11 .venv && uv pip install -p .venv/bin/python -r requirements-dev.txt
cp .env.example .env     # BOT_TOKEN=..., ADMIN_IDS=<ваш telegram id>
.venv/bin/python -m youfix_bot.main
```

## Где менять

| Что | Где |
| --- | --- |
| Цены ремонта (по классу модели), сроки, виды поломок | `web/data/prices.json` → `classes`, `faults` |
| Цена конкретной модели (поверх класса) | `web/data/prices.json` → `models[].prices` |
| Модели, память, базовые цены обмена | `web/data/prices.json` → `models[]`, `models[].tradeIn` |
| Вопросы и множители trade-in | `web/data/prices.json` → `tradeIn.questions` |
| Б/у в наличии | `web/data/catalog.json` |
| Название (Youfix / Честный сервис), адрес, часы, телефон, Viber, имя бота, рейтинг | `web/data/config.json` |
| Демо-номера заказов (1024-1026) | `web/data/orders.json` |
| Тексты и блоки сайта | `web/components/*.tsx` |
| Формула цены и оценки обмена | `web/lib/pricing.ts` и зеркало `bot/youfix_bot/pricing.py` |

Сайт, бот и эмулятор бота читают одни и те же JSON. Цены «от» в `public/insta/brand.js` выписаны из `prices.json` руками: при смене прайса обновите и их. После правки JSON: пересобрать сайт (`npm run export`) и перезапустить бота.

`config.json` → `botUsername` сейчас заглушка `YoufixDemoBot`: после создания бота впишите его имя без @, иначе кнопки «Продолжить в Telegram» ведут в никуда.

## Сборка и деплой демо

```bash
cd web && npm run export          # next build + копия out/ в ../public/site/ и data/*.json в ../public/data/
cd ~/Desktop/lead-demos && ./deploy.sh youfix
```

`deploy.sh` без `--api`: флаг `--api` проксирует на общий API демо (порт 8796), а этому сайту нужен бот на 8811. Что настроить в nginx, когда появится токен, описано в `bot/README.md`.

Пути: сайт собран с `basePath: '/demo/youfix/site'`, заявки идут на `/demo/youfix/api/lead`, статус на `/demo/youfix/api/order/<номер>` (`NEXT_PUBLIC_API_BASE` в `web/next.config.mjs`). Пока бот не задеплоен, сайт показывает успех и ссылку «Продолжить в Telegram», статус берёт из `orders.json`.

## Деплой на свой домен

- **Сайт на Vercel**: в настройках проекта задать `NEXT_PUBLIC_BASE_PATH=""` (убирает basePath) и `NEXT_PUBLIC_API_BASE=https://<домен бота>/demo/youfix/api` или свой путь. `output: 'export'` можно оставить: Vercel отдаст статику. В `config.json` поменять `siteUrl`.
- **Бот**: `cd bot && docker compose up -d --build` (см. `bot/README.md`). Для заявок с сайта с другого домена нужен CORS или прокси того же домена.

## Проверки

```bash
cd web && npm run build                       # должно пройти без ошибок
cd bot && .venv/bin/python -m pytest -q       # 57 тестов
cd bot && .venv/bin/python -m youfix_bot.main --check   # сухой старт без токена
```

Автор: Дмитрий Гузерчук, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
