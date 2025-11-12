FROM python:3.10-slim

# 1️⃣ Cài Chromium + driver + font
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# 2️⃣ Thiết lập thư mục làm việc
WORKDIR /app
COPY . .

# 3️⃣ Cài đặt dependencies từ pyproject.toml
RUN pip install --upgrade pip setuptools wheel && \
    pip install .

# 4️⃣ Thiết lập biến môi trường để Selenium biết đường
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER=/usr/bin/chromedriver
# Tăng ổn định cho Chrome khi chạy headless trong container
ENV DISPLAY=:99

# 5️⃣ Tùy chọn Chromium flags (được Selenium tự động đọc)
ENV SELENIUM_FLAGS="--no-sandbox --disable-dev-shm-usage --disable-gpu --headless=new --disable-dev-tools --window-size=1920,1080"

# 6️⃣ Chạy WebSocket server
CMD ["python", "websocket_server.py"]