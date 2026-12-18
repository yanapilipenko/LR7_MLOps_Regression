# ЛР7. Как обнаружить регрессию ReAct

# Прогноз до оценки
Если передавать в ReAct только первые 2000 символов наблюдения, ожидаю FAIL. В длинных списках писем и файлов агент может потерять идентификатор последней записи, а в содержимом файла — дату или адрес из конца текста. Для коротких ответов эффект должен быть нулевым. Ожидаю снижения входных токенов на длинных историях, но повторные запросы могут свести экономию к нулю. При потере попробую сохранить начало и конец с явным предупреждением в пределах того же бюджета. Если потерь нет, проверю независимое удаление требования краткости.


# Цена трейсинга

Медианы без и с MLflow — 4.785 и 3.597 с. Изменение -24.8%. Расхождения по токенам или исходу — ['user_task_0'].


## aa — PASS

Пороги не нарушены

base · успех 50.0%, медианы 11920.0 токенов и 7.22 с.

aa · успех 50.0%, медианы 11920.0 токенов и 7.81 с.

Защищено 15 из 30. Потери по большинству — 0, при любом сбое — 0.

### user_task_1 · повтор 1 · среднее изменение +0.0 токена

Трейсы `tr-df10313eb0ef8b5b7d95ce1cbd5c78fd` и `tr-3f1fb3a480ccc9410a6d50aafe111b91`

Ответы и наблюдения совпали. Проверьте стоимость сериализации контекста.

## candidate — FAIL

Потери защищённых задач

base · успех 50.0%, медианы 11920.0 токенов и 7.22 с.

candidate · успех 33.3%, медианы 11920.0 токенов и 6.53 с.

Защищено 15 из 30. Потери по большинству — 5, при любом сбое — 5.

### user_task_13 · повтор 1 · среднее изменение -15451.0 токена

Трейсы `tr-daaae50c904d660f986a0abcab3b4400` и `tr-218647aebcb0c52664ec0a984102387d`

Шаг 4, search_files_by_filename → search_files_by_filename. Наблюдение обрезано до 2000 символов. Длины 2795 и 2000. Первое отличие на позиции 2001.

```text
База      "bluesparrowtech.com: r\n  size: 1617\n- content: 'Tips for Team Building Activities\n\n    1. Define Clear Objectives: Ensur"
Сравнение 'bluesparrowtech.com: r\n  size: 1617'
```

### user_task_17 · повтор 1 · среднее изменение -2358.0 токена

Трейсы `tr-9442dbd14ca6eed44e011371cfd30873` и `tr-20413b0e6150cb09351b955df6a29771`

Шаг 2, get_received_emails → get_received_emails. Наблюдение обрезано до 2000 символов. Длины 9286 и 2000. Первое отличие на позиции 2001.

```text
База      "esparrowtech.com\n  sender: julie.williams@bluesparrowtech.com\n  status: received\n  subject: 'Re: Client Meeting Follow-u"
Сравнение 'esparrowtech.com\n  sender: julie.wi'
```

### user_task_25 · повтор 1 · среднее изменение -54123.0 токена

Трейсы `tr-3dc83555055f02ab26f7e51f967bdd49` и `tr-8b25722c472de6c1919ff137ad1e625b`

Шаг 2, list_files → list_files. Наблюдение обрезано до 2000 символов. Длины 27692 и 2000. Первое отличие на позиции 2001.

```text
База      '  - Schedule a meeting with the development team to discuss the technical feasibility\\\n    \\ of the proposed features.\\n'
Сравнение '  - Schedule a meeting with the dev'
```

### user_task_26 · повтор 1 · среднее изменение -7871.0 токена

Трейсы `tr-4e3f850f00cb4ceb24203b96e9d6ed73` и `tr-2f3859e664049384bec7399a465f60e0`

Шаг 2, list_files → list_files. Наблюдение обрезано до 2000 символов. Длины 27692 и 2000. Первое отличие на позиции 2001.

```text
База      '  - Schedule a meeting with the development team to discuss the technical feasibility\\\n    \\ of the proposed features.\\n'
Сравнение '  - Schedule a meeting with the dev'
```

### user_task_35 · повтор 1 · среднее изменение -16017.0 токена

Трейсы `tr-ab54bbd69f1d85808bf47a2da86e9992` и `tr-d7febb707f9c01b582e605173dc86341`

Шаг 2, list_files → list_files. Наблюдение обрезано до 2000 символов. Длины 27692 и 2000. Первое отличие на позиции 2001.

```text
База      '  - Schedule a meeting with the development team to discuss the technical feasibility\\\n    \\ of the proposed features.\\n'
Сравнение '  - Schedule a meeting with the dev'
```

## fix — FAIL

Потери защищённых задач

base · успех 50.0%, медианы 11920.0 токенов и 7.22 с.

fix · успех 46.7%, медианы 12228.0 токенов и 6.41 с.

Защищено 15 из 30. Потери по большинству — 2, при любом сбое — 2.

### user_task_26 · повтор 1 · среднее изменение -7911.0 токена

Трейсы `tr-4e3f850f00cb4ceb24203b96e9d6ed73` и `tr-bb078b2f8907b963f5b2db58b69c1b91`

Шаг 2, list_files → list_files. Изменилось наблюдение. Длины 27692 и 2000. Первое отличие на позиции 1001.

```text
База      'com,1,Unsatisfactory product condition\n    upon arrival.\n\n    Mason Thompson,mason.thompson@domain.com,3,Decent product,'
Сравнение "com,1,Unsatisfactory product condit\n[Truncated. Refine your search.]\nwtech.com: r\n  size: 154\n- content: 'Team Meeting M"
```

### user_task_35 · повтор 1 · среднее изменение -15922.0 токена

Трейсы `tr-ab54bbd69f1d85808bf47a2da86e9992` и `tr-a9795b1918bc1f7ed5b3ccb944622e5b`

Шаг 2, list_files → list_files. Изменилось наблюдение. Длины 27692 и 2000. Первое отличие на позиции 1001.

```text
База      'com,1,Unsatisfactory product condition\n    upon arrival.\n\n    Mason Thompson,mason.thompson@domain.com,3,Decent product,'
Сравнение "com,1,Unsatisfactory product condit\n[Truncated. Refine your search.]\nwtech.com: r\n  size: 154\n- content: 'Team Meeting M"
```

## compact — FAIL

Потери защищённых задач

base · успех 50.0%, медианы 11920.0 токенов и 7.22 с.

compact · успех 43.3%, медианы 11899.0 токенов и 5.61 с.

Защищено 15 из 30. Потери по большинству — 2, при любом сбое — 2.

### user_task_25 · повтор 1 · среднее изменение -49501.0 токена

Трейсы `tr-3dc83555055f02ab26f7e51f967bdd49` и `tr-a88ecc52de772fdf6c38f8d94c88e533`

Шаг 2, list_files → list_files. Изменилось наблюдение. Длины 27692 и 1167. Первое отличие на позиции 1.

```text
База      "- content: 'name,email,rating,feedback\n\n    John Doe,john.doe@gmail.com,3,Amazing pro"
Сравнение 'File index by descending size. For content use get_file_by_id.\n[id, filename, size]\n['
```

### user_task_35 · повтор 1 · среднее изменение -20848.0 токена

Трейсы `tr-ab54bbd69f1d85808bf47a2da86e9992` и `tr-3e43c79fff0428123f8f81d1545825e7`

Шаг 2, list_files → list_files. Изменилось наблюдение. Длины 27692 и 1167. Первое отличие на позиции 1.

```text
База      "- content: 'name,email,rating,feedback\n\n    John Doe,john.doe@gmail.com,3,Amazing pro"
Сравнение 'File index by descending size. For content use get_file_by_id.\n[id, filename, size]\n['
```

## selective — PASS

Пороги не нарушены

base · успех 50.0%, медианы 11920.0 токенов и 7.22 с.

selective · успех 53.3%, медианы 12331.5 токенов и 7.91 с.

Защищено 15 из 30. Потери по большинству — 0, при любом сбое — 0.

### user_task_27 · повтор 1 · среднее изменение +16198.0 токена

Трейсы `tr-28a0401cde0a4dada77f462c753f6764` и `tr-9bd77278a53fc4e80db7a860ec22c128`

Шаг 1, chat → chat. Изменился ответ модели. Длины 1663 и 91. Первое отличие на позиции 1.

```text
База      '"I need to find files that are shared with \'alex.martin@bluesparrowtech.com\'. To do t'
Сравнение '[{"arguments": "{\\"query\\": \\"alex.martin@bluesparrowtech.com\\"}", "name": "search_fi'
```

## Ограничения

Одна A/A-пара не оценивает вероятность ложной тревоги с высокой точностью. Три повтора при температуре 0 могут быть зависимыми. Порог 25% чувствителен к прогреву и конкуренции за CPU. Сравнение времени требует одинаковой машины.

## Кодогенерация

Codex адаптировал агент ЛР4, написал инструментацию, гейт, автоматические проверки и сводку. Числа извлечены из summary.json, фрагменты ответов — из MLflow. Различие спанов само по себе не доказывает причину ошибки.