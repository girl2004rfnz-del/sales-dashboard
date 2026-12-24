# Sales Dashboard

Небольшой проект по продажам: CSV очищается и загружается в SQLite, после чего те же данные открываются в Streamlit-дашборде.

Источник — `amazon_sales_data.csv` (или `data.csv`, если он лежит рядом: `etl.py` берёт `data.csv` в первую очередь). Колонки: Region, Country, Item Type, Sales Channel, Order Priority, Order Date, Order ID, Ship Date, Units Sold, Unit Price, Unit Cost, Total Revenue, Total Cost, Total Profit.

## Что делает проект

`etl.py` убирает пустые строки, приводит даты заказа и отгрузки к `datetime`, числовые поля к числам и записывает таблицу `sales` в `sales.db`. После загрузки в консоль выводятся топ-5 регионов по выручке и прибыли, топ-5 типов товаров по выручке, число строк, уникальных стран и уникальных товаров.

`app.py` читает `sales.db` и показывает сумму выручки и прибыли, таблицу по регионам (выручка, прибыль, число заказов, проданные единицы) и столбчатые графики. В боковой панели можно сузить данные по Item Type, Sales Channel и Region.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python etl.py
streamlit run app.py
```

Дашборд откроется в браузере, обычно по адресу http://localhost:8501.
