#!/bin/bash

# AI穿搭助手 增强版启动脚本

echo "👗 AI智能穿搭助手 (增强版)"
echo "=========================="
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 进入服务器目录
cd "$(dirname "$0")/server"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt -q

# 创建必要目录
mkdir -p uploads static backups

# 检查环境变量
if [ -z "$OPENWEATHER_API_KEY" ]; then
    echo "⚠️  未设置OPENWEATHER_API_KEY，将使用模拟天气数据"
fi

if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  未设置OPENAI_API_KEY，将使用默认图片和识别"
fi

# 启动服务
echo ""
echo "🚀 启动后端服务..."
echo "📍 API地址: http://localhost:9091"
echo ""
echo "📱 小程序开发:"
echo "   1. 打开微信开发者工具"
echo "   2. 导入 miniprogram 目录"
echo "   3. 修改 app.js 中的 baseUrl"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python3 app_enhanced.py
