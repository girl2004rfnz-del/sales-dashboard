# Дашборд продаж (Sales Dashboard)

## Задача
Обработать CSV с данными о продажах (регион, страна, тип товара, канал продаж, даты, количество, цена, себестоимость, выручка, прибыль). Нужно было сделать ETL-пайплайн и интерактивный дашборд, который позволяет смотреть выручку, прибыль и количество заказов по регионам с фильтрацией.

## Что делает проект

**`etl.py`**
- Читает `amazon_sales_data.csv`.
- Удаляет пустые строки.
- Приводит даты (`Order Date`, `Ship Date`) к типу `datetime`, числовые колонки — к числам.
- Сохраняет данные в SQLite-базу `sales.db`, таблица `sales`.
- Выводит в консоль топ-5 регионов по выручке и прибыли, топ-5 типов товаров по выручке, общее число строк, уникальных стран и товаров.

**`app.py`**
- Streamlit-дашборд, читает `sales.db`.
- Показывает:
  - общую выручку, прибыль и количество заказов;
  - регион-лидера по выручке (с подсветкой строки в таблице);
  - таблицу агрегатов по регионам: выручка, прибыль, заказы, проданные единицы;
  - два горизонтальных графика (Altair): выручка и прибыль по регионам, отсортированные по возрастанию;
  - фильтры в боковой панели: дата заказа «с» и «по», тип товара, канал продаж, регион.
- Интерфейс полностью на русском языке (перевод категорий, регионов, каналов продаж).

## Стек
- Python
- pandas
- SQLite (`sqlite3`)
- Streamlit
- Altair

## Запуск
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python etl.py
streamlit run app.py
```

<img width="1467" height="731" alt="Снимок экрана 2026-12-24 в 19 25 40" src="https://github.com/user-attachments/assets/0faae89d-8239-4f9d-af60-4e00bb9da33e" />
<img width="1467" height="810" alt="Снимок экрана 2026-12-24 в 19 28 31" src="https://github.com/user-attachments/assets/1dc7a7d3-dc58-4c3d-8289-a68075689338" />
<img width="1456" height="523" alt="Снимок экрана 2026-12-24 в 19 30 10" src="https://github.com/user-attachments/assets/a6d22507-9217-42fd-98f4-5757baa84289" />
<img width="1468" height="716" alt="Снимок экрана 2026-12-24 в 19 30 26" src="https://github.com/user-attachments/assets/9b35691e-1d39-4dfb-b3a6-28c649db343c" /><img width="1470" height="513" alt="Снимок экрана 2026-12-24 в 19 31 19" src="https://github.com/user-attachments/assets/0a66a093-bdf9-407b-995d-f26d2affcfa4" /> <img width="1470" height="797" alt="Снимок экрана 2026-12-24 в 19 31 42" src="https://github.com/user-attachments/assets/a95e46d8-732e-4aba-a04a-8ff409e8e3a4" />

