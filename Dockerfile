FROM python:3.11-slim

WORKDIR /app

COPY requirements_final.txt .
RUN pip install --no-cache-dir -r requirements_final.txt

COPY mindmate_app.py .

EXPOSE 8080

ENV FLASK_APP=mindmate_app.py
ENV FLASK_ENV=production

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "120", "mindmate_app:app"]