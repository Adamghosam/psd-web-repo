# Gunakan base image Python yang ringan dan modern
FROM python:3.12-slim

# Set environment variables untuk Python & Django
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Buat direktori kerja di dalam kontainer
WORKDIR /app

# Install dependencies sistem jika diperlukan
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Salin requirements.txt terlebih dahulu untuk memanfaatkan Docker layer caching
COPY requirements.txt /app/

# Install dependensi Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode proyek ke direktori kerja kontainer
COPY . /app/

# Expose port yang akan digunakan oleh aplikasi
EXPOSE 8000

# Perintah utama saat kontainer dijalankan (melakukan migrasi & menjalankan server gunicorn)
CMD python manage.py migrate && \
    gunicorn rtwnet_project.wsgi:application --bind 0.0.0.0:8000 --workers 3
