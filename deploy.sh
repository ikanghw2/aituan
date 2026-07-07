#!/bin/bash
# AI 团务管理平台 - 一键部署脚本
# 用法：在腾讯云服务器上执行：bash deploy.sh
set -e

echo "=========================================="
echo "  AI 团务管理平台 - 一键部署"
echo "=========================================="

# 1. 检测 Docker
if ! command -v docker &>/dev/null; then
    echo "[1/4] 安装 Docker..."
    curl -fsSL https://get.docker.com | sh
else
    echo "[1/4] Docker 已安装 ✅"
fi

# 2. 检测 docker compose 插件
if ! docker compose version &>/dev/null; then
    echo "[2/4] 安装 Docker Compose..."
    apt update && apt install -y docker-compose-plugin
else
    echo "[2/4] Docker Compose 已安装 ✅"
fi

# 3. 检查 .env 文件
echo "[3/4] 检查配置文件..."
if [ ! -f .env ]; then
    echo "  ⚠️  根目录 .env 不存在，创建默认配置..."
    cat > .env <<'EOF'
DB_PASSWORD=root123
DB_NAME=ai_tuanwei
EOF
fi
if [ ! -f backend/.env ]; then
    echo "  ⚠️  backend/.env 不存在，创建默认配置..."
    cat > backend/.env <<'EOF'
DB_TYPE=mysql
DB_HOST=mysql
DB_PORT=3306
DB_USER=root
DB_PASSWORD=root123
DB_NAME=ai_tuanwei
REDIS_HOST=redis
REDIS_PORT=6379
JWT_SECRET_KEY=change-this-to-a-secure-random-key-in-production
WEWORK_CORP_ID=
WEWORK_AGENT_ID=
WEWORK_SECRET=
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_MODEL=deepseek-chat
DEBUG=false
EOF
fi
echo "  ✅ 配置文件就绪"

# 4. 启动项目
echo "[4/4] 启动 Docker 容器..."
docker compose up -d

echo ""
echo "=========================================="
echo "  ✅ 部署完成！"
echo "=========================================="
echo ""
echo "  访问地址: http://$(curl -s ifconfig.me):80"
echo "  后端 API: http://$(curl -s ifconfig.me):8000"
echo "  测试账号: 2024001 / 123456"
echo ""
echo "  查看日志: docker compose logs -f"
echo "  停止服务: docker compose down"
echo "=========================================="
