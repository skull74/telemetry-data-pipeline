FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY database.py generate_logs.py load_data.py report_data.py run_dbt.py ./
COPY dbt/ dbt/
COPY sql/ sql/
