"""
title: 精準計算機
description: 由 Python 執行四則運算，避免模型自行推算數字
version: 2.0.0
"""

from decimal import Decimal
from typing import Literal


class Tools:
    async def calculate(
        self,
        number1: float,
        number2: float,
        operation: Literal["add", "subtract", "multiply", "divide"],
    ) -> str:
        """
        精確計算兩個數字的加、減、乘、除。需要算術結果時使用，不要自行心算。

        :param number1: 第一個數字
        :param number2: 第二個數字，相除時為除數
        :param operation: 運算方式：add 加、subtract 減、multiply 乘、divide 除
        """
        # 先轉成文字再建立 Decimal，避免 0.1 + 0.2 出現 0.30000000000000004。
        a, b = Decimal(str(number1)), Decimal(str(number2))

        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                return "除數不能是 0，請提供其他數字。"
            result = a / b
        else:
            return "不支援這種運算，請使用 add、subtract、multiply 或 divide。"

        return f"計算結果：{result}"
