# Резюме Никиты Оголкнева

| Направление | Кратко, 1 страница | Подробно, 2 страницы |
| --- | --- | --- |
| React и TypeScript | [Сайт](https://ogolknev.github.io/resume/) · [PDF](https://ogolknev.github.io/resume/nikita-ogolknev-react-brief.pdf) | [Сайт](https://ogolknev.github.io/resume/full/) · [PDF](https://ogolknev.github.io/resume/nikita-ogolknev-react.pdf) |
| Производительность и инфраструктура | [Сайт](https://ogolknev.github.io/resume/performance/) · [PDF](https://ogolknev.github.io/resume/nikita-ogolknev-performance-brief.pdf) | [Сайт](https://ogolknev.github.io/resume/performance/full/) · [PDF](https://ogolknev.github.io/resume/nikita-ogolknev-performance.pdf) |

Каждая версия открывается по прямой ссылке. При смене направления сайт сохраняет выбранный объём резюме.
Кнопка «Скачать PDF» на каждой странице ведёт к соответствующему файлу.
По [прежней ссылке на PDF](https://ogolknev.github.io/resume/nikita-ogolknev-resume.pdf) доступна краткая версия для React.

## Как обновить резюме

Сайт и PDF используют общие данные из [src/data/resume.json](src/data/resume.json).
В `positions` хранятся места работы, должности и даты. У каждого направления в `tracks`
есть описание опыта в `experience` и адреса страниц и файлов в `versions`.
Ключи `brief` и `full` отвечают за краткую и подробную версии.

В текстах достижений можно выделить `**результат**` и добавить ссылку вида `[Демо](lms)`.
Адрес берётся из `links`. Перенос строки `\n` задаёт начало новой строки в PDF.
На сайте текст переносится по ширине экрана.

## Локальная сборка

Для сборки нужны Node.js 24, pnpm 11.25.0 и Python 3.12. Для проверки нужны
`pdfinfo` и `pdftotext` из Poppler. В Ubuntu их устанавливает пакет `poppler-utils`.
Шрифты [PT Sans](fonts/ptsans/OFL.txt) и [PT Serif](fonts/ptserif/OFL.txt) для PDF входят в репозиторий.

```sh
python3 -m pip install -r requirements.txt
pnpm install --frozen-lockfile
pnpm build
python3 scripts/check_build.py
pnpm preview
```

Команда `pnpm build` собирает сайт и PDF в `dist/`. Проверка сверяет текст с исходными данными,
переходы между версиями, ссылки на скачивание, формат и число страниц PDF.

Для разработки запусти `pnpm pdf`, затем `pnpm dev`. После правок текста повтори `pnpm pdf`,
чтобы обновить файлы в `public/`. Сгенерированные PDF в Git добавлять не нужно.

## Публикация

[GitHub Actions](https://github.com/ogolknev/resume/actions/workflows/pages.yml) проверяет сборку в каждом pull request.
После обновления `main` или ручного запуска из `main` GitHub Pages публикует проверенное содержимое `dist/`.
