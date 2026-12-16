# Резюме Никиты Оголкнева

| Направление | Сайт | PDF на 1 странице | PDF на 2 страницах |
| --- | --- | --- | --- |
| React и TypeScript | [Открыть](https://ogolknev.github.io/resume/) | [Скачать](https://ogolknev.github.io/resume/nikita-ogolknev-react-brief.pdf) | [Скачать](https://ogolknev.github.io/resume/nikita-ogolknev-react.pdf) |
| Производительность и инфраструктура | [Открыть](https://ogolknev.github.io/resume/performance/) | [Скачать](https://ogolknev.github.io/resume/nikita-ogolknev-performance-brief.pdf) | [Скачать](https://ogolknev.github.io/resume/nikita-ogolknev-performance.pdf) |

Направление определяется адресом страницы. На сайте всегда открыт подробный текст.
На первом экране можно скачать краткий или подробный PDF выбранного направления.
Прежние адреса `/resume/full/` и `/resume/performance/full/` продолжают работать.
По [прежней ссылке на PDF](https://ogolknev.github.io/resume/nikita-ogolknev-resume.pdf) доступна краткая версия для React.

## Как обновить резюме

Сайт и PDF используют общие данные из [src/data/resume.json](src/data/resume.json).
В `positions` хранятся места работы, должности и даты. У каждого направления в `tracks`
есть адрес страницы `path`, описание опыта `experience` и имена файлов `pdf`.
На первом экране сайта под должностью отображаются специализация из `specialty`
и карточки достижений из `highlights`. В каждой карточке укажи заголовок `title`,
короткое описание результата `text` и ключ `link` из `links`. Карточка может вести
к месту работы на странице, к изменению на GitHub или к демо проекта.
Текст из `summary` используется в описании страницы для поисковиков и соцсетей.
Вступление в PDF хранится в `intro`.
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
прежние адреса, ссылки на скачивание, формат и число страниц PDF.

Для разработки запусти `pnpm pdf`, затем `pnpm dev`. После правок текста повтори `pnpm pdf`,
чтобы обновить файлы в `public/`. Сгенерированные PDF в Git добавлять не нужно.

## Публикация

[GitHub Actions](https://github.com/ogolknev/resume/actions/workflows/pages.yml) проверяет сборку в каждом pull request.
После обновления `main` или ручного запуска из `main` GitHub Pages публикует проверенное содержимое `dist/`.
