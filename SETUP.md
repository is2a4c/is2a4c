# Как опубликовать профиль

Репозиторий уже собран и закоммичен локально в папке
`C:\Users\brita\Documents\github-profile\is2a4c`.

## 1. Создай репозиторий на GitHub

Открой <https://github.com/new> и создай репозиторий:

- **Repository name:** `is2a4c` (обязательно совпадает с ником)
- **Visibility:** Public
- **Add a README file:** не ставить галочку
- **Add .gitignore / license:** не добавлять

## 2. Запушь

В PowerShell:

```powershell
cd C:\Users\brita\Documents\github-profile\is2a4c
git remote add origin https://github.com/is2a4c/is2a4c.git
git push -u origin main
```

При первом пуше Git Credential Manager откроет окно входа GitHub — войди
через браузер, токен сохранится автоматически.

## 3. Включи автообновление карточек

После пуша открой **Actions → Refresh profile stats → Run workflow**.
Дальше workflow сам обновляет `stats.svg`, `langs.svg` и `heatmap.svg`
каждый день в 03:17 UTC.

## 4. Закрепи проекты

На странице <https://github.com/is2a4c> нажми **Customize your pins**
и выбери:

1. `SLAYBOT`
2. `telegram_bot_schedules`
3. `claude-mods`
4. `EpicStudia`
5. `schedule-parser`
6. `AiAssist`

## Что внутри

| Файл | Назначение |
| --- | --- |
| `README.md` | сам профиль |
| `assets/*.svg` | локальные карточки статистики, языков, heatmap и анимация |
| `scripts/generate_stats.py` | генератор карточек (stdlib, без зависимостей) |
| `.github/workflows/refresh-stats.yml` | ежедневное обновление карточек |

Карточки свои, а не с публичных сервисов: они не ломаются, когда
github-readme-stats или trophy-сервисы недоступны.
