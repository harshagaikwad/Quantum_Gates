FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m runner
USER runner
RUN python -c "import matplotlib.pyplot"
CMD gunicorn -b 0.0.0.0:${PORT:-5000} --workers 1 --threads 8 --timeout 130 app:app
