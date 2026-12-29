FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY booking_api ./booking_api
RUN pip install --no-cache-dir .
CMD ["uvicorn", "booking_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
