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
    style_preference = db.Column(db.String(100))  # 休闲, 正式, 运动, 潮流
    avatar = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    clothes = db.relationship('ClothingItem', backref='user', lazy=True)
    outfits = db.relationship('Outfit', backref='user', lazy=True)

class ClothingItem(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50))  # top, bottom, shoes, accessory
    subcategory = db.Column(db.String(50))  # tshirt, jeans, sneakers, etc.
    color = db.Column(db.String(50))
    style = db.Column(db.String(50))
    brand = db.Column(db.String(100))
    season = db.Column(db.String(50))  # spring, summer, autumn, winter
    image_path = db.Column(db.String(200))
    tags = db.Column(db.Text)  # JSON格式存储标签
    favorite = db.Column(db.Boolean, default=False)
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
    items = db.Column(db.Text)  # JSON格式存储搭配的衣物ID
    ai_suggestion = db.Column(db.Text)
    generated_image = db.Column(db.String(200))
    rating = db.Column(db.Integer)  # 用户评分 1-5
    feedback = db.Column(db.Text)  # 用户反馈
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StylePreference(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    style_name = db.Column(db.String(50))  # 休闲, 正式, 运动, 潮流
    color_preference = db.Column(db.Text)  # JSON格式存储颜色偏好
    brand_preference = db.Column(db.Text)  # JSON格式存储品牌偏好
    occasion_preference = db.Column(db.Text)  # JSON格式存储场合偏好
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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

def generate_outfit_suggestion(user, clothes, weather, occasion='日常'):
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
穿搭原则：{season}款，{thickness}款，{layers}搭配
{weather_note}
{occasion_note}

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
    
    return suggestion

def generate_outfit_image(clothes, weather, occasion='日常'):
    """使用AI生成穿搭效果图"""
    try:
        # 构建提示词
        prompt = f"Generate a stylish outfit photo for {occasion} occasion with: "
        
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
        style_preference=data.get('style_preference', '休闲')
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
        'style_preference': user.style_preference,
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
        'style_preference': user.style_preference,
        'avatar': user.avatar,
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
        user.style_preference = data['style_preference']
    if 'avatar' in data:
        user.avatar = data['avatar']
    
    db.session.commit()
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'gender': user.gender,
        'style_preference': user.style_preference,
        'avatar': user.avatar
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
    
    category = request.form.get('category')
    subcategory = request.form.get('subcategory')
    color = request.form.get('color')
    style = request.form.get('style')
    brand = request.form.get('brand')
    season = request.form.get('season')
    tags = request.form.get('tags', '[]')
    
    # 生成唯一文件名
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    # 保存文件
    file.save(filepath)
    
    # 创建衣物记录
    item = ClothingItem(
        user_id=user.id,
        category=category,
        subcategory=subcategory,
        color=color,
        style=style,
        brand=brand,
        season=season,
        tags=tags,
        image_path=f"/uploads/{filename}"
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({
        'id': item.id,
        'category': item.category,
        'subcategory': item.subcategory,
        'color': item.color,
        'brand': item.brand,
        'season': item.season,
        'image_path': item.image_path
    })

@app.route('/api/clothes', methods=['GET'])
def get_clothes():
    """获取用户的所有衣物"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    category = request.args.get('category')
    season = request.args.get('season')
    favorite = request.args.get('favorite')
    
    query = ClothingItem.query.filter_by(user_id=user.id)
    
    if category:
        query = query.filter_by(category=category)
    if season:
        query = query.filter_by(season=season)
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
            'style': item.style,
            'brand': item.brand,
            'season': item.season,
            'image_path': item.image_path,
            'tags': json.loads(item.tags) if item.tags else [],
            'favorite': item.favorite,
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
    if 'style' in data:
        item.style = data['style']
    if 'brand' in data:
        item.brand = data['brand']
    if 'season' in data:
        item.season = data['season']
    if 'tags' in data:
        item.tags = json.dumps(data['tags'])
    if 'favorite' in data:
        item.favorite = data['favorite']
    
    db.session.commit()
    
    return jsonify({
        'id': item.id,
        'category': item.category,
        'subcategory': item.subcategory,
        'color': item.color,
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
    suggestion = generate_outfit_suggestion(user, season_clothes, weather, occasion)
    
    # 选择搭配的衣物
    selected_clothes = []
    categories = ['top', 'bottom', 'shoes', 'accessory']
    for category in categories:
        category_clothes = [c for c in season_clothes if c.category == category]
        if category_clothes:
            selected_clothes.append(category_clothes[0])
    
    # 生成效果图
    generated_image = generate_outfit_image(selected_clothes, weather, occasion)
    
    # 保存搭配记录
    outfit = Outfit(
        user_id=user.id,
        weather_temp=weather['temp'],
        weather_desc=weather['description'],
        weather_humidity=weather['humidity'],
        weather_wind=weather['wind_speed'],
        location=location_name,
        occasion=occasion,
        items=json.dumps([c.id for c in selected_clothes]),
        ai_suggestion=suggestion,
        generated_image=generated_image
    )
    
    db.session.add(outfit)
    db.session.commit()
    
    return jsonify({
        'id': outfit.id,
        'weather': weather,
        'location': location_name,
        'occasion': occasion,
        'suggestion': suggestion,
        'generated_image': generated_image,
        'selected_items': [{
            'id': c.id,
            'category': c.category,
            'subcategory': c.subcategory,
            'color': c.color,
            'brand': c.brand,
            'image_path': c.image_path
        } for c in selected_clothes]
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
            'generated_image': outfit.generated_image,
            'rating': outfit.rating,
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
    
    return jsonify({
        'clothes_stats': clothes_stats,
        'outfits_count': outfits_count,
        'avg_rating': round(avg_rating, 1) if avg_rating else 0,
        'recent_outfits': recent_outfits,
        'favorite_clothes': ClothingItem.query.filter_by(user_id=user.id, favorite=True).count()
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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9091, debug=True)
