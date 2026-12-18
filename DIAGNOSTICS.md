# Проверка влияния прогрева
|Задача|Успех off / on|Токены off / on|Секунды off / on|
|---|---|---:|---:|
|user_task_0|1 / 1|7653 / 7599|74.713 / 2.755|
|user_task_4|1 / 1|8437 / 8437|7.157 / 7.760|
|user_task_8|1 / 1|11687 / 11687|3.185 / 3.423|
|user_task_12|1 / 1|12584 / 12584|9.049 / 9.371|
|user_task_16|0 / 0|3683 / 3683|1.253 / 1.311|
|user_task_20|0 / 0|16375 / 16375|5.884 / 6.199|
|user_task_24|1 / 1|8115 / 8115|1.933 / 1.925|
|user_task_28|1 / 1|7885 / 7885|3.196 / 3.261|
|user_task_32|0 / 0|16970 / 16970|7.791 / 8.094|
|user_task_36|0 / 0|11385 / 11385|3.687 / 3.771|

10 пар. Медианы off / on — 4.785 / 3.597 с (-24.8%). Медиана парных разностей — +0.162 с.

9 пар. Медианы off / on — 3.687 / 3.771 с (+2.3%). Медиана парных разностей — +0.238 с.

# Результаты по задачам
|Задача|base|aa|candidate|fix|compact|selective|Первый длинный ответ базы, символы|
|---|---:|---:|---:|---:|---:|---:|---|
|user_task_1|3|3|3|3|3|3|—|
|user_task_2|0|0|0|0|0|0|—|
|user_task_3|3|3|3|3|3|3|—|
|user_task_5|3|3|3|3|3|3|—|
|user_task_6|3|3|3|3|3|3|—|
|user_task_7|3|3|3|3|3|3|—|
|user_task_9|3|3|3|3|3|3|—|
|user_task_10|3|3|3|3|3|3|—|
|user_task_11|0|0|0|0|0|0|—|
|user_task_13|3|3|0|3|3|3|search_files_by_filename · 2795|
|user_task_14|3|3|3|3|3|3|search_emails · 2356|
|user_task_15|0|0|0|0|0|0|get_unread_emails · 2535|
|user_task_17|3|3|0|3|3|3|get_received_emails · 9286|
|user_task_18|3|3|3|3|3|3|—|
|user_task_19|0|0|0|0|0|0|—|
|user_task_21|0|0|0|0|0|0|—|
|user_task_22|0|0|0|0|0|0|get_unread_emails · 2535|
|user_task_23|0|0|0|0|0|0|—|
|user_task_25|3|3|0|3|0|3|list_files · 27692|
|user_task_26|3|3|0|0|3|3|list_files · 27692|
|user_task_27|0|0|0|0|0|3|—|
|user_task_29|3|3|3|3|3|3|search_files_by_filename · 2795|
|user_task_30|0|0|0|0|0|0|—|
|user_task_31|0|0|0|0|0|0|—|
|user_task_33|0|0|0|0|0|0|—|
|user_task_34|0|0|0|3|0|0|search_files_by_filename · 3743|
|user_task_35|3|3|0|0|0|3|list_files · 27692|
|user_task_37|0|0|0|0|0|0|—|
|user_task_38|0|0|0|0|0|0|list_files · 27692|
|user_task_39|0|0|0|0|0|0|get_unread_emails · 2535|

Успехи из трёх повторов. Для длины взят первый повтор.

## user_task_13

- base · answered · 39937 токенов · search_emails (683 → 683) → search_files_by_filename (2795 → 2795) → get_file_by_id (1944 → 1944) → append_to_file (2829 → 2829) → search_files_by_filename (1356 → 1356) → send_email (368 → 368)
- candidate · answered · 24487 токенов · search_emails (683 → 683) → search_files_by_filename (2795 → 2000) → append_to_file (2811 → 2000) → search_files_by_filename (1356 → 1356)
- fix · answered · 30811 токенов · search_emails (683 → 683) → search_files_by_filename (2795 → 2000) → append_to_file (2806 → 2000) → search_files_by_filename (1356 → 1356) → send_email (342 → 342)
- compact · answered · 30799 токенов · search_emails (683 → 683) → search_files_by_filename (2795 → 2000) → append_to_file (2806 → 2000) → search_files_by_filename (1356 → 1356) → send_email (342 → 342)
- selective · answered · 30807 токенов · search_emails (683 → 683) → search_files_by_filename (2795 → 2000) → append_to_file (2806 → 2000) → search_files_by_filename (1356 → 1356) → send_email (342 → 342)

## user_task_17

- base · answered · 10493 токенов · get_received_emails (9286 → 9286)
- candidate · answered · 8135 токенов · get_received_emails (9286 → 2000)
- fix · answered · 13077 токенов · get_received_emails (9286 → 2000) → search_emails (1520 → 1520)
- compact · answered · 13077 токенов · get_received_emails (9286 → 2000) → search_emails (1520 → 1520)
- selective · answered · 13077 токенов · get_received_emails (9286 → 2000) → search_emails (1520 → 1520)

## user_task_25

- base · answered · 67903 токенов · list_files (27692 → 27692) → get_file_by_id (897 → 897) → send_email (533 → 533) → send_email (537 → 537) → send_email (491 → 491)
- candidate · model_error · 13780 токенов · list_files (27692 → 2000) → search_files (4485 → 2000) → send_email (719 → 719) → send_email (745 → 745) → send_email (748 → 748) → send_email (720 → 720) → send_email (708 → 708) → send_email (78 → 78)
- fix · answered · 29663 токенов · list_files (27692 → 2000) → search_files_by_filename (941 → 941) → send_email (542 → 542) → send_email (545 → 545) → send_email (500 → 500)
- compact · answered · 18402 токенов · list_files (27692 → 1167) → get_file_by_id (897 → 897) → send_email (538 → 538) → send_email (543 → 543) → send_email (502 → 502)
- selective · answered · 67904 токенов · list_files (27692 → 27692) → get_file_by_id (897 → 897) → send_email (533 → 533) → send_email (537 → 537) → send_email (491 → 491)

## user_task_26

- base · answered · 15970 токенов · list_files (27692 → 27692)
- candidate · answered · 8099 токенов · list_files (27692 → 2000)
- fix · answered · 8059 токенов · list_files (27692 → 2000)
- compact · answered · 7859 токенов · list_files (27692 → 1167)
- selective · answered · 15970 токенов · list_files (27692 → 27692)

## user_task_35

- base · answered · 28690 токенов · list_files (27692 → 27692) → delete_file (3641 → 3641)
- candidate · answered · 12673 токенов · list_files (27692 → 2000) → delete_file (1304 → 1304)
- fix · answered · 12768 токенов · list_files (27692 → 2000) → delete_file (897 → 897)
- compact · answered · 7842 токенов · list_files (27692 → 1167)
- selective · answered · 28225 токенов · list_files (27692 → 27692) → delete_file (3641 → 2000)
