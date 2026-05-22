# AI智能穿搭助手

> 基于微信小程序的AI穿搭推荐应用

## 功能特点

- 🔐 **用户系统**: 注册登录，个人数据持久化
- 🌤️ **天气感知**: 自动获取位置和天气信息
- 👗 **智能搭配**: AI根据天气、场合、风格自动推荐穿搭
- 📸 **效果图生成**: AI自动生成穿搭效果图
- 👕 **衣柜管理**: 拍照上传衣物，智能分类管理
- 🎨 **风格偏好**: 支持多种风格选择
- 📊 **数据统计**: 穿搭历史、评分反馈
- 📱 **响应式设计**: 适配各种手机屏幕

## 技术栈

### 前端（微信小程序）
- 微信小程序原生开发
- WXML + WXSS + JavaScript
- 响应式设计

### 后端（Flask API）
- Python Flask
- SQLAlchemy ORM
- SQLite数据库
- JWT认证
- OpenAI API（图像生成）
- OpenWeatherMap API（天气）
- Geopy（地理位置）

## 项目结构

```
ai-outfit/
├── miniprogram/              # 小程序前端
│   ├── pages/
│   │   ├── login/           # 登录注册
│   │   ├── index/           # 首页
│   │   ├── wardrobe/        # 衣柜页面
│   │   ├── result/          # 结果页面
│   │   └── profile/         # 个人中心
│   ├── utils/               # 工具函数
│   ├── images/              # 图片资源
│   ├── app.js               # 小程序入口
│   ├── app.json             # 小程序配置
│   └── app.wxss             # 全局样式
├── server/                   # 后端服务
│   ├── app.py               # Flask应用
│   ├── requirements.txt     # Python依赖
│   ├── uploads/             # 上传文件目录
│   └── static/              # 静态文件
├── start.sh                  # 启动脚本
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

# 启动后端服务
./start.sh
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
- `POST /api/clothes` - 上传衣物图片
- `GET /api/clothes` - 获取用户衣物列表
- `PUT /api/clothes/<id>` - 更新衣物信息
- `DELETE /api/clothes/<id>` - 删除衣物

### 穿搭生成
- `POST /api/generate_outfit` - 生成穿搭建议
- `GET /api/outfits` - 获取穿搭历史
- `POST /api/outfits/<id>/rate` - 为穿搭评分

### 天气查询
- `GET /api/weather?lat=<lat>&lon=<lon>` - 获取天气信息

### 统计信息
- `GET /api/stats` - 获取用户统计信息

## 数据库模型

### User（用户）
- id: 用户ID
- username: 用户名
- email: 邮箱
- password_hash: 密码哈希
- gender: 性别
- style_preference: 风格偏好
- avatar: 头像
- created_at: 创建时间

### ClothingItem（衣物）
- id: 衣物ID
- user_id: 用户ID
- category: 类别（top/bottom/shoes/accessory）
- subcategory: 子类别
- color: 颜色
- style: 风格
- brand: 品牌
- season: 季节
- image_path: 图片路径
- tags: 标签（JSON）
- favorite: 收藏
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
- items: 衣物ID列表（JSON）
- ai_suggestion: AI建议
- generated_image: 生成图片路径
- rating: 评分
- feedback: 反馈
- created_at: 创建时间

## 环境变量

```bash
# 天气API
OPENWEATHER_API_KEY=your_openweather_api_key

# AI图像生成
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

## 待办功能

- [x] 用户登录注册
- [x] 衣物智能管理
- [x] 天气感知
- [x] AI穿搭生成
- [x] 数据持久化
- [ ] 衣物智能识别
- [ ] 更多风格支持
- [ ] 社交分享功能
- [ ] 购物链接推荐

## 自动上传

```bash
# 使用自动上传脚本
./upload.sh "提交信息"

# 或者手动上传
git add .
git commit -m "提交信息"
git push origin master
```

## 许可证

MIT License

## 联系方式

- GitHub: https://github.com/hll110
- 项目地址: https://github.com/hll110/ai-outfit
