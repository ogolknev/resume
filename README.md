# Resume

Данные резюме хранятся в `src/data/resume.json`: имя и контакты,
опыт и достижения, навыки, образование и языки. Это единственный
источник данных для страницы Astro и PDF; сервер и отдельная база не нужны.
Дизайн страницы задаётся в `src/pages/index.astro`, дизайн одноколоночного
PDF — в `scripts/build_pdf.py`.

## Локальная сборка

Нужны Node.js 24, pnpm 11.25, Python 3 (с ReportLab), Noto Sans и Poppler
(для проверки). На Ubuntu: `sudo apt-get install fonts-noto-core poppler-utils`.
Для другой ОС можно указать `RESUME_FONT_DIR` — папку с
`NotoSans-Regular.ttf` и `NotoSans-Bold.ttf`.

```sh
python3 -m pip install -r requirements.txt
pnpm install --frozen-lockfile
pnpm build
python3 scripts/check_build.py
pnpm preview
```

Команда `pnpm build` создаёт HTML и свежий PDF в `dist/`.
Для режима разработки: `pnpm pdf`, затем `pnpm dev`;
повтори `pnpm pdf` после правок данных, если нужен свежий PDF в dev.

## GitHub Pages

Один раз включи **Settings → Pages → Build and deployment → Source →
GitHub Actions**. После этого push в `main` или ручной запуск
**Publish resume to GitHub Pages** из `main` соберёт, проверит и опубликует оба
формата. Pull request только проверяет сборку. Не нужен отдельный токен и
больше не требуется вручную обновлять ветку `gh-pages`.

Адреса остаются прежними: [сайт](https://ogolknev.github.io/resume/) и
[PDF](https://ogolknev.github.io/resume/nikita-ogolknev-resume.pdf).
