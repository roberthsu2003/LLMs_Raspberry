# 使用已安裝 Python 的精簡映像檔
FROM python:3.13-slim

# 設定工作資料夾
WORKDIR /app

# 先安裝套件，修改程式時不必重新下載
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製程式
COPY app.py .

# 改用一般使用者執行，降低風險
RUN useradd --create-home appuser
USER appuser

# 說明程式使用的埠號
EXPOSE 5000

# 容器啟動時執行的指令
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
