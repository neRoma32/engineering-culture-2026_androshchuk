# Рев'ю експорту CSV

Номери рядків стосуються початкового патча `2e8ee07` у [PR #61](https://github.com/neRoma32/engineering-culture-2026_androshchuk/pull/61).

## Знахідка 1. Тест експорту не виконує перевірки

Що не так. У [tests/test_reports.py:22](https://github.com/neRoma32/engineering-culture-2026_androshchuk/blob/2e8ee079698e9f2ee237ccf34509190c79a187e5/tests/test_reports.py#L18-L23)
цикл перебирає порожнє сховище. Після `storage.clear()` тест не створює заявок.

Чим загрожує. Тест проходить, навіть якщо експорт кожного непорожнього списку падає.

Як перевірено. Трасування оригінального тесту через `sys.settrace` показало
лише рядки 19, 20 і 22. До `assert` на рядку 23 виконання не дійшло жодного разу.

## Знахідка 2. Неіснуючий метод бібліотеки csv

Що не так. У [src/app/reports.py:31](https://github.com/neRoma32/engineering-culture-2026_androshchuk/blob/2e8ee079698e9f2ee237ccf34509190c79a187e5/src/app/reports.py#L26-L32)
для даних викликається `write_row`. Об'єкт `csv.writer` має метод `writerow`,
який уже використано для заголовка на рядку 28.

Чим загрожує. Поки заявок немає, клієнт отримує заголовок CSV. За наявності
хоча б однієї заявки замість звіту клієнт отримує HTTP 500.

Як перевірено. Через FastAPI TestClient створено синтетичну заявку
(`POST /items` → 201), після чого `GET /reports/export.csv` повернув 500.
Прямий виклик `build_csv` дав `AttributeError: '_csv.writer' object has no attribute 'write_row'`.

## Знахідка 3. Відсутність обмеження шляху запису CSV

Що не так. У [src/app/reports.py:65](https://github.com/neRoma32/engineering-culture-2026_androshchuk/blob/2e8ee079698e9f2ee237ccf34509190c79a187e5/src/app/reports.py#L60-L67)
параметр `filename` з рядка 61 передається в `os.path.join` без перевірки,
чи залишається файл у каталозі `exports`.

Чим загрожує. Сервіс може перезаписати сторонній файл, доступний процесу для запису.

Як перевірено. У тимчасовій теці з порожнім сховищем перехоплено виклик
`open` через `mock_open`. Експорт повернув 200 і передав шлях поза `exports`
у режимі `w`. Під час цієї перевірки запис на диск не відбувався.

## Знахідка 4. Зайва складність форматування

Що не так. Фабрика у [src/app/reports.py:45](https://github.com/neRoma32/engineering-culture-2026_androshchuk/blob/2e8ee079698e9f2ee237ccf34509190c79a187e5/src/app/reports.py#L35-L52)
реєструє лише CSV. [Маршрут на рядку 63](https://github.com/neRoma32/engineering-culture-2026_androshchuk/blob/2e8ee079698e9f2ee237ccf34509190c79a187e5/src/app/reports.py#L60-L63)
завжди вибирає цей формат, а метод `render` лише делегує виклик `build_csv`.

Чим загрожує. Щоб простежити формування відповіді, доводиться читати
фабрику, реєстр і два класи, хоча формат фіксований.

Як перевірено. Пошук через `git grep` не виявив інших споживачів цих класів.
Для порожнього списку фабрика і прямий виклик дали однаковий CSV.
Підміна `build_csv` підтвердила один виклик функції на запит.
