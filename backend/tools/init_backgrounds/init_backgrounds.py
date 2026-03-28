#!/usr/bin/env python3
"""
背景图初始化工具 - 将背景图导入向量数据库

用法:
    python init_backgrounds.py --input ./backgrounds.json [--collection backgrounds] [--drop]

输入 JSON 格式:
    [
        {"id": "bg_001", "image_url": "https://...", "description": "..."},
        ...
    ]
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.core.database import SessionLocal
from app.models.background_image import BackgroundImage, VectorStatus
from app.services.vector_service import VectorService
from app.services.embedding_service import get_embedding_service


class InitBackgroundsTool:
    """背景图初始化工具"""

    def __init__(
        self,
        input_file: str,
        collection: str = "backgrounds",
        drop_existing: bool = False,
    ):
        """初始化工具

        Args:
            input_file: 输入 JSON 文件路径
            collection: Qdrant collection 名称
            drop_existing: 是否删除已存在的 collection
        """
        self.input_file = Path(input_file)
        self.collection = collection
        self.drop_existing = drop_existing
        self.vector_service = VectorService()
        self.embedding_service = get_embedding_service()

    def load_json(self) -> list[dict]:
        """加载 JSON 文件"""
        if not self.input_file.exists():
            raise FileNotFoundError(f"输入文件不存在: {self.input_file}")

        with open(self.input_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def init_collection(self) -> None:
        """初始化 Qdrant collection"""
        if self.drop_existing:
            print(f"  删除已存在的 collection: {self.collection}")
            try:
                self.vector_service.delete_collection(self.collection)
                print(f"  删除成功")
            except Exception as e:
                print(f"  删除失败或 collection 不存在: {e}")

        # 检查 collection 是否存在
        if self.vector_service.collection_exists(self.collection):
            print(f"  Collection '{self.collection}' 已存在")
        else:
            print(f"  创建 collection: {self.collection}")
            self.vector_service.create_collection(
                collection_name=self.collection,
                vector_size=1536,  # text-embedding-v2 实际是 1536 维
                distance="COSINE",
            )
            print(f"  创建成功")

    def vectorize_description(self, description: str) -> list[float]:
        """将描述文本转为向量

        Args:
            description: 描述文本

        Returns:
            list[float]: 向量
        """
        return self.embedding_service.embed_text(description)

    def import_to_database(self, items: list[dict], db) -> int:
        """导入到数据库

        Args:
            items: JSON 数据列表
            db: 数据库会话

        Returns:
            int: 导入数量
        """
        count = 0
        for item in items:
            # 检查是否已存在
            existing = db.query(BackgroundImage).filter(
                BackgroundImage.id == item["id"]
            ).first()

            if existing:
                print(f"  跳过（已存在）: {item['id']}")
                continue

            # 创建记录
            bg_image = BackgroundImage(
                id=item["id"],
                image_url=item["image_url"],
                description=item["description"],
                vector_status=VectorStatus.PENDING,
            )
            db.add(bg_image)
            count += 1

        db.commit()
        return count

    def import_to_qdrant(self, items: list[dict]) -> int:
        """导入向量到 Qdrant

        Args:
            items: JSON 数据列表

        Returns:
            int: 导入数量
        """
        from app.core.config import settings

        count = 0
        for idx, item in enumerate(items, 1):
            try:
                # 生成向量
                vector = self.vectorize_description(item["description"])

                # 从 image_url 中提取文件名
                # image_url 格式: https://www.asher2016.cn/bgpic/images/pic/324.png
                # 只提取文件名: 324.png
                image_url = item.get("image_url", "")
                filename = image_url.split("/")[-1] if image_url else item["id"] + ".png"

                # 插入 Qdrant（只存储文件名，不存储完整 URL）
                points = [{
                    "id": idx,  # 使用整数索引
                    "vector": vector,
                    "payload": {
                        "original_id": item["id"],  # 保存原始 ID
                        "filename": filename,        # 只存储文件名
                        "description": item["description"],
                    }
                }]

                self.vector_service.upsert(
                    collection_name=self.collection,
                    points=points,
                )

                print(f"  向量化成功: {item['id']} -> {filename} (point_id={idx})")
                count += 1

            except Exception as e:
                print(f"  向量化失败: {item['id']}, 错误: {e}")

        return count

    def update_vector_status(self, db) -> int:
        """更新数据库中的向量状态为已完成"""
        updated = db.query(BackgroundImage).filter(
            BackgroundImage.vector_status == VectorStatus.PENDING,
            BackgroundImage.vector_id.is_(None),
        ).update(
            {"vector_status": VectorStatus.COMPLETED},
            synchronize_session=False,
        )
        db.commit()
        return updated

    def run(self) -> None:
        """运行初始化"""
        print(f"\n{'='*60}")
        print("背景图初始化工具")
        print(f"{'='*60}")
        print(f"输入文件: {self.input_file}")
        print(f"Collection: {self.collection}")
        print(f"删除已存在: {self.drop_existing}")
        print(f"{'='*60}\n")

        # 加载 JSON
        print("1. 加载 JSON 文件...")
        items = self.load_json()
        print(f"   加载完成: {len(items)} 条记录\n")

        # 初始化 Collection
        print("2. 初始化 Qdrant Collection...")
        self.init_collection()
        print()

        # 导入数据库
        print("3. 导入数据库...")
        db = SessionLocal()
        try:
            db_count = self.import_to_database(items, db)
            print(f"   数据库导入完成: {db_count} 条新记录\n")
        finally:
            db.close()

        # 导入 Qdrant
        print("4. 导入向量数据库...")
        qdrant_count = self.import_to_qdrant(items)
        print(f"   向量导入完成: {qdrant_count} 条记录\n")

        # 更新状态
        print("5. 更新向量状态...")
        db = SessionLocal()
        try:
            updated = self.update_vector_status(db)
            print(f"   更新完成: {updated} 条记录\n")
        finally:
            db.close()

        print(f"{'='*60}")
        print(f"初始化完成！")
        print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="背景图初始化工具 - 将背景图导入向量数据库"
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="输入 JSON 文件路径",
    )
    parser.add_argument(
        "--collection",
        "-c",
        default="backgrounds",
        help="Qdrant collection 名称 (默认: backgrounds)",
    )
    parser.add_argument(
        "--drop",
        action="store_true",
        help="删除已存在的 collection 后重新创建",
    )

    args = parser.parse_args()

    tool = InitBackgroundsTool(
        input_file=args.input,
        collection=args.collection,
        drop_existing=args.drop,
    )
    tool.run()


if __name__ == "__main__":
    main()
