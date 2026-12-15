FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services services
COPY database database
COPY tests tests
USER 10001
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["sh","-c","exec python -m uvicorn ${SERVICE}:app --app-dir services --host 0.0.0.0 --port 8000 --no-access-log"]
