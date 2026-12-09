# Лабораторна робота №7 — Інтернет-магазин

Варіант 3.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Запуск

```powershell
python -m internet_shop.main
pytest -v
alembic upgrade head
alembic downgrade base
```
