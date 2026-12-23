FROM python:3.12-slim
WORKDIR /app
RUN pip install "psycopg[binary]"
COPY app.py .
CMD ["python", "-u", "app.py"]