#!/bin/bash

# AI穿搭助手 GitHub 设置脚本

set -e

# 请设置您的GitHub Personal Access Token
# 获取Token: GitHub → Settings → Developer settings → Personal access tokens → Generate new token
TOKEN="${GITHUB_TOKEN:-}"

if [ -z "$TOKEN" ]; then
    echo "❌ 请设置GITHUB_TOKEN环境变量"
    echo "使用方法: export GITHUB_TOKEN=your_token_here"
    exit 1
fi

REPO_NAME="ai-outfit"
REPO_DESC="👗 AI智能穿搭助手 - 微信小程序 + Flask后端"

echo "🚀 AI穿搭助手 GitHub 设置"
echo "========================"
echo ""

# 获取用户名
echo "📡 验证GitHub Token..."
USERNAME=$(curl -s -H "Authorization: token $TOKEN" https://api.github.com/user | grep -o '"login":"[^"]*' | cut -d'"' -f4)

if [ -z "$USERNAME" ]; then
    echo "❌ 无法获取GitHub用户名，请检查Token是否正确"
    exit 1
fi

echo "✅ 认证成功！用户: $USERNAME"

# 检查仓库是否存在
echo ""
echo "📁 检查仓库 $REPO_NAME 是否存在..."
REPO_EXISTS=$(curl -s -H "Authorization: token $TOKEN" https://api.github.com/repos/$USERNAME/$REPO_NAME | grep -c '"id"')

if [ "$REPO_EXISTS" -eq 0 ]; then
    echo "📁 创建新仓库: $REPO_NAME"
    curl -s -H "Authorization: token $TOKEN" \
         -H "Content-Type: application/json" \
         -d "{\"name\":\"$REPO_NAME\",\"description\":\"$REPO_DESC\",\"private\":false}" \
         https://api.github.com/user/repos > /dev/null
    echo "✅ 仓库创建成功！"
else
    echo "⚠️  仓库已存在，将使用现有仓库"
fi

echo ""
echo "📍 仓库地址: https://github.com/$USERNAME/$REPO_NAME"
