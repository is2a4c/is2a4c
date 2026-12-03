<img src="assets/header.svg" alt="ISAAC — боты, автоматизация и инструменты для AI-агентов" width="100%">

Пишу ботов и автоматизацию. Основное — Telegram, MAX и Discord; ещё инструменты
для Claude Code. Участник [ZeroByte-RU](https://github.com/ZeroByte-RU).

## 01 · Проекты

### SLAYBOT

Discord-платформа для модерации и жизни сервера: AutoMod, OCR-детект спама
по картинкам, музыка через Lavalink, тикеты, экономика, розыгрыши.
OCR- и vision-задачи могут уходить на SlayNode — отдельные воркеры,
которым не передаются токен бота и доступ к MongoDB.

`Node.js 24` `discord.js v14` `MongoDB` `Lavalink`

[код](https://github.com/is2a4c/SLAYBOT) ·
[добавить на сервер](https://discord.com/api/oauth2/authorize?client_id=1228720060219129856&scope=bot+applications.commands&permissions=1374891928950) ·
[документация](https://github.com/is2a4c/SLAYBOT/blob/main/docs/SUMMARY.md) ·
[сайт](https://slaybot.televibe.host/slaybot)

### telegram_bot_schedules

Бот расписаний медиа-команды. Собирает график с равномерной нагрузкой,
опрашивает каждого назначенного, ищет замены и публикует готовый текст.
Одна установка обслуживает несколько команд, у каждой свой ростер,
роли и автопилот.

`Python` `aiogram 3` `SQLite` `Telegram` `MAX`

[код](https://github.com/is2a4c/telegram_bot_schedules)

### claude-mods

Плагины для Claude Code без зависимостей. `pulse` держит на виду баланс
DeepSeek и цену текущей сессии, `budget` ведёт журнал расходов и считает
дневной лимит в рублях, `deepseek-peak` предупреждает о peak-часах DeepSeek.

`TypeScript`

```
/plugin install pulse --marketplace is2a4c/claude-mods
```

### EpicStudia · [API](https://github.com/is2a4c/EpicStudiaApi)

Веб-приложение для фильмов: просмотр, комментарии, пользователи.
Серверная часть вынесена в отдельный репозиторий.

`JavaScript` `GitHub Actions`

[код](https://github.com/is2a4c/EpicStudia)

### schedule-parser

CLI для PDF с изменениями расписания: разбирает файл, отдаёт таблицу или JSON
и умеет править сохранённое расписание.

`Python 3.10+`

[код](https://github.com/is2a4c/schedule-parser)

---

## 02 · Сейчас

- **SLAYBOT v3** — распределённые воркеры и OCR-детект.
- **telegram_bot_schedules** — автопилот, замены и публикация расписания.
- **claude-mods** — три плагина: `pulse`, `budget`, `deepseek-peak`.

## 03 · Стек

**Боты** — Python, aiogram, discord.js, Telegram Bot API, MAX  
**Данные** — MongoDB, SQLite  
**Инфраструктура** — Docker, GitHub Actions, Proxmox, PowerShell

## 04 · Ещё

- [AiAssist](https://github.com/is2a4c/AiAssist) — ассистент на Python с Rust-частью.
- [TgAIBotForTheStars](https://github.com/is2a4c/TgAIBotForTheStars) — шаблон Telegram-бота на aiogram 3.
- ZeroByte-RU — закрытый ZErp, в нём я веду ботовую часть.

## 05 · Связь

Issues в репозиториях. Discord — [сервер SLAYBOT](https://discord.gg/6D5ZpJy4Eg).
