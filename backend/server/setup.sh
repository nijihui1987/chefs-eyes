#!/bin/bash
# asher2016.cn 服务器初始化脚本
# 运行方式: curl -sL <URL> | bash 或直接运行: bash setup.sh

set -e

WEB_ROOT="/var/www/asher2016.cn"

echo "=== asher2016.cn 服务器初始化 ==="
echo "Web Root: $WEB_ROOT"

# 创建目录结构
echo "[1/5] 创建目录结构..."
mkdir -p $WEB_ROOT/html
mkdir -p $WEB_ROOT/uploads
mkdir -p $WEB_ROOT/images
mkdir -p $WEB_ROOT/images/thumbnails
mkdir -p $WEB_ROOT/images/hd
mkdir -p $WEB_ROOT/backgrounds
mkdir -p $WEB_ROOT/masterpiece
mkdir -p $WEB_ROOT/masterpiece/originals
mkdir -p $WEB_ROOT/masterpiece/generated
mkdir -p $WEB_ROOT/masterpiece/backgrounds
mkdir -p $WEB_ROOT/library
mkdir -p $WEB_ROOT/logs
echo "  ✓ 目录结构已创建"

# 设置权限
echo "[2/5] 设置权限..."
chmod -R 755 $WEB_ROOT
chmod -R 777 $WEB_ROOT/uploads
chmod -R 777 $WEB_ROOT/images
chmod -R 777 $WEB_ROOT/images/thumbnails
chmod -R 777 $WEB_ROOT/images/hd
chmod -R 777 $WEB_ROOT/masterpiece
chmod -R 777 $WEB_ROOT/masterpiece/originals
chmod -R 777 $WEB_ROOT/masterpiece/generated
chmod -R 777 $WEB_ROOT/backgrounds
chmod -R 777 $WEB_ROOT/library
echo "  ✓ 权限已设置"

# 创建默认 index.html
echo "[3/5] 创建默认页面..."
cat > $WEB_ROOT/html/index.html << 'HTMLEOF'
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>asher2016.cn</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .container {
            background: white;
            padding: 60px 80px;
            border-radius: 20px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            text-align: center;
            max-width: 600px;
        }
        h1 {
            color: #1a202c;
            font-size: 2.5rem;
            margin-bottom: 20px;
            font-weight: 700;
        }
        .status {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: #c6f6d5;
            color: #22543d;
            padding: 8px 16px;
            border-radius: 50px;
            font-size: 0.9rem;
            font-weight: 500;
            margin-bottom: 30px;
        }
        .status::before {
            content: '';
            width: 8px;
            height: 8px;
            background: #48bb78;
            border-radius: 50%;
        }
        .info {
            background: #f7fafc;
            padding: 30px;
            border-radius: 12px;
            text-align: left;
        }
        .info h3 {
            color: #2d3748;
            margin-bottom: 15px;
            font-size: 1rem;
        }
        .info ul {
            list-style: none;
            color: #4a5568;
            font-size: 0.95rem;
            line-height: 2;
        }
        .info li::before {
            content: '→';
            margin-right: 10px;
            color: #667eea;
        }
        .info a {
            color: #667eea;
            text-decoration: none;
        }
        .info a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>asher2016.cn</h1>
        <div class="status">服务器运行中</div>
        <div class="info">
            <h3>目录说明</h3>
            <ul>
                <li><a href="/uploads/">/uploads</a> - 用户上传文件</li>
                <li><a href="/images/">/images</a> - 处理后图片</li>
                <li><a href="/backgrounds/">/backgrounds</a> - 背景图库</li>
                <li><a href="/masterpiece/">/masterpiece</a> - 大师成相</li>
                <li><a href="/library/">/library</a> - 图片库</li>
            </ul>
        </div>
    </div>
</body>
</html>
HTMLEOF
echo "  ✓ 默认页面已创建"

# 测试目录可写性
echo "[4/5] 测试目录权限..."
TEST_FILES=("$WEB_ROOT/uploads/.test" "$WEB_ROOT/images/.test" "$WEB_ROOT/masterpiece/.test")
for test_file in "${TEST_FILES[@]}"; do
    if touch "$test_file" 2>/dev/null; then
        rm "$test_file"
        echo "  ✓ $(dirname $test_file) 可写"
    else
        echo "  ✗ $(dirname $test_file) 不可写!"
    fi
done

echo "[5/5] 完成!"
echo ""
echo "=== 初始化完成 ==="
echo ""
echo "下一步操作:"
echo "1. 安装 Caddy: apt update && apt install caddy"
echo "2. 配置 Caddy: cp Caddyfile /etc/caddy/Caddyfile"
echo "3. 验证配置: caddy validate --config /etc/caddy/Caddyfile"
echo "4. 重启服务: systemctl restart caddy"
echo ""
echo "目录结构:"
tree -L 2 $WEB_ROOT 2>/dev/null || ls -R $WEB_ROOT
