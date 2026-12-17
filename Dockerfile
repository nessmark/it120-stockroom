FROM python:3.14-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
COPY templates ./templates
COPY static ./static
USER 10001:10001
EXPOSE 8000
CMD ["sh","-c","python repository.py && exec gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - app:app"]
