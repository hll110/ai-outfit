# AI智能穿搭助手 (增强版)

> 基于微信小程序的AI穿搭推荐应用 - 全面升级版

## 功能特点

### 核心功能
- 🔐 **用户系统**: 注册登录，个人数据持久化
- 🌤️ **天气感知**: 实时天气、天气预报、舒适度指数
- 👗 **智能搭配**: AI智能穿搭推荐，多套方案选择
- 📸 **效果图生成**: AI自动生成穿搭效果图
- 👕 **衣柜管理**: 智能衣物管理，分类、标签、收藏
- 🎨 **风格偏好**: 支持8种风格选择
- 📊 **数据统计**: 详细的统计分析和可视化
- 📱 **响应式设计**: 适配各种手机屏幕

### 增强功能
- 🤖 **衣物智能识别**: AI自动识别衣物类型、颜色、材质、风格
- 🎨 **更多风格支持**: 休闲、正式、运动、潮流、复古、街头、简约、文艺
- 📤 **社交分享功能**: 支持微信、微博、QQ分享
- 🛒 **购物链接推荐**: 淘宝、京东、拼多多购物链接
- 📊 **数据分析服务**: 衣物统计、穿搭分析、消费分析
- 💾 **数据备份恢复**: 完整的数据备份和恢复功能
- 🌤️ **天气服务增强**: 舒适度指数、穿搭建议
- 🎯 **智能推荐**: 基于用户习惯的个性化推荐

## 技术栈

### 前端（微信小程序）
- 微信小程序原生开发
- WXML + WXSS + JavaScript
- 自定义组件
- 响应式设计

### 后端（Flask API）
- Python Flask
- SQLAlchemy ORM
- SQLite数据库
- JWT认证
- OpenAI API（图像生成+衣物识别）
- OpenWeatherMap API（天气）
- Geopy（地理位置）
- 数据分析服务
- 备份服务

## 项目结构

```
ai-outfit/
├── miniprogram/              # 小程序前端
│   ├── pages/
│   │   ├── login/           # 登录注册
│   │   ├── index/           # 首页（天气、场合、风格选择）
│   │   ├── wardrobe/        # 衣柜页面（AI识别、购物链接）
│   │   ├── result/          # 结果页面（分享、购物推荐）
│   │   ├── profile/         # 个人中心（统计分析）
│   │   └── webview/         # 网页浏览（购物链接）
│   ├── components/          # 自定义组件
│   │   ├── weather-card/    # 天气卡片组件
│   │   ├── clothing-card/   # 衣物卡片组件
│   │   ├── outfit-card/     # 穿搭卡片组件
│   │   └── stats-chart/     # 统计图表组件
│   ├── utils/               # 工具函数
│   ├── images/              # 图片资源
│   ├── app.js               # 小程序入口
│   ├── app.json             # 小程序配置
│   └── app.wxss             # 全局样式
├── server/                   # 后端服务
│   ├── app_enhanced.py      # 增强版Flask应用
│   ├── services/            # 服务模块
│   │   ├── weather_service.py    # 天气服务
│   │   ├── outfit_service.py     # 穿搭服务
│   │   ├── analytics_service.py  # 分析服务
│   │   └── backup_service.py     # 备份服务
│   ├── requirements.txt     # Python依赖
│   ├── uploads/             # 上传文件目录
│   ├── static/              # 静态文件
│   └── backups/             # 备份文件目录
├── start_enhanced.sh         # 增强版启动脚本
├── test.sh                   # 测试脚本
├── upload.sh                 # 自动上传脚本
├── project.config.json       # 项目配置
├── package.json              # 项目信息
└── README.md                 # 项目说明
```

## 快速开始

### 1. 后端服务

```bash
# 克隆项目
git clone https://github.com/hll110/ai-outfit.git
cd ai-outfit

# 启动增强版后端服务
./start_enhanced.sh

# 运行测试
./test.sh
```

### 2. 小程序开发

1. 下载并安装[微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开微信开发者工具
3. 导入项目，选择 `miniprogram` 目录
4. 配置小程序AppID
5. 修改 `app.js` 中的 `baseUrl` 为后端API地址
6. 开始开发调试

## API接口

### 用户认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/profile` - 获取用户资料
- `PUT /api/auth/profile` - 更新用户资料

### 衣物管理
- `POST /api/clothes` - 上传衣物图片（AI自动识别）
- `GET /api/clothes` - 获取用户衣物列表
- `PUT /api/clothes/<id>` - 更新衣物信息
- `DELETE /api/clothes/<id>` - 删除衣物

### 穿搭生成
- `POST /api/generate_outfit` - 生成穿搭建议
- `GET /api/outfits` - 获取穿搭历史
- `POST /api/outfits/<id>/rate` - 为穿搭评分
- `POST /api/outfits/<id>/share` - 分享穿搭

### 天气查询
- `GET /api/weather` - 获取当前天气
- `GET /api/weather/forecast` - 获取天气预报

### 统计分析
- `GET /api/analytics/clothes` - 衣物统计分析
- `GET /api/analytics/outfits` - 穿搭统计分析
- `GET /api/analytics/consumption` - 消费分析
- `GET /api/analytics/recommendations` - 风格推荐

### 数据备份
- `POST /api/backup/create` - 创建备份
- `GET /api/backup/list` - 获取备份列表
- `POST /api/backup/restore` - 恢复备份
- `POST /api/backup/export` - 导出用户数据
- `POST /api/backup/import` - 导入用户数据

### 风格管理
- `GET /api/styles` - 获取所有风格
- `POST /api/styles` - 创建新风格

## 数据库模型

### User（用户）
- id: 用户ID
- username: 用户名
- email: 邮箱
- password_hash: 密码哈希
- gender: 性别
- style_preference: 风格偏好（JSON）
- avatar: 头像
- bio: 个人简介
- created_at: 创建时间

### ClothingItem（衣物）
- id: 衣物ID
- user_id: 用户ID
- category: 类别（top/bottom/shoes/accessory）
- subcategory: 子类别
- color: 颜色
- color_hex: 颜色代码
- style: 风格
- brand: 品牌
- season: 季节
- material: 材质
- pattern: 图案
- image_path: 图片路径
- tags: 标签（JSON）
- favorite: 收藏
- wear_count: 穿搭次数
- last_worn: 上次穿搭时间
- purchase_price: 购买价格
- purchase_date: 购买日期
- shopping_link: 购物链接
- ai_recognition: AI识别结果（JSON）
- created_at: 创建时间

### Outfit（穿搭）
- id: 穿搭ID
- user_id: 用户ID
- weather_temp: 温度
- weather_desc: 天气描述
- weather_humidity: 湿度
- weather_wind: 风速
- location: 位置
- occasion: 场合
- style: 风格
- items: 衣物ID列表（JSON）
- ai_suggestion: AI建议
- generated_image: 生成图片路径
- rating: 评分
- feedback: 反馈
- is_public: 是否公开分享
- created_at: 创建时间

## 环境变量

```bash
# 天气API
OPENWEATHER_API_KEY=your_openweather_api_key

# AI图像生成和识别
OPENAI_API_KEY=your_openai_api_key

# 数据库
DATABASE_URL=sqlite:///outfit.db

# JWT密钥
SECRET_KEY=your_secret_key
```

## 开发日志

- 2026-05-22: 项目初始化，完成基础框架
- 2026-05-22: 完成小程序前端页面
- 2026-05-22: 完成后端API开发
- 2026-05-22: 添加用户认证功能
- 2026-05-22: 添加数据持久化
- 2026-05-22: 实现衣物智能识别
- 2026-05-22: 添加更多风格支持
- 2026-05-22: 实现社交分享功能
- 2026-05-22: 添加购物链接推荐
- 2026-05-22: 实现数据分析服务
- 2026-05-22: 实现数据备份服务
- 2026-05-22: 增强天气服务
- 2026-05-22: 优化穿搭算法

## 待办功能

- [x] 用户登录注册
- [x] 衣物智能识别
- [x] 更多风格支持
- [x] 社交分享功能
- [x] 购物链接推荐
- [x] 衣物智能管理
- [x] 天气感知
- [x] AI穿搭生成
- [x] 数据持久化
- [x] 统计分析
- [x] 数据备份恢复
- [ ] 更多AI功能
- [ ] 社区功能
- [ ] 电商集成

## 自动上传

```bash
# 使用自动上传脚本
./upload.sh "提交信息"

# 或者手动上传
git add .
git commit -m "提交信息"
git push origin master
```

## 测试

```bash
# 运行测试脚本
./test.sh
```

## 许可证

MIT License

## 联系方式

- GitHub: https://github.com/hll110
- 项目地址: https://github.com/hll110/ai-outfit
