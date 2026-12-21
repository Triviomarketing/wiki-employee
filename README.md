# Wiki Trivio — версия для сотрудника

Открыть: **http://localhost:4174**

Запуск: двойной щелчок по `Запустить Wiki для сотрудника.command` либо `node server.mjs` из этой папки. Сервер слушает только этот компьютер (`127.0.0.1:4174`), поэтому может работать параллельно с основной Wiki Trivio (`4173`). Внешних зависимостей JavaScript и npm не требуется.

## Содержимое

19 маршрутов (Главная страница и 18 разделов базы знаний для роли «Сотрудник»):

- Вход в Trivio (`/login`)
- Ваш профиль (`/your-profile`)
- Рабочий стол (`/dashboard`)
- Поездки (`/trips`)
- Мессенджер (`/messenger`)
- Создание поездки:
  - Авиабилеты (`/flights`)
  - Билеты на поезд (`/train-tickets`)
  - Билеты на автобус (`/bus-tickets`)
  - Комбинированные маршруты (`/combined-routes`)
  - Отели (`/hotels`)
  - Такси (`/taxi`)
  - Трансфер (`/transfer`)
  - «Аэроэкспресс» (`/aeroexpress`)
  - Услуги аэропортов (`/airport-services`)
  - Дополнительные услуги (`/additional-services`)
- Travel Plan (`/travel-plan`)
- Режим «Отпуск» (`/vacation-mode`)
- MAX-бот (`/max-bot`)

Визуальная оболочка, типографика (TT Neoris 400/500/600), сглаживание углов 60% (`figma-squircle`), галереи, модальные просмотры скриншотов и индикатор прокрутки полностью совпадают с основной Wiki Trivio.

## Проверка

```bash
node --check server.mjs && node --check public/app.js
python3 scripts/verify.py
```

## Публикация на GitHub Pages и свой домен

Пошаговая инструкция по пушу в GitHub, автоматическому деплою через GitHub Actions и подключению своего домена: [`DEPLOY-GITHUB-PAGES.md`](DEPLOY-GITHUB-PAGES.md).
