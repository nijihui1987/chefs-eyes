# 批量识别工具 (batch_recognize)

批量上传图片到 OSS 并调用 LLM 识别生成描述文本。

## 功能

1. 读取本地文件夹中的图片文件
2. 上传到 OSS 指定目录
3. 调用阿里百炼 VL 模型（qwen-vl-plus）识别每张图片
4. 生成 JSON 文件，包含 id、image_url、description

## 输出格式

```json
[
  {
    "id": "bg_001",
    "image_url": "https://nijihui.oss-cn-hangzhou.aliyuncs.com/masterpiece/backgrounds/xxx.jpg",
    "description": "中式宴客硬菜风格，深色背景，突出菜品..."
  }
]
```

## 环境变量

需要配置以下环境变量（或 .env 文件）：

```bash
# 阿里云 OSS
ALIYUN_ACCESS_KEY_ID=your_key_id
ALIYUN_ACCESS_KEY_SECRET=your_key_secret
ALIYUN_OSS_BUCKET=nijihui
ALIYUN_OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com

# 阿里百炼
DASHSCOPE_API_KEY=your_api_key
```

## 使用方法

```bash
# 基本用法
python tools/batch_recognize/batch_recognize.py \
    --input /path/to/images \
    --output ./backgrounds.json

# 指定 OSS 目录和并发数
python tools/batch_recognize/batch_recognize.py \
    --input /path/to/images \
    --output ./backgrounds.json \
    --oss-dir masterpiece/backgrounds \
    --workers 10
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input`, `-i` | 输入图片文件夹路径 | 必需 |
| `--output`, `-o` | 输出 JSON 文件路径 | 必需 |
| `--oss-dir` | OSS 存储目录 | masterpiece/backgrounds |
| `--workers`, `-w` | 最大并发数 | 5 |
| `--api-key` | 覆盖默认 DashScope API Key | - |

## 注意事项

1. 支持的图片格式：jpg、jpeg、png、webp、bmp
2. ID 使用文件名（不含扩展名），如 `image01.jpg` → `bg_image01`
3. 并发数不宜过高，建议 5-10
4. 识别失败会跳过，不会中断整个过程
