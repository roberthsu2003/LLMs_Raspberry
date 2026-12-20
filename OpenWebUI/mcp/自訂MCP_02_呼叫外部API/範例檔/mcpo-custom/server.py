import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Custom Tools")

# 各縣市主要市區的經緯度（緯度, 經度）
CITY_MAP = {
    "台北": (25.0330, 121.5654),
    "新北": (25.0120, 121.4657),
    "桃園": (24.9937, 121.3010),
    "台中": (24.1477, 120.6736),
    "台南": (22.9997, 120.2270),
    "高雄": (22.6272, 120.3014),
    "基隆": (25.1283, 121.7419),
    "新竹": (24.8138, 120.9675),
    "嘉義": (23.4801, 120.4491),
    "宜蘭": (24.7570, 121.7530),
    "苗栗": (24.5602, 120.8214),
    "南投": (23.9099, 120.6844),
    "彰化": (24.0809, 120.5385),
    "雲林": (23.7092, 120.5431),
    "嘉義縣": (23.4590, 120.3320),
    "屏東": (22.6727, 120.4871),
    "花蓮": (23.9769, 121.6044),
    "台東": (22.7583, 121.1444),
    "澎湖": (23.5711, 119.5793),
    "金門": (24.4320, 118.3171),
    "連江": (26.1605, 119.9500),
}


@mcp.tool()
def get_weather(city: str) -> str:
    """
    查詢指定城市的天氣概況。
    參數 city: 要查詢的城市名稱，應為台灣內部城市之一。
    支援城市: 台北, 新北, 桃園, 台中, 台南, 高雄, 基隆, 新竹, 嘉義, 宜蘭, 苗栗, 南投, 彰化, 雲林, 嘉義縣, 屏東, 花蓮, 台東, 澎湖, 金門, 連江
    """
    if city not in CITY_MAP:
        return f"不支援的城市:{city},只支援台灣的城市"

    lat, lon = CITY_MAP[city]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        weather = data.get("current_weather", {})
        temperature = weather.get("temperature", "未知")
        desc = weather.get("weathercode", "未知")
        return f"{city}目前氣溫約{temperature}°C,天氣代碼{desc}"
    except requests.Timeout:
        return "查詢逾時，請稍後再試"
    except requests.RequestException as e:
        # 只回傳錯誤類型，避免網址中的金鑰出現在對話裡
        return f"無法取得天氣資料（{type(e).__name__}）"


if __name__ == "__main__":
    mcp.run()
