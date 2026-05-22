#!/bin/bash

# AI穿搭助手 功能测试脚本

set -e

echo "🧪 AI穿搭助手 功能测试"
echo "====================="
echo ""

# 检查后端服务
echo "📡 检查后端服务..."
if curl -s http://localhost:9091/api/stats > /dev/null; then
    echo "✅ 后端服务正常"
else
    echo "❌ 后端服务未启动"
    echo "请先运行: ./start.sh"
    exit 1
fi

# 测试用户注册
echo ""
echo "👤 测试用户注册..."
REGISTER_RESULT=$(curl -s -X POST http://localhost:9091/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123",
    "email": "test@example.com",
    "gender": "male",
    "style_preference": ["休闲", "运动"]
  }')

if echo "$REGISTER_RESULT" | grep -q "token"; then
    echo "✅ 用户注册成功"
    TOKEN=$(echo "$REGISTER_RESULT" | grep -o '"token":"[^"]*' | cut -d'"' -f4)
else
    echo "❌ 用户注册失败"
    echo "$REGISTER_RESULT"
fi

# 测试用户登录
echo ""
echo "🔐 测试用户登录..."
LOGIN_RESULT=$(curl -s -X POST http://localhost:9091/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123"
  }')

if echo "$LOGIN_RESULT" | grep -q "token"; then
    echo "✅ 用户登录成功"
    TOKEN=$(echo "$LOGIN_RESULT" | grep -o '"token":"[^"]*' | cut -d'"' -f4)
else
    echo "❌ 用户登录失败"
    echo "$LOGIN_RESULT"
fi

# 测试获取风格列表
echo ""
echo "🎨 测试获取风格列表..."
STYLES_RESULT=$(curl -s http://localhost:9091/api/styles)
if echo "$STYLES_RESULT" | grep -q "休闲"; then
    echo "✅ 获取风格列表成功"
    echo "   支持风格: $(echo "$STYLES_RESULT" | grep -o '"name":"[^"]*' | cut -d'"' -f4 | tr '\n' ', ')"
else
    echo "❌ 获取风格列表失败"
fi

# 测试获取用户资料
echo ""
echo "📋 测试获取用户资料..."
PROFILE_RESULT=$(curl -s http://localhost:9091/api/auth/profile \
  -H "Authorization: Bearer $TOKEN")

if echo "$PROFILE_RESULT" | grep -q "testuser"; then
    echo "✅ 获取用户资料成功"
else
    echo "❌ 获取用户资料失败"
fi

# 测试获取统计信息
echo ""
echo "📊 测试获取统计信息..."
STATS_RESULT=$(curl -s http://localhost:9091/api/stats \
  -H "Authorization: Bearer $TOKEN")

if echo "$STATS_RESULT" | grep -q "clothes_stats"; then
    echo "✅ 获取统计信息成功"
else
    echo "❌ 获取统计信息失败"
fi

echo ""
echo "✅ 测试完成！"
echo ""
echo "📱 小程序开发:"
echo "   1. 打开微信开发者工具"
echo "   2. 导入 miniprogram 目录"
echo "   3. 修改 app.js 中的 baseUrl"
echo "   4. 开始开发调试"
