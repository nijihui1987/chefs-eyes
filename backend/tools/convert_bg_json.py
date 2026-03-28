#!/usr/bin/env python3
"""
背景图 JSON 转换工具

将用户提供的 image_analysis_results.json 转换为 init_backgrounds 工具需要的格式

输入格式（用户 JSON）：
{
  "filename": "002.png",
  "path": "/Users/nijihui/主厨相机/图片库/pic/002.png",
  "description": "...",
  ...
}

输出格式：
{
  "id": "002",
  "image_url": "https://www.asher2016.cn/bgpic/images/pic/002.png",
  "description": "..."
}
"""

import json
import sys
from pathlib import Path


def convert(
    input_file: str,
    output_file: str,
    base_url: str = "https://www.asher2016.cn/bgpic/images/pic",
):
    """转换 JSON 格式

    Args:
        input_file: 输入 JSON 文件路径
        output_file: 输出 JSON 文件路径
        base_url: 图片基础 URL
    """
    # 加载输入文件
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    results = []
    for item in data:
        # 跳过失败的记录
        if item.get("status") != "success":
            print(f"跳过失败记录: {item.get('filename')}")
            continue

        # 提取 filename 并去掉扩展名作为 id
        filename = item.get("filename", "")
        if not filename:
            continue

        # 提取文件名（不含扩展名）作为 id
        file_id = Path(filename).stem

        # 构建图片 URL
        image_url = f"{base_url}/{filename}"

        # 提取 description
        description = item.get("description", "")

        results.append({
            "id": file_id,
            "image_url": image_url,
            "description": description,
        })

    # 按 id 排序
    results.sort(key=lambda x: x["id"])

    # 保存输出文件
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"转换完成: {len(results)} 条记录")
    print(f"输出文件: {output_file}")

    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="背景图 JSON 转换工具")
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="输入 JSON 文件路径",
    )
    parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="输出 JSON 文件路径",
    )
    parser.add_argument(
        "--base-url",
        default="https://www.asher2016.cn/bgpic/images/pic",
        help="图片基础 URL",
    )

    args = parser.parse_args()

    convert(args.input, args.output, args.base_url)
