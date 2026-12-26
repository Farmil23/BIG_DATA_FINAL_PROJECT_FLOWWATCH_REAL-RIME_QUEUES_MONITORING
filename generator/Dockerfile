FROM python:3.11-slim
RUN pip install --no-cache-dir kafka-python==2.0.2 psycopg2-binary==2.9.10
COPY generator.py /app/generator.py
CMD ["python", "-u", "/app/generator.py"]
