# Журнал рев'ю

## ЛР3

На момент рев'ю таблиця ротації була недоступна, тому я перевірив обидва запасні PR курсу.

- <https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3>
  Зріз `items[offset:limit]` помилково використовує `limit` як кінцевий індекс, тому для пагінації я запропонував `items[offset:offset + limit]`.
- <https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4>
  Якщо через `PATCH` змінити лише назву, попередній опис стирається, а статус скидається до `new`, тому я запропонував оновлювати лише передані поля.

Станом на 13 грудня 2026 року зауважень до мого [PR #20](https://github.com/neRoma32/engineering-culture-2026_androshchuk/pull/20) не надійшло.
