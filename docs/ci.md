# Пайплайн

Розбір ci.yml вперше підказав AI, а виправлення і перевірки на прогонах зробив ти.

## Дефект 1. Воркфлоу не запускається на pull request

Що було не так. У конфігурації налаштовано запуск лише під час push у гілку main і відсутня подія pull_request. Через це на відкритих pull request перевірки CI не стартують, хоча в описі пайплайна заявлено запуск на кожен pull request.

Як побачив. На сторінці pull request не з'являлися джоби lint і test, тож статус перевірок на PR не формувався.

Як полагодив. Додано pull_request для гілки main у блок on, коміт ci: запуск пайплайна на pull_request.

## Дефект 2. Джоб lint запускається без коду репозиторію

Що було не так. Код репозиторію не завантажується, тому крок установлення Python із кешем pip падає, не знайшовши pyproject.toml, і до make lint справа не доходить.

Як побачив. У прогоні https://github.com/bohdanhry/engineering-culture-2026-hrytsaiuk/actions/runs/49316849287 джоб lint упав ще на кроці Поставити Python, до запуску make lint. У логу є повідомлення: "No file ... matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository". Крок setup-python із cache: pip шукав файл залежностей у порожньому каталозі, оскільки репозиторій не було забрано.

Як полагодив. Першим кроком у lint додано actions/checkout@v7, коміт ci: checkout у джобі lint.

## Дефект 3. Джоб test маскує падіння тестів через continue-on-error

Що було не так. На кроці виконання тестів стоїть continue-on-error: true. Через це навіть коли pytest або make test завершується помилкою, збій кроку не змінює статус джоба і не робить його червоним.

Як побачив. Дефект помітив під час читання ci.yml, бо на кроці тестів стоїть continue-on-error: true, а це значить, що збій кроку не змінює статус джоба. Після видалення цього рядка навмисно зламав assert у test_health.py, і джоб test став червоним у прогоні https://github.com/bohdanhry/engineering-culture-2026-hrytsaiuk/actions/runs/49321601528?pr=21, а після повернення тесту всі перевірки пройшли зеленим у https://github.com/bohdanhry/engineering-culture-2026-hrytsaiuk/actions/runs/49322849561.

Як полагодив. Видалено continue-on-error: true, коміт ci: тести можуть зробити джоб червоним.