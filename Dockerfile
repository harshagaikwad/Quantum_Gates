FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m runner
USER runner
CMD ["gunicorn","-b","0.0.0.0:5000","--threads","8","--timeout","60","app:app"]
