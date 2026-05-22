#!/bin/bash

# AI穿搭助手 自动上传脚本

set -e

REPO_NAME="ai-outfit"
GITHUB_URL="https://github.com/hll110/ai-outfit.git"

echo "🚀 AI穿搭助手 自动上传"
echo "====================="
echo ""

# 检查是否有更改
if [ -z "$(git status --porcelain)" ]; then
    echo "✅ 没有需要提交的更改"
    exit 0
fi

# 显示更改
echo "📋 检测到以下更改:"
git status --short
echo ""

# 获取提交信息
if [ -z "$1" ]; then
    echo "请输入提交信息:"
    read -r COMMIT_MSG
else
    COMMIT_MSG="$1"
fi

if [ -z "$COMMIT_MSG" ]; then
    echo "❌ 提交信息不能为空"
    exit 1
fi

# 添加所有更改
echo "📦 添加文件..."
git add .

# 提交更改
echo "💾 提交更改..."
git commit -m "$COMMIT_MSG"

# 推送到GitHub
echo "🚀 推送到GitHub..."
git push origin master

echo ""
echo "✅ 上传完成！"
echo "📍 仓库地址: $GITHUB_URL"
