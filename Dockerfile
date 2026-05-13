FROM python:3.11-slim

WORKDIR /app

# Bağımlılıkları önce kopyala (cache için)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Projeyi kopyala
COPY . .

# Screenshots ve data klasörlerini oluştur
RUN mkdir -p screenshots

# Railway PORT env değişkenini kullan
ENV PORT=8000

EXPOSE 8000

CMD uvicorn server:app --host 0.0.0.0 --port ${PORT} --ws-max-size 10485760
