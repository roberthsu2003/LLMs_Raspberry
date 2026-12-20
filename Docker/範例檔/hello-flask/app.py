import os

from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    # 從環境變數讀取店名，沒有設定時使用預設值
    shop_name = os.getenv("SHOP_NAME", "我的小店")
    return f"<h1>歡迎光臨{shop_name}</h1><p>今天營業到晚上八點。</p>"
