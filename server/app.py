import os
import json
import uuid
import hashlib
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import requests
from geopy.geocoders import Nominatim
from PIL import Image
import openai
import jwt
import base64
from io import BytesIO

app = Flask(__name__)
CORS(app)

# 配置
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(32))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///outfit.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

db = SQLAlchemy(app)

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 数据库模型
class User(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    gender = db.Column(db.String(10))  # male, female, other
    style_preference = db.Column(db.Text)  # JSON格式存储风格偏好
    avatar = db.Column(db.String(200))
    bio = db.Column(db.Text)  # 个人简介
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    clothes = db.relationship('ClothingItem', backref='user', lazy=True)
    outfits = db.relationship('Outfit', backref='user', lazy=True)
    shares = db.relationship('Share', backref='user', lazy=True)

class ClothingItem(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50))  # top, bottom, shoes, accessory
    subcategory = db.Column(db.String(50))  # tshirt, jeans, sneakers, etc.
    color = db.Column(db.String(50))
    color_hex = db.Column(db.String(7))  # #FFFFFF
    style = db.Column(db.String(50))
    brand = db.Column(db.String(100))
    season = db.Column(db.String(50))  # spring, summer, autumn, winter
    material = db.Column(db.String(50))  # cotton, polyester, wool, etc.
    pattern = db.Column(db.String(50))  # solid, striped, plaid, floral, etc.
    image_path = db.Column(db.String(200))
    tags = db.Column(db.Text)  # JSON格式存储标签
    favorite = db.Column(db.Boolean, default=False)
    wear_count = db.Column(db.Integer, default=0)  # 穿搭次数
    last_worn = db.Column(db.DateTime)  # 上次穿搭时间
    purchase_price = db.Column(db.Float)  # 购买价格
    purchase_date = db.Column(db.DateTime)  # 购买日期
    shopping_link = db.Column(db.String(500))  # 购物链接
    ai_recognition = db.Column(db.Text)  # AI识别结果JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Outfit(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    weather_temp = db.Column(db.Float)
    weather_desc = db.Column(db.String(100))
    weather_humidity = db.Column(db.Float)
    weather_wind = db.Column(db.Float)
    location = db.Column(db.String(200))
    occasion = db.Column(db.String(100))  # 日常, 工作, 运动, 约会, 正式场合
    style = db.Column(db.String(50))  # 休闲, 正式, 运动, 潮流, 复古, 街头, 简约, 文艺
    items = db.Column(db.Text)  # JSON格式存储搭配的衣物ID
    ai_suggestion = db.Column(db.Text)
    generated_image = db.Column(db.String(200))
    rating = db.Column(db.Integer)  # 用户评分 1-5
    feedback = db.Column(db.Text)  # 用户反馈
    is_public = db.Column(db.Boolean, default=False)  # 是否公开分享
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Share(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    outfit_id = db.Column(db.String(36), db.ForeignKey('outfit.id'), nullable=False)
    platform = db.Column(db.String(50))  # wechat, weibo, qq, copy
    share_url = db.Column(db.String(500))
    share_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Style(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))
    color_palette = db.Column(db.Text)  # JSON格式存储配色方案
    keywords = db.Column(db.Text)  # JSON格式存储关键词
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ShoppingLink(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    item_name = db.Column(db.String(200))
    brand = db.Column(db.String(100))
    category = db.Column(db.String(50))
    color = db.Column(db.String(50))
    style = db.Column(db.String(50))
    price_range = db.Column(db.String(50))  # 价格区间
    platform = db.Column(db.String(50))  # taobao, jd, pinduoduo, etc.
    url = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# 工具函数
def hash_password(password):
    """密码哈希"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, password_hash):
    """验证密码"""
    return hash_password(password) == password_hash

def generate_token(user_id):
    """生成JWT Token"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    """验证JWT Token"""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id']
    except:
        return None

def get_auth_user():
    """获取当前认证用户"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return None
    user_id = verify_token(token)
    if not user_id:
        return None
    return User.query.get(user_id)

def get_location_name(lat, lon):
    """根据经纬度获取位置名称"""
    try:
        geolocator = Nominatim(user_agent="ai-outfit")
        location = geolocator.reverse(f"{lat}, {lon}")
        return location.address if location else "未知位置"
    except:
        return "未知位置"

def get_weather(lat, lon):
    """获取天气信息"""
    try:
        api_key = os.getenv('OPENWEATHER_API_KEY', '')
        if not api_key:
            # 返回模拟数据
            return {
                'temp': 22,
                'description': '晴朗',
                'humidity': 45,
                'wind_speed': 3.5
            }
        
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric&lang=zh_cn"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        return {
            'temp': data['main']['temp'],
            'description': data['weather'][0]['description'],
            'humidity': data['main']['humidity'],
            'wind_speed': data['wind']['speed']
        }
    except Exception as e:
        print(f"获取天气失败: {e}")
        return {
            'temp': 22,
            'description': '晴朗',
            'humidity': 45,
            'wind_speed': 3.5
        }

def recognize_clothing(image_path):
    """AI识别衣物"""
    try:
        # 使用OpenAI Vision API识别衣物
        openai.api_key = os.getenv('OPENAI_API_KEY', '')
        
        if not openai.api_key:
            # 返回模拟识别结果
            return {
                'category': 'top',
                'subcategory': 'T恤',
                'color': '白色',
                'color_hex': '#FFFFFF',
                'style': '休闲',
                'material': '棉',
                'pattern': '纯色',
                'brand': '未知',
                'confidence': 0.85
            }
        
        # 读取图片并转换为base64
        with open(image_path, 'rb') as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        response = openai.ChatCompletion.create(
            model="gpt-4-vision-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "请识别这张衣物图片，返回JSON格式：\n{\n  \"category\": \"top/bottom/shoes/accessory\",\n  \"subcategory\": \"具体类型\",\n  \"color\": \"颜色名称\",\n  \"color_hex\": \"#HEX颜色\",\n  \"style\": \"风格\",\n  \"material\": \"材质\",\n  \"pattern\": \"图案\",\n  \"brand\": \"品牌（如果可见）\",\n  \"confidence\": 0.95\n}"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        
        # 解析AI返回的JSON
        result_text = response.choices[0].message.content
        # 提取JSON部分
        import re
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            return result
        
    except Exception as e:
        print(f"AI识别失败: {e}")
    
    # 返回默认结果
    return {
        'category': 'top',
        'subcategory': '未知',
        'color': '未知',
        'color_hex': '#FFFFFF',
        'style': '休闲',
        'material': '未知',
        'pattern': '未知',
        'brand': '未知',
        'confidence': 0.5
    }

def generate_outfit_suggestion(user, clothes, weather, occasion='日常', style='休闲'):
    """生成穿搭建议"""
    # 根据温度选择衣物厚度
    temp = weather['temp']
    if temp < 10:
        thickness = "厚"
        layers = "多层"
        season = "冬季"
    elif temp < 20:
        thickness = "中等"
        layers = "适中"
        season = "春秋"
    else:
        thickness = "薄"
        layers = "单层"
        season = "夏季"
    
    # 根据天气描述调整
    weather_desc = weather['description']
    weather_note = ""
    if '雨' in weather_desc:
        weather_note = "建议携带雨具，选择防水材质的鞋子"
    elif '雪' in weather_desc:
        weather_note = "注意保暖，选择防滑鞋子"
    elif '风' in weather_desc:
        weather_note = "建议穿防风外套"
    
    # 根据场合调整
    occasion_note = ""
    if occasion == '工作':
        occasion_note = "建议选择正式、得体的服装"
    elif occasion == '运动':
        occasion_note = "建议选择透气、舒适的运动装"
    elif occasion == '约会':
        occasion_note = "建议选择时尚、有品味的服装"
    elif occasion == '正式场合':
        occasion_note = "建议选择正装或礼服"
    
    # 根据风格调整
    style_note = ""
    style_keywords = {
        '休闲': ['舒适', '随意', '日常'],
        '正式': ['得体', '专业', '商务'],
        '运动': ['活力', '动感', '功能性'],
        '潮流': ['时尚', '个性', '前卫'],
        '复古': ['经典', '怀旧', '优雅'],
        '街头': ['个性', '叛逆', '自由'],
        '简约': ['简洁', '干净', '利落'],
        '文艺': ['清新', '自然', '艺术']
    }
    style_note = f"风格关键词：{', '.join(style_keywords.get(style, ['舒适']))}"
    
    # 从用户衣物中选择搭配
    tops = [c for c in clothes if c.category == 'top']
    bottoms = [c for c in clothes if c.category == 'bottom']
    shoes = [c for c in clothes if c.category == 'shoes']
    accessories = [c for c in clothes if c.category == 'accessory']
    
    # 生成建议
    suggestion = f"""
今日穿搭建议：

天气情况：{weather_desc}，温度{temp}°C，湿度{weather['humidity']}%，风速{weather['wind_speed']}m/s
场合：{occasion}
风格：{style}
穿搭原则：{season}款，{thickness}款，{layers}搭配
{weather_note}
{occasion_note}
{style_note}

推荐搭配：
"""
    
    if tops:
        suggestion += f"上衣：{tops[0].subcategory}（{tops[0].color}）\n"
    if bottoms:
        suggestion += f"下装：{bottoms[0].subcategory}（{bottoms[0].color}）\n"
    if shoes:
        suggestion += f"鞋子：{shoes[0].subcategory}（{shoes[0].color}）\n"
    if accessories:
        suggestion += f"配饰：{accessories[0].subcategory}（{accessories[0].color}）\n"
    
    suggestion += "\n搭配小贴士：\n"
    suggestion += "1. 颜色搭配建议选择同色系或对比色\n"
    suggestion += "2. 注意整体风格的协调统一\n"
    suggestion += "3. 根据场合适当调整正式程度\n"
    suggestion += "4. 注意季节和天气的适应性\n"
    suggestion += f"5. {style}风格要点：注重{'舒适' if style == '休闲' else '细节' if style == '正式' else '功能' if style == '运动' else '个性'}\n"
    
    return suggestion

def generate_outfit_image(clothes, weather, occasion='日常', style='休闲'):
    """使用AI生成穿搭效果图"""
    try:
        # 构建提示词
        prompt = f"Generate a stylish outfit photo for {occasion} occasion with {style} style, featuring: "
        
        for item in clothes:
            prompt += f"{item.color} {item.subcategory}, "
        
        prompt += f"weather: {weather['description']}, {weather['temp']}°C. "
        prompt += "Fashion photography, full body shot, studio lighting, high quality, realistic."
        
        # 调用OpenAI DALL-E生成图片
        openai.api_key = os.getenv('OPENAI_API_KEY', '')
        
        if not openai.api_key:
            # 返回模拟图片路径
            return "/static/default_outfit.jpg"
        
        response = openai.Image.create(
            prompt=prompt,
            n=1,
            size="1024x1024"
        )
        
        image_url = response['data'][0]['url']
        
        # 下载图片
        image_response = requests.get(image_url)
        if image_response.status_code == 200:
            filename = f"{uuid.uuid4()}.jpg"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            with open(filepath, 'wb') as f:
                f.write(image_response.content)
            return f"/uploads/{filename}"
        
    except Exception as e:
        print(f"生成图片失败: {e}")
    
    return "/static/default_outfit.jpg"

def get_clothes_by_season(clothes, season):
    """根据季节筛选衣物"""
    season_map = {
        'spring': ['薄外套', '长袖', '牛仔裤', '运动鞋'],
        'summer': ['短袖', '短裤', '凉鞋', '连衣裙'],
        'autumn': ['薄外套', '长袖', '牛仔裤', '运动鞋'],
        'winter': ['羽绒服', '毛衣', '厚裤', '靴子']
    }
    
    season_clothes = []
    for item in clothes:
        if item.season and item.season.lower() == season.lower():
            season_clothes.append(item)
        elif any(keyword in item.subcategory for keyword in season_map.get(season, [])):
            season_clothes.append(item)
    
    return season_clothes if season_clothes else clothes

def get_shopping_links(item_category, item_color, item_style, item_brand=None):
    """获取购物链接推荐"""
    # 这里可以集成真实的购物API
    # 目前返回模拟数据
    links = [
        {
            'platform': '淘宝',
            'url': f'https://s.taobao.com/search?q={item_category}+{item_color}+{item_style}',
            'price': '99-299',
            'image': '/static/default_product.jpg'
        },
        {
            'platform': '京东',
            'url': f'https://search.jd.com/Search?keyword={item_category}+{item_color}+{item_style}',
            'price': '129-399',
            'image': '/static/default_product.jpg'
        },
        {
            'platform': '拼多多',
            'url': f'https://mobile.yangkeduo.com/search_result.html?search_key={item_category}+{item_color}+{item_style}',
            'price': '59-199',
            'image': '/static/default_product.jpg'
        }
    ]
    
    return links

def generate_share_content(outfit, user):
    """生成分享内容"""
    share_content = {
        'title': f"AI穿搭推荐 - {outfit.occasion}场合{outfit.style}风格",
        'description': f"温度{outfit.weather_temp}°C，{outfit.weather_desc}，AI为我推荐了这套穿搭！",
        'image': outfit.generated_image,
        'url': f"https://ai-outfit.com/share/{outfit.id}",
        'hashtags': ['#AI穿搭', f'#{outfit.occasion}', f'#{outfit.style}', '#智能穿搭']
    }
    return share_content

# API路由

# 用户认证
@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.json
    
    # 检查用户名和邮箱是否已存在
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '邮箱已存在'}), 400
    
    # 创建用户
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=hash_password(data['password']),
        gender=data.get('gender'),
        style_preference=json.dumps(data.get('style_preference', ['休闲']))
    )
    
    db.session.add(user)
    db.session.commit()
    
    # 生成Token
    token = generate_token(user.id)
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'token': token
    })

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.json
    
    user = User.query.filter_by(username=data['username']).first()
    if not user or not verify_password(data['password'], user.password_hash):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    # 生成Token
    token = generate_token(user.id)
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'gender': user.gender,
        'style_preference': json.loads(user.style_preference) if user.style_preference else ['休闲'],
        'token': token
    })

@app.route('/api/auth/profile', methods=['GET'])
def get_profile():
    """获取用户资料"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'gender': user.gender,
        'style_preference': json.loads(user.style_preference) if user.style_preference else ['休闲'],
        'avatar': user.avatar,
        'bio': user.bio,
        'clothes_count': len(user.clothes),
        'outfits_count': len(user.outfits),
        'created_at': user.created_at.isoformat()
    })

@app.route('/api/auth/profile', methods=['PUT'])
def update_profile():
    """更新用户资料"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    data = request.json
    
    if 'gender' in data:
        user.gender = data['gender']
    if 'style_preference' in data:
        user.style_preference = json.dumps(data['style_preference'])
    if 'avatar' in data:
        user.avatar = data['avatar']
    if 'bio' in data:
        user.bio = data['bio']
    
    db.session.commit()
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'gender': user.gender,
        'style_preference': json.loads(user.style_preference) if user.style_preference else ['休闲'],
        'avatar': user.avatar,
        'bio': user.bio
    })

# 衣物管理
@app.route('/api/clothes', methods=['POST'])
def upload_clothes():
    """上传衣物图片"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': '没有文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    # 生成唯一文件名
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    # 保存文件
    file.save(filepath)
    
    # AI识别衣物
    recognition_result = recognize_clothing(filepath)
    
    # 从表单获取数据，如果没有则使用AI识别结果
    category = request.form.get('category') or recognition_result.get('category')
    subcategory = request.form.get('subcategory') or recognition_result.get('subcategory')
    color = request.form.get('color') or recognition_result.get('color')
    color_hex = request.form.get('color_hex') or recognition_result.get('color_hex')
    style = request.form.get('style') or recognition_result.get('style')
    brand = request.form.get('brand') or recognition_result.get('brand')
    season = request.form.get('season')
    material = request.form.get('material') or recognition_result.get('material')
    pattern = request.form.get('pattern') or recognition_result.get('pattern')
    tags = request.form.get('tags', '[]')
    purchase_price = request.form.get('purchase_price')
    purchase_date = request.form.get('purchase_date')
    shopping_link = request.form.get('shopping_link')
    
    # 创建衣物记录
    item = ClothingItem(
        user_id=user.id,
        category=category,
        subcategory=subcategory,
        color=color,
        color_hex=color_hex,
        style=style,
        brand=brand,
        season=season,
        material=material,
        pattern=pattern,
        tags=tags,
        image_path=f"/uploads/{filename}",
        purchase_price=float(purchase_price) if purchase_price else None,
        purchase_date=datetime.strptime(purchase_date, '%Y-%m-%d') if purchase_date else None,
        shopping_link=shopping_link,
        ai_recognition=json.dumps(recognition_result)
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({
        'id': item.id,
        'category': item.category,
        'subcategory': item.subcategory,
        'color': item.color,
        'color_hex': item.color_hex,
        'style': item.style,
        'brand': item.brand,
        'season': item.season,
        'material': item.material,
        'pattern': item.pattern,
        'image_path': item.image_path,
        'ai_recognition': recognition_result
    })

@app.route('/api/clothes', methods=['GET'])
def get_clothes():
    """获取用户的所有衣物"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    category = request.args.get('category')
    season = request.args.get('season')
    style = request.args.get('style')
    favorite = request.args.get('favorite')
    
    query = ClothingItem.query.filter_by(user_id=user.id)
    
    if category:
        query = query.filter_by(category=category)
    if season:
        query = query.filter_by(season=season)
    if style:
        query = query.filter_by(style=style)
    if favorite:
        query = query.filter_by(favorite=True)
    
    clothes = query.all()
    
    result = []
    for item in clothes:
        result.append({
            'id': item.id,
            'category': item.category,
            'subcategory': item.subcategory,
            'color': item.color,
            'color_hex': item.color_hex,
            'style': item.style,
            'brand': item.brand,
            'season': item.season,
            'material': item.material,
            'pattern': item.pattern,
            'image_path': item.image_path,
            'tags': json.loads(item.tags) if item.tags else [],
            'favorite': item.favorite,
            'wear_count': item.wear_count,
            'last_worn': item.last_worn.isoformat() if item.last_worn else None,
            'purchase_price': item.purchase_price,
            'purchase_date': item.purchase_date.isoformat() if item.purchase_date else None,
            'shopping_link': item.shopping_link,
            'created_at': item.created_at.isoformat()
        })
    
    return jsonify(result)

@app.route('/api/clothes/<item_id>', methods=['PUT'])
def update_clothes(item_id):
    """更新衣物信息"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    item = ClothingItem.query.get(item_id)
    if not item or item.user_id != user.id:
        return jsonify({'error': '衣物不存在'}), 404
    
    data = request.json
    
    if 'category' in data:
        item.category = data['category']
    if 'subcategory' in data:
        item.subcategory = data['subcategory']
    if 'color' in data:
        item.color = data['color']
    if 'color_hex' in data:
        item.color_hex = data['color_hex']
    if 'style' in data:
        item.style = data['style']
    if 'brand' in data:
        item.brand = data['brand']
    if 'season' in data:
        item.season = data['season']
    if 'material' in data:
        item.material = data['material']
    if 'pattern' in data:
        item.pattern = data['pattern']
    if 'tags' in data:
        item.tags = json.dumps(data['tags'])
    if 'favorite' in data:
        item.favorite = data['favorite']
    if 'wear_count' in data:
        item.wear_count = data['wear_count']
    if 'last_worn' in data:
        item.last_worn = datetime.strptime(data['last_worn'], '%Y-%m-%d')
    if 'purchase_price' in data:
        item.purchase_price = data['purchase_price']
    if 'purchase_date' in data:
        item.purchase_date = datetime.strptime(data['purchase_date'], '%Y-%m-%d')
    if 'shopping_link' in data:
        item.shopping_link = data['shopping_link']
    
    db.session.commit()
    
    return jsonify({
        'id': item.id,
        'category': item.category,
        'subcategory': item.subcategory,
        'color': item.color,
        'color_hex': item.color_hex,
        'style': item.style,
        'brand': item.brand,
        'season': item.season,
        'favorite': item.favorite
    })

@app.route('/api/clothes/<item_id>', methods=['DELETE'])
def delete_clothes(item_id):
    """删除衣物"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    item = ClothingItem.query.get(item_id)
    if not item or item.user_id != user.id:
        return jsonify({'error': '衣物不存在'}), 404
    
    # 删除图片文件
    if item.image_path and item.image_path.startswith('/uploads/'):
        filename = item.image_path.replace('/uploads/', '')
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    db.session.delete(item)
    db.session.commit()
    
    return jsonify({'message': '删除成功'})

# 穿搭生成
@app.route('/api/generate_outfit', methods=['POST'])
def generate_outfit():
    """生成穿搭建议"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    data = request.json
    lat = data.get('lat', 39.9042)
    lon = data.get('lon', 116.4074)
    occasion = data.get('occasion', '日常')
    style = data.get('style', '休闲')
    
    # 获取用户衣物
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    if not clothes:
        return jsonify({'error': '请先添加衣物'}), 400
    
    # 获取天气
    weather = get_weather(lat, lon)
    location_name = get_location_name(lat, lon)
    
    # 根据季节筛选衣物
    season = 'spring'  # 默认春季
    if weather['temp'] < 10:
        season = 'winter'
    elif weather['temp'] < 20:
        season = 'spring'
    else:
        season = 'summer'
    
    season_clothes = get_clothes_by_season(clothes, season)
    
    # 生成穿搭建议
    suggestion = generate_outfit_suggestion(user, season_clothes, weather, occasion, style)
    
    # 选择搭配的衣物
    selected_clothes = []
    categories = ['top', 'bottom', 'shoes', 'accessory']
    for category in categories:
        category_clothes = [c for c in season_clothes if c.category == category]
        if category_clothes:
            selected_clothes.append(category_clothes[0])
    
    # 生成效果图
    generated_image = generate_outfit_image(selected_clothes, weather, occasion, style)
    
    # 保存搭配记录
    outfit = Outfit(
        user_id=user.id,
        weather_temp=weather['temp'],
        weather_desc=weather['description'],
        weather_humidity=weather['humidity'],
        weather_wind=weather['wind_speed'],
        location=location_name,
        occasion=occasion,
        style=style,
        items=json.dumps([c.id for c in selected_clothes]),
        ai_suggestion=suggestion,
        generated_image=generated_image
    )
    
    db.session.add(outfit)
    db.session.commit()
    
    # 更新衣物穿搭次数
    for item in selected_clothes:
        item.wear_count += 1
        item.last_worn = datetime.utcnow()
    db.session.commit()
    
    # 获取购物链接推荐
    shopping_links = []
    for item in selected_clothes:
        links = get_shopping_links(item.category, item.color, item.style, item.brand)
        shopping_links.append({
            'item_id': item.id,
            'item_name': item.subcategory,
            'links': links
        })
    
    return jsonify({
        'id': outfit.id,
        'weather': weather,
        'location': location_name,
        'occasion': occasion,
        'style': style,
        'suggestion': suggestion,
        'generated_image': generated_image,
        'selected_items': [{
            'id': c.id,
            'category': c.category,
            'subcategory': c.subcategory,
            'color': c.color,
            'color_hex': c.color_hex,
            'brand': c.brand,
            'style': c.style,
            'image_path': c.image_path
        } for c in selected_clothes],
        'shopping_links': shopping_links
    })

@app.route('/api/outfits', methods=['GET'])
def get_outfits():
    """获取用户的穿搭历史"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    limit = request.args.get('limit', 20)
    offset = request.args.get('offset', 0)
    
    outfits = Outfit.query.filter_by(user_id=user.id)\
        .order_by(Outfit.created_at.desc())\
        .offset(offset)\
        .limit(limit)\
        .all()
    
    result = []
    for outfit in outfits:
        # 获取搭配的衣物信息
        item_ids = json.loads(outfit.items) if outfit.items else []
        items = []
        for item_id in item_ids:
            item = ClothingItem.query.get(item_id)
            if item:
                items.append({
                    'id': item.id,
                    'category': item.category,
                    'subcategory': item.subcategory,
                    'color': item.color,
                    'image_path': item.image_path
                })
        
        result.append({
            'id': outfit.id,
            'weather_temp': outfit.weather_temp,
            'weather_desc': outfit.weather_desc,
            'location': outfit.location,
            'occasion': outfit.occasion,
            'style': outfit.style,
            'generated_image': outfit.generated_image,
            'rating': outfit.rating,
            'is_public': outfit.is_public,
            'items': items,
            'created_at': outfit.created_at.isoformat()
        })
    
    return jsonify(result)

@app.route('/api/outfits/<outfit_id>/rate', methods=['POST'])
def rate_outfit(outfit_id):
    """为穿搭评分"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    outfit = Outfit.query.get(outfit_id)
    if not outfit or outfit.user_id != user.id:
        return jsonify({'error': '穿搭记录不存在'}), 404
    
    data = request.json
    rating = data.get('rating')
    feedback = data.get('feedback')
    
    if rating and 1 <= rating <= 5:
        outfit.rating = rating
    if feedback:
        outfit.feedback = feedback
    
    db.session.commit()
    
    return jsonify({
        'id': outfit.id,
        'rating': outfit.rating,
        'feedback': outfit.feedback
    })

@app.route('/api/outfits/<outfit_id>/share', methods=['POST'])
def share_outfit(outfit_id):
    """分享穿搭"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    outfit = Outfit.query.get(outfit_id)
    if not outfit or outfit.user_id != user.id:
        return jsonify({'error': '穿搭记录不存在'}), 404
    
    data = request.json
    platform = data.get('platform', 'copy')
    
    # 设置为公开分享
    outfit.is_public = True
    
    # 生成分享内容
    share_content = generate_share_content(outfit, user)
    
    # 记录分享
    share = Share(
        user_id=user.id,
        outfit_id=outfit.id,
        platform=platform,
        share_url=share_content['url']
    )
    
    db.session.add(share)
    db.session.commit()
    
    return jsonify({
        'share_content': share_content,
        'share_id': share.id
    })

# 购物链接
@app.route('/api/shopping-links', methods=['GET'])
def get_shopping_links_api():
    """获取购物链接推荐"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    category = request.args.get('category')
    color = request.args.get('color')
    style = request.args.get('style')
    brand = request.args.get('brand')
    
    links = get_shopping_links(category, color, style, brand)
    
    return jsonify(links)

# 风格管理
@app.route('/api/styles', methods=['GET'])
def get_styles():
    """获取所有风格"""
    styles = Style.query.all()
    
    result = []
    for style in styles:
        result.append({
            'id': style.id,
            'name': style.name,
            'description': style.description,
            'icon': style.icon,
            'color_palette': json.loads(style.color_palette) if style.color_palette else [],
            'keywords': json.loads(style.keywords) if style.keywords else []
        })
    
    return jsonify(result)

@app.route('/api/styles', methods=['POST'])
def create_style():
    """创建新风格"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    data = request.json
    
    # 检查风格是否已存在
    if Style.query.filter_by(name=data['name']).first():
        return jsonify({'error': '风格已存在'}), 400
    
    style = Style(
        name=data['name'],
        description=data.get('description'),
        icon=data.get('icon', '🎨'),
        color_palette=json.dumps(data.get('color_palette', [])),
        keywords=json.dumps(data.get('keywords', []))
    )
    
    db.session.add(style)
    db.session.commit()
    
    return jsonify({
        'id': style.id,
        'name': style.name,
        'description': style.description
    })

# 天气API
@app.route('/api/weather', methods=['GET'])
def get_weather_api():
    """获取天气信息"""
    lat = request.args.get('lat', 39.9042)
    lon = request.args.get('lon', 116.4074)
    
    weather = get_weather(lat, lon)
    location_name = get_location_name(lat, lon)
    
    return jsonify({
        'weather': weather,
        'location': location_name
    })

# 统计API
@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取用户统计信息"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    # 衣物统计
    clothes_stats = {}
    categories = ['top', 'bottom', 'shoes', 'accessory']
    for category in categories:
        count = ClothingItem.query.filter_by(user_id=user.id, category=category).count()
        clothes_stats[category] = count
    
    # 风格统计
    style_stats = {}
    styles = ['休闲', '正式', '运动', '潮流', '复古', '街头', '简约', '文艺']
    for style in styles:
        count = ClothingItem.query.filter_by(user_id=user.id, style=style).count()
        if count > 0:
            style_stats[style] = count
    
    # 穿搭统计
    outfits_count = Outfit.query.filter_by(user_id=user.id).count()
    
    # 平均评分
    avg_rating = db.session.query(db.func.avg(Outfit.rating))\
        .filter(Outfit.user_id == user.id, Outfit.rating.isnot(None))\
        .scalar()
    
    # 最近7天穿搭
    from datetime import datetime, timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_outfits = Outfit.query.filter(
        Outfit.user_id == user.id,
        Outfit.created_at >= week_ago
    ).count()
    
    # 总消费
    total_spent = db.session.query(db.func.sum(ClothingItem.purchase_price))\
        .filter(ClothingItem.user_id == user.id, ClothingItem.purchase_price.isnot(None))\
        .scalar()
    
    return jsonify({
        'clothes_stats': clothes_stats,
        'style_stats': style_stats,
        'outfits_count': outfits_count,
        'avg_rating': round(avg_rating, 1) if avg_rating else 0,
        'recent_outfits': recent_outfits,
        'favorite_clothes': ClothingItem.query.filter_by(user_id=user.id, favorite=True).count(),
        'total_spent': round(total_spent, 2) if total_spent else 0
    })

# 文件服务
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """提供上传的文件"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/static/<filename>')
def static_file(filename):
    """提供静态文件"""
    return send_from_directory('static', filename)

# 初始化数据库
with app.app_context():
    db.create_all()
    
    # 初始化默认风格
    default_styles = [
        {
            'name': '休闲',
            'description': '舒适随意的日常穿搭',
            'icon': '👕',
            'color_palette': ['#FFFFFF', '#000000', '#808080', '#FF0000', '#0000FF'],
            'keywords': ['舒适', '随意', '日常', '轻松']
        },
        {
            'name': '正式',
            'description': '专业得体的商务穿搭',
            'icon': '👔',
            'color_palette': ['#000000', '#FFFFFF', '#000080', '#808080', '#C0C0C0'],
            'keywords': ['专业', '得体', '商务', '正式']
        },
        {
            'name': '运动',
            'description': '活力动感的运动穿搭',
            'icon': '👟',
            'color_palette': ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#FF00FF'],
            'keywords': ['活力', '动感', '运动', '功能']
        },
        {
            'name': '潮流',
            'description': '时尚个性的潮流穿搭',
            'icon': '🕶️',
            'color_palette': ['#000000', '#FFFFFF', '#FF0000', '#00FF00', '#0000FF'],
            'keywords': ['时尚', '个性', '潮流', '前卫']
        },
        {
            'name': '复古',
            'description': '经典怀旧的复古穿搭',
            'icon': '🎩',
            'color_palette': ['#8B4513', '#D2691E', '#F5DEB3', '#DEB887', '#D2B48C'],
            'keywords': ['经典', '怀旧', '复古', '优雅']
        },
        {
            'name': '街头',
            'description': '个性自由的街头穿搭',
            'icon': '🧢',
            'color_palette': ['#000000', '#FFFFFF', '#FF0000', '#FFFF00', '#00FF00'],
            'keywords': ['个性', '自由', '街头', '叛逆']
        },
        {
            'name': '简约',
            'description': '简洁干净的简约穿搭',
            'icon': '✨',
            'color_palette': ['#FFFFFF', '#000000', '#808080', '#C0C0C0', '#F5F5F5'],
            'keywords': ['简洁', '干净', '简约', '利落']
        },
        {
            'name': '文艺',
            'description': '清新自然的文艺穿搭',
            'icon': '📚',
            'color_palette': ['#F5F5DC', '#DEB887', '#D2B48C', '#BC8F8F', '#F4A460'],
            'keywords': ['清新', '自然', '文艺', '艺术']
        }
    ]
    
    for style_data in default_styles:
        if not Style.query.filter_by(name=style_data['name']).first():
            style = Style(
                name=style_data['name'],
                description=style_data['description'],
                icon=style_data['icon'],
                color_palette=json.dumps(style_data['color_palette']),
                keywords=json.dumps(style_data['keywords'])
            )
            db.session.add(style)
    
    db.session.commit()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9091, debug=True)
