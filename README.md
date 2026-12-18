# ЛР7 · Регрессия ReAct в AgentDojo

**Итог — PASS.** Версия selective сохраняет полный каталог файлов и сокращает остальные длинные ответы. Все 15 защищённых задач решены трижды. На тех же 90 эпизодах суммарный расход токенов вырос на 3,1%. Экономия не подтверждена.

[Отчёт PDF, 4 страницы](REPORT.pdf) · [Текст отчёта](REPORT.md) · [Таблицы](TABLES.md) · [Проверка MLflow](AUDIT.md) · [Разбор задач](DIAGNOSTICS.md)

|Серия|Успехи|Потери|Решение|
|---|---:|---:|---|
|База|45/90|—|Принята ранее|
|[A/A](eval/aa.md)|45/90|0|PASS|
|[Обрезка](eval/candidate.md)|30/90|5|FAIL|
|[Начало и конец](eval/repair.md)|42/90|2|FAIL|
|[Компактный каталог](eval/compact.md)|39/90|2|FAIL|
|[Селективная обрезка](eval/selective.md)|48/90|0|PASS|

![Карта результатов](outcomes.png)

[Задание](https://github.com/dm780009/intsys/blob/main/LR7_mlops_regression.pdf) · [Прогноз](forecast.md) · [Отрицательный контроль](control/negative.md)

Основа — [агент ЛР4](https://github.com/yanapilipenko/LR4_Tool_Agent) и загрузчик llama.cpp из [ЛР6](https://github.com/yanapilipenko/LR6_Multi_Agent). Используется конфигурация ReAct ЛР4, так как отдельная конфигурация ЛР5 недоступна. Qwen3-4B-Instruct-2507, Q4_K_M, температура 0, seed 42. Все действия инструментов происходят в изолированном workspace v1.2.2.

## VS Code

Откройте LR7.code-workspace. Создайте среду Python 3.12 командой Python: Create Environment и выберите requirements.txt. Ctrl+Shift+B запускает pytest. Команды для терминала в активированной среде из корня git-репозитория

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python gate.py control/script/summary.json control/broken/summary.json --report negative.md
```

Ожидается код 1. В контрольной серии ответы сценарные, токены условные. При подмене каждого наблюдения строкой [missing tool result] успех упал с 78/90 до 39/90. Сценарий заранее знает вызовы. Поэтому операции изменения состояния могут пройти даже при пропаже наблюдения, а задачи на извлечение данных теряют ответ. Для воспроизведения запустите eval.py с --version script и затем --version broken, указав --folder local-control.

## Просмотр 550 трейсов без GPU

После установки зависимостей выполните из корня проекта в свежей копии. Папка replay должна быть свободна. Архив содержит данные симулятора AgentDojo, запуски MLflow и результаты, сохранённые в Colab.

```sh
python -m zipfile -e evidence/LR7-results.zip replay
cd replay
python ../restore.py
python ../audit.py
python ../diagnostics.py
python -m mlflow ui --backend-store-uri sqlite:///mlflow.db
```

В браузере откройте [MLflow](http://127.0.0.1:5000), выберите LR7-Qwen → Traces. Для примера откройте трейс `tr-d7febb707f9c01b582e605173dc86341` и сравните с `tr-ab54bbd69f1d85808bf47a2da86e9992`. Это первый повтор задачи 35. Смотрите сначала вывод list_files, затем аргументы delete_file. Идентификаторы остальных пар приведены в [разборе расхождений](eval/analysis.md). Для пересчёта таблиц и рисунка из корня выполните `python tables.py`.

## Серии с моделью

[Открыть в Colab](https://colab.research.google.com/github/yanapilipenko/LR7_MLOps_Regression/blob/main/LR7_Colab.ipynb). Для нового локального запуска в свежем клоне сначала переименуйте папку eval в published-eval командой `python -c "from pathlib import Path; Path('eval').rename('published-eval')"`. Так опубликованные сводки не будут приняты за контрольные точки нового запуска. Ноутбук делает это автоматически. Первые 380 эпизодов относятся к коммиту 02c31e3. Для дополнительных 180 эпизодов использованы 921ff94 и 7a0aeda с проверкой лимита перед открытием спана. Все серии выполнены на одной T4.

На CPU установите llama.cpp b12395 и поместите llama-server в PATH. В первом терминале запустите python serve.py (проверяет SHA-256 весов), во втором выполните следующие команды или выберите LR7 Study в меню отладки. В Colab выберите T4 и запустите LR7_Colab.ipynb. Для всех сравнений используйте один профиль оборудования.

```sh
python study.py
python analysis.py
python -m mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Откройте http://127.0.0.1:5000 и вкладку Traces эксперимента LR7-Qwen. По тегам task, run, version и utility найдите пару. Внутри AGENT сопоставьте CHAT_MODEL и TOOL. Статус OK означает, что операция выполнена, а utility показывает, решил ли агент задачу.

study.py выполняет off/on на 10 отладочных задачах, затем base, aa, candidate и fix либо short_rule_removed по 90 эпизодов. Затем следуют compact и selective по 90 эпизодов. Сводка обновляется после каждого эпизода. Повторный запуск в той же ревизии пропускает сохранённые результаты. Сохраните mlflow.db и mlruns рядом с eval. В evidence находится архив для локальной проверки. Пример отдельной серии и сравнения

```sh
python eval.py --version base --runs 3
python gate.py eval/base/summary.json eval/candidate/summary.json --report gate_report.md
```

Гейт защищает задачи с 3/3 и допускает одну неудачу. Новыми считаются переходы с 0–1 на 2–3 успеха. FAIL и ERROR останавливают CI, REVIEW требует разбора. Ветка negative-control проверяет поломку. Ветка aa-check сравнивает базу с повторной серией. В main проверяется версия из eval/latest.txt. Для прежнего fix код 1 отражал реальную регрессию. Финальная версия selective прошла те же пороги.

## Кодогенерация

Codex использован для адаптации агента, тестов, гейта, протокола оценки, обработки трейсов и документации. Сохранённые результаты сценарного контроля и оценки модели находятся раздельно.

## Проверки GitHub Actions

- [Финальная проверка selective на Qwen, PASS](https://github.com/yanapilipenko/LR7_MLOps_Regression/actions/runs/50216304340)

- [A/A на Qwen, PASS](https://github.com/yanapilipenko/LR7_MLOps_Regression/actions/runs/50211399619)
- [Исправление на Qwen, FAIL](https://github.com/yanapilipenko/LR7_MLOps_Regression/actions/runs/50211401885)
- [Успешная проверка сценарной базы](https://github.com/yanapilipenko/LR7_MLOps_Regression/actions/runs/50200914304)
- [Отрицательный контроль](https://github.com/yanapilipenko/LR7_MLOps_Regression/actions/runs/50200876520) завершился с кодом 1 после прохождения тестов.
