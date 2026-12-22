FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY risk_engine ./risk_engine
ENV RISK_ENGINE_DB=/data/risk_engine.db
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn", "risk_engine.api:app", "--host", "0.0.0.0", "--port", "8000"]
