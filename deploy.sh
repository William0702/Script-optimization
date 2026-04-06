#!/bin/bash

# Script Optimizer API 部署脚本
# V2.7 全功能版

echo "🎬 Script Optimizer API 部署脚本"
echo "================================"

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "⚠️  .env文件不存在，从模板创建..."
    cp .env.example .env
    echo "⚠️  请编辑.env文件，填入你的API Keys和LLM配置"
    exit 1
fi

# 检查必要的环境变量
source .env

if [ -z "$API_KEYS" ]; then
    echo "❌ API_KEYS未配置"
    exit 1
fi

if [ -z "$LLM_API_KEY" ]; then
    echo "⚠️  LLM_API_KEY未配置，优化功能将无法使用"
fi

# 构建并启动
echo ""
echo "🚀 开始构建Docker镜像..."
cd docker
docker-compose build

echo ""
echo "🚀 启动服务..."
docker-compose up -d

echo ""
echo "⏳ 等待服务启动..."
sleep 5

# 健康检查
echo ""
echo "🔍 健康检查..."
HEALTH=$(curl -s http://localhost:8000/health | grep -o '"status":"healthy"')

if [ ! -z "$HEALTH" ]; then
    echo "✅ 服务启动成功！"
    echo ""
    echo "📡 API端点："
    echo "  - 主页：http://localhost:8000/"
    echo "  - 文档：http://localhost:8000/docs"
    echo "  - 健康：http://localhost:8000/health"
    echo ""
    echo "🔑 API认证："
    echo "  Authorization: Bearer your-api-key"
    echo ""
    echo "🧪 测试命令："
    echo "  curl http://localhost:8000/health"
    echo ""
    echo "📚 查看日志："
    echo "  docker-compose logs -f"
else
    echo "❌ 服务启动失败，请检查日志："
    echo "  docker-compose logs"
fi
