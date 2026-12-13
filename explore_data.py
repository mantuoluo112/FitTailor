# -*- coding: utf-8 -*-
"""
数据探查脚本：读取 data/exercises.json，去重后打印所有的
器械（equipment）与训练部位（body_part）列表，并统计动作数量。

用途：为 dictionary.py 建立中英文映射字典提供原始英文词表。
"""

import json
import os


def load_exercises(path: str) -> list:
    """读取锻炼动作 JSON 数据，返回动作记录列表。"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    # 脚本所在目录下的 data/exercises.json
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "exercises.json")

    exercises = load_exercises(data_path)

    # 用集合去重，再排序，保证输出稳定可读
    equipment_set = sorted({ex.get("equipment", "") for ex in exercises if ex.get("equipment")})
    body_part_set = sorted({ex.get("body_part", "") for ex in exercises if ex.get("body_part")})

    print("=" * 60)
    print(f"动作总数：{len(exercises)}")
    print("=" * 60)

    print("\n【器械 equipment 去重列表】")
    for i, eq in enumerate(equipment_set, 1):
        print(f"  {i:>2}. {eq}")

    print("\n【训练部位 body_part 去重列表】")
    for i, bp in enumerate(body_part_set, 1):
        print(f"  {i:>2}. {bp}")

    print("\n【字段说明】")
    print("  equipment : 该动作所需器械")
    print("  body_part : 该动作训练的目标部位")
    print("  name      : 动作名称（英文，需另行建立中文映射）")


if __name__ == "__main__":
    main()
