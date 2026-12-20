"""
title: BMI 計算
description: 依身高與體重計算成人 BMI，並依國民健康署標準分級
version: 2.0.0
"""


class Tools:
    async def calculate_bmi(self, height_cm: float, weight_kg: float) -> str:
        """
        計算 18 歲以上成人的 BMI 與體位分級。

        :param height_cm: 身高，單位為公分，例如 170
        :param weight_kg: 體重，單位為公斤，例如 65
        """
        if not 100 <= height_cm <= 250:
            return "身高必須介於 100 到 250 公分。請確認單位是公分，不是公尺。"
        if not 20 <= weight_kg <= 300:
            return "體重必須介於 20 到 300 公斤。"

        bmi = weight_kg / (height_cm / 100) ** 2
        levels = [
            (18.5, "體重過輕"),
            (24, "健康體位"),
            (27, "過重"),
            (30, "輕度肥胖"),
            (35, "中度肥胖"),
        ]
        level = next((name for limit, name in levels if bmi < limit), "重度肥胖")
        return f"BMI 為 {bmi:.1f}，分級為「{level}」。此結果僅供參考，不能取代醫師診斷。"
