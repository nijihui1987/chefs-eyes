#!/usr/bin/env python3
"""
批量识别工具 - 批量上传图片到 OSS 并调用 LLM 识别生成描述

用法:
    python batch_recognize.py --input /path/to/images --output ./output.json [--oss-dir masterpiece/backgrounds]

输出格式:
    [
        {"id": "bg_001", "image_url": "https://...", "description": "..."},
        ...
    ]
"""

import argparse
import json
import os
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.core.config import settings
from app.services.oss_service import OSSService
from app.services.vision_service import vision_service
from app.schemas.vision import ImageUnderstandRequest


class BatchRecognizeTool:
    """批量识别工具"""

    SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}

    def __init__(
        self,
        input_dir: str,
        output_file: str,
        oss_dir: str = "masterpiece/backgrounds",
        max_workers: int = 5,
        api_key: Optional[str] = None,
    ):
        """初始化工具

        Args:
            input_dir: 输入图片文件夹路径
            output_file: 输出 JSON 文件路径
            oss_dir: OSS 存储目录
            max_workers: 最大并发数
            api_key: 可选，覆盖默认的 DashScope API Key
        """
        self.input_dir = Path(input_dir)
        self.output_file = Path(output_file)
        self.oss_dir = oss_dir
        self.max_workers = max_workers

        # 初始化 OSS 服务
        self.oss_service = OSSService()

        # 使用默认配置或覆盖 API Key
        self.api_key = api_key or settings.DASHSCOPE_API_KEY
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY is required")

    def get_image_files(self) -> list[Path]:
        """获取文件夹中的所有图片文件"""
        if not self.input_dir.exists():
            raise FileNotFoundError(f"输入目录不存在: {self.input_dir}")

        image_files = []
        for ext in self.SUPPORTED_EXTENSIONS:
            image_files.extend(self.input_dir.glob(f"*{ext}"))
            image_files.extend(self.input_dir.glob(f"*{ext.upper()}"))

        return sorted(image_files)

    def upload_to_oss(self, file_path: Path) -> str:
        """上传单个文件到 OSS

        Args:
            file_path: 本地文件路径

        Returns:
            str: OSS 上的公开访问 URL
        """
        # 生成 OSS 存储路径
        filename = file_path.name
        timestamp = uuid.uuid4().hex[:8]
        object_key = f"{self.oss_dir}/{timestamp}_{filename}"

        # 上传文件
        result = self.oss_service.upload_file(object_key, str(file_path))
        return result["object_url"]

    def recognize_image(self, image_url: str, prompt: str) -> str:
        """调用 LLM 识别图片

        Args:
            image_url: 图片 URL
            prompt: 提示词

        Returns:
            str: 识别的描述文本
        """
        request = ImageUnderstandRequest(
            image_url=image_url,
            question=prompt,
            model="qwen-vl-plus",
        )
        result = vision_service.understand_image(request)
        return result.answer

    def parse_description(self, raw_answer: str) -> str:
        """解析 LLM 返回的原始答案，提取描述文本"""
        # 去除 markdown 代码块标记
        answer = raw_answer.strip()
        if answer.startswith("```"):
            # 去掉 ```json 或 ``` 等标记
            lines = answer.split("\n")
            if len(lines) > 2:
                answer = "\n".join(lines[1:-1])
            else:
                answer = answer.strip("`")

        # 尝试解析 JSON
        try:
            data = json.loads(answer)
            # 如果是包含 description 的 JSON
            if isinstance(data, dict) and "description" in data:
                return data["description"]
            # 如果是完整的菜品识别 JSON
            if isinstance(data, dict) and "dish_name" in data:
                parts = [data.get("description", "")]
                if data.get("business_type"):
                    parts.insert(0, data["business_type"])
                if data.get("cuisine_type"):
                    parts.insert(0, data["cuisine_type"])
                return " ".join(filter(None, parts))
        except json.JSONDecodeError:
            pass

        # 如果无法解析，直接返回原始文本的前200字
        return answer[:200] if len(answer) > 200 else answer

    def process_single_image(self, file_path: Path, index: int) -> Optional[dict]:
        """处理单个图片

        Args:
            file_path: 图片文件路径
            index: 图片索引

        Returns:
            dict: 处理结果，包含 id, image_url, description
        """
        try:
            print(f"  [{index}] 处理: {file_path.name}")

            # 上传到 OSS
            image_url = self.upload_to_oss(file_path)
            print(f"       上传成功: {image_url}")

            # 生成图片描述提示词
            prompt = """请分析这张背景图片，返回详细的描述信息。

请严格以 JSON 格式返回，格式如下：
{
  "description": "图片的详细描述，包括风格、场景、适用场景等"
}

只返回 JSON，不要包含其他文字。"""

            # 调用 LLM 识别
            raw_answer = self.recognize_image(image_url, prompt)
            description = self.parse_description(raw_answer)
            print(f"       识别成功: {description[:50]}...")

            # 生成 ID（使用文件名作为基础，去掉扩展名）
            file_stem = file_path.stem
            bg_id = f"bg_{file_stem}" if file_stem else f"bg_{index:04d}"

            return {
                "id": bg_id,
                "image_url": image_url,
                "description": description,
            }

        except Exception as e:
            print(f"  [{index}] 处理失败: {file_path.name}, 错误: {e}")
            return None

    def run(self) -> None:
        """运行批量识别"""
        print(f"\n{'='*60}")
        print("批量识别工具")
        print(f"{'='*60}")
        print(f"输入目录: {self.input_dir}")
        print(f"输出文件: {self.output_file}")
        print(f"OSS 目录: {self.oss_dir}")
        print(f"并发数: {self.max_workers}")
        print(f"{'='*60}\n")

        # 获取图片文件列表
        image_files = self.get_image_files()
        if not image_files:
            print("未找到任何图片文件！")
            return

        print(f"找到 {len(image_files)} 个图片文件\n")

        # 处理图片
        results = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self.process_single_image, fp, i): fp
                for i, fp in enumerate(image_files, 1)
            }

            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)

        # 按 ID 排序
        results.sort(key=lambda x: x["id"])

        # 保存结果
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"\n{'='*60}")
        print(f"处理完成！")
        print(f"成功: {len(results)}/{len(image_files)}")
        print(f"输出文件: {self.output_file}")
        print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="批量识别工具 - 上传图片到 OSS 并调用 LLM 识别"
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="输入图片文件夹路径",
    )
    parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="输出 JSON 文件路径",
    )
    parser.add_argument(
        "--oss-dir",
        default="masterpiece/backgrounds",
        help="OSS 存储目录 (默认: masterpiece/backgrounds)",
    )
    parser.add_argument(
        "--workers",
        "-w",
        type=int,
        default=5,
        help="最大并发数 (默认: 5)",
    )
    parser.add_argument(
        "--api-key",
        help="覆盖默认的 DashScope API Key",
    )

    args = parser.parse_args()

    tool = BatchRecognizeTool(
        input_dir=args.input,
        output_file=args.output,
        oss_dir=args.oss_dir,
        max_workers=args.workers,
        api_key=args.api_key,
    )
    tool.run()


if __name__ == "__main__":
    main()
