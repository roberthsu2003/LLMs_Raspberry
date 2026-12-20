"""不需要 Open WebUI 就能測試五個工具。執行：python test_tools.py"""

import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import patch

import bmi_tool
import calculator_tool
import csv_summary_tool
import requests
import solar_terms_tool
import youbike_tool

HERE = Path(__file__).parent


async def main():
    solar = solar_terms_tool.Tools()
    assert "2 月 4 日" in await solar.get_solar_term("立春")
    assert "找不到" in await solar.get_solar_term("過年")
    for day, expected in [((2027, 1, 3), "冬至"), ((2027, 2, 10), "立春"), ((2026, 12, 25), "冬至")]:
        assert f"「{expected}」" in solar._term_on(date(*day))

    bmi = bmi_tool.Tools()
    assert "22.5" in await bmi.calculate_bmi(170, 65)
    assert "健康體位" in await bmi.calculate_bmi(170, 65)
    assert "公分" in await bmi.calculate_bmi(1.7, 65)

    calculator = calculator_tool.Tools()
    assert await calculator.calculate(0.1, 0.2, "add") == "計算結果：0.3"
    assert "23167103.5818" in await calculator.calculate(2345.67, 9876.54, "multiply")
    assert "除數不能是 0" in await calculator.calculate(1, 0, "divide")

    station = {"sna": "YouBike2.0_測試站", "sarea": "大安區", "ar": "測試路", "act": "1",
               "available_rent_bikes": 4, "available_return_bikes": 6, "mday": "2026-12-20 10:00:00"}
    bike = youbike_tool.Tools()
    with patch.object(bike, "_fetch", return_value=[station, {**station, "act": "0"}]):
        text = await bike.find_youbike_stations("大安區")
        assert "可借 4 輛" in text and "暫停服務" in text
        assert "找不到" in await bike.find_youbike_stations("不存在")
    with patch.object(bike, "_fetch", side_effect=requests.ConnectionError):
        assert "無法取得" in await bike.find_youbike_stations("大安區")

    events = []

    async def emit(event):
        events.append(event["data"])

    upload = {"name": "sales.csv", "file": {"path": str(HERE / "sales.csv")}}
    table = csv_summary_tool.Tools()
    text = await table.summarize_csv(__files__=[upload], __event_emitter__=emit)
    assert "共 4 筆" in text and "金額：總和 4,030.00，平均 1,007.50" in text
    assert events[-1]["done"] is True
    assert "沒有找到" in await table.summarize_csv(__files__=[])
    assert "無法讀取" in await table.summarize_csv(__files__=[{"name": "a.csv", "file": {"path": "/不存在.csv"}}])

    print("全部測試通過")


asyncio.run(main())
