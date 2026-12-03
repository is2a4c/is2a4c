# ISAAC

Пишу ботов и автоматизацию: Telegram, MAX, Discord. Ещё делаю инструменты
для Claude Code. На GitHub с 2021 года, участник [ZeroByte-RU](https://github.com/ZeroByte-RU).

Python, JavaScript, TypeScript, Node.js, MongoDB, SQLite, Docker, PowerShell, Proxmox.

## Проекты

### [SLAYBOT](https://github.com/is2a4c/SLAYBOT)

Discord-бот для модерации и жизни сервера: AutoMod, OCR-детект спама
по картинкам, музыка через Lavalink, тикеты, экономика и розыгрыши.
Тяжёлые OCR- и vision-задачи могут уходить на SlayNode — отдельные воркеры,
которым не передаются токен бота и доступ к MongoDB.

`Node.js 24` `discord.js v14` `MongoDB` `Lavalink`

[Код](https://github.com/is2a4c/SLAYBOT) ·
[Добавить на сервер](https://discord.com/api/oauth2/authorize?client_id=1228720060219129856&scope=bot+applications.commands&permissions=1374891928950) ·
[Документация](https://github.com/is2a4c/SLAYBOT/blob/main/docs/SUMMARY.md) ·
[Сайт](https://slaybot.televibe.host/slaybot)

### [telegram_bot_schedules](https://github.com/is2a4c/telegram_bot_schedules)

Бот расписаний медиа-команды. Собирает график с равномерной нагрузкой,
опрашивает каждого назначенного, ищет замены и публикует готовый текст.
Одна установка обслуживает несколько команд, у каждой свой ростер,
роли и автопилот.

`Python` `aiogram 3` `SQLite` `Telegram` `MAX`

### [claude-mods](https://github.com/is2a4c/claude-mods)

Плагины для Claude Code без зависимостей. `pulse` держит на виду баланс
DeepSeek и цену текущей сессии, `budget` ведёт журнал расходов и считает
дневной лимит в рублях, `deepseek-peak` предупреждает о peak-часах DeepSeek.

`TypeScript`

```
/plugin install pulse --marketplace is2a4c/claude-mods
```

### [EpicStudia](https://github.com/is2a4c/EpicStudia) · [API](https://github.com/is2a4c/EpicStudiaApi)

Веб-приложение для фильмов: просмотр, комментарии, пользователи.
Серверная часть вынесена в отдельный репозиторий.

`JavaScript` `GitHub Actions`

### [schedule-parser](https://github.com/is2a4c/schedule-parser)

CLI для PDF с изменениями расписания: разбирает файл, отдаёт таблицу или JSON
и умеет править сохранённое расписание.

`Python 3.10+`

## Ещё

- [AiAssist](https://github.com/is2a4c/AiAssist) — ассистент на Python с Rust-частью.
- [TgAIBotForTheStars](https://github.com/is2a4c/TgAIBotForTheStars) — шаблон Telegram-бота на aiogram 3.
- ZeroByte-RU — закрытый ZErp, в нём я веду ботовую часть.

## Связь

Issues в репозиториях. Discord — [сервер SLAYBOT](https://discord.gg/6D5ZpJy4Eg).
