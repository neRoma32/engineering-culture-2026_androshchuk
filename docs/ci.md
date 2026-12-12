# Пайплайн

## 1. CI не запускався на pull request

У `ci.yml` був лише тригер `push` для `main`. Коли я відкрив [PR #22](https://github.com/neRoma32/engineering-culture-2026_androshchuk/pull/22)
з комітом `48c2853`, на подію `pull_request` відреагувала тільки
[перевірка курсу](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981023025).
Для цього коміту GitHub API показав нуль запусків CI на pull request.

[Додав `pull_request`](https://github.com/neRoma32/engineering-culture-2026_androshchuk/commit/68d348baa9f9755a61078c01b50e99f6a3e19ede)
поряд із `push` у `main`. У [CI #20](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981786735)
з'явилися всі три завдання — `lint`, `test` і `build`.

## 2. У lint бракувало коду репозиторію

Кожне завдання отримує окреме робоче середовище. У `lint` не було кроку
`actions/checkout`, тому дія `actions/setup-python` не знайшла `pyproject.toml` для кешу pip.

У [журналі lint](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981786735/job/150656118122)
крок «Поставити Python» завершився помилкою з підказкою
`Make sure you have checked out the target repository`. До `make lint` виконання не дійшло.

[Додав `actions/checkout@v7`](https://github.com/neRoma32/engineering-culture-2026_androshchuk/commit/804cae814c408ba1898a88a40bda7b1d1e46d548)
перед налаштуванням Python. У [CI #21](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981874402/job/150656402033)
лінтер пройшов успішно.

## 3. Завдання test приховувало падіння тестів

Через `continue-on-error: true` у кроці «Тести» помилка `make test` не змінювала статус `test`.

У власному тесті `test_one_item_costs_its_unit_price` я тимчасово
[замінив очікувані 25 на 26](https://github.com/neRoma32/engineering-culture-2026_androshchuk/commit/f8e2eba5783acc5711d2566853c5af1149647a8f).
У [CI #22](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981979318/job/150656725115)
журнал показав `AssertionError: assert 25 == 26`, `1 failed, 75 passed` і
`Process completed with exit code 2.` Попри це, GitHub показав `success` для кроку й завдання `test`.
Увесь прогін став червоним, бо [build](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981979318/job/150656725444)
повторно запускав тести для звіту покриття. [Перевірка мутантів](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48981972133)
зупинилася ще на початковому модулі.

[Прибрав `continue-on-error`](https://github.com/neRoma32/engineering-culture-2026_androshchuk/commit/8c60aa5b6824a4d170b74c59e34c6b1c5d8a01ad),
залишивши очікування 26. У [CI #23](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48982075484/job/150657026052)
та сама помилка вже дала `failure` і для кроку, і для завдання `test`.

Після [відновлення очікування 25](https://github.com/neRoma32/engineering-culture-2026_androshchuk/commit/bd402ad8af4eed6c080003847a2c826f51334807)
у [CI #24](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48982184263) пройшли всі 76 тестів,
`build` зберіг `coverage-html`, а тести [виявили всі чотири публічні підміни](https://github.com/neRoma32/engineering-culture-2026_androshchuk/actions/runs/48982180995).
