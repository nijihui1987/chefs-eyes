# 智能成片插件

将普通菜品照片转换为专业级营销素材的插件。

## 功能介绍

智能成片插件提供一套完整的菜品图片处理流程：

1. **识别菜品** - AI 自动识别上传的菜品照片
2. **匹配背景** - AI 匹配最合适的背景图（需用户确认）
3. **生成图片** - AI 生成最终的专业级营销素材（需用户确认）

## 插件信息

- **ID**: `smart_slice`
- **版本**: 1.0.0
- **作者**: chef-eyes

## 步骤说明

| 步骤 | ID | 自动执行 | 需要确认 |
|------|-----|----------|----------|
| 识别菜品 | recognizing | 是 | 否 |
| 匹配背景 | matching | 是 | 是 |
| 生成图片 | generating | 否 | 是 |

## 配置项

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| default_style | select | professional | 默认风格（专业/暖色/小清新） |
| auto_enhance | boolean | true | 生成后自动优化图片质量 |

## 使用方式

1. 上传菜品原图
2. 等待 AI 识别菜品
3. 确认或调整 AI 匹配的背景
4. 确认生成最终图片
5. 下载或分享生成的营销素材

## API 路由

- `POST /api/plugins/smart_slice/tasks` - 创建任务
- `GET /api/plugins/smart_slice/tasks/{task_id}` - 获取任务状态
- `POST /api/plugins/smart_slice/tasks/{task_id}/confirm` - 确认步骤
- `POST /api/plugins/smart_slice/tasks/{task_id}/cancel` - 取消任务

## 权限要求

- `oss:upload` - 上传图片到 OSS
- `ark:invoke` - 调用方舟 API 生成图片