"""
AI穿搭助手 - 增强版后端应用
"""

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

# 导入服务模块
from services.weather_service import weather_service
from services.outfit_service import outfit_service
from services.analytics_service import analytics_service
from services.backup_service import backup_service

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
    recognition_result = outfit_service.recognize_clothing(filepath)
    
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
    search = request.args.get('search')
    
    query = ClothingItem.query.filter_by(user_id=user.id)
    
    if category:
        query = query.filter_by(category=category)
    if season:
        query = query.filter_by(season=season)
    if style:
        query = query.filter_by(style=style)
    if favorite:
        query = query.filter_by(favorite=True)
    if search:
        query = query.filter(
            (ClothingItem.subcategory.contains(search)) |
            (ClothingItem.color.contains(search)) |
            (ClothingItem.brand.contains(search))
        )
    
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
    count = data.get('count', 1)  # 生成搭配数量
    
    # 获取用户衣物
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    if not clothes:
        return jsonify({'error': '请先添加衣物'}), 400
    
    # 获取天气
    weather = weather_service.get_weather_for_outfit(lat, lon)
    location_name = get_location_name(lat, lon)
    
    # 生成穿搭方案
    if count == 1:
        outfit = outfit_service.generate_outfit(user, clothes, weather, occasion, style)
        if not outfit:
            return jsonify({'error': '无法生成穿搭方案'}), 400
        
        # 保存搭配记录
        outfit_record = Outfit(
            user_id=user.id,
            weather_temp=weather['temp'],
            weather_desc=weather['description'],
            weather_humidity=weather['humidity'],
            weather_wind=weather['wind_speed'],
            location=location_name,
            occasion=occasion,
            style=style,
            items=json.dumps([item['id'] for item in outfit['items']]),
            ai_suggestion=outfit['ai_suggestion'],
            generated_image=outfit['generated_image']
        )
        
        db.session.add(outfit_record)
        db.session.commit()
        
        # 更新衣物穿搭次数
        for item_data in outfit['items']:
            item = ClothingItem.query.get(item_data['id'])
            if item:
                item.wear_count += 1
                item.last_worn = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'id': outfit_record.id,
            'weather': weather,
            'location': location_name,
            'occasion': occasion,
            'style': style,
            'suggestion': outfit['ai_suggestion'],
            'generated_image': outfit['generated_image'],
            'selected_items': outfit['items'],
            'shopping_links': outfit['shopping_links']
        })
    else:
        # 生成多个搭配方案
        outfits = outfit_service.generate_multiple_outfits(user, clothes, weather, occasion, style, count)
        
        if not outfits:
            return jsonify({'error': '无法生成穿搭方案'}), 400
        
        # 保存搭配记录
        saved_outfits = []
        for outfit in outfits:
            outfit_record = Outfit(
                user_id=user.id,
                weather_temp=weather['temp'],
                weather_desc=weather['description'],
                weather_humidity=weather['humidity'],
                weather_wind=weather['wind_speed'],
                location=location_name,
                occasion=occasion,
                style=outfit.get('style_variation', style),
                items=json.dumps([item['id'] for item in outfit['items']]),
                ai_suggestion=outfit['ai_suggestion'],
                generated_image=outfit['generated_image']
            )
            
            db.session.add(outfit_record)
            saved_outfits.append({
                'id': outfit_record.id,
                'style': outfit.get('style_variation', style),
                'items': outfit['items'],
                'ai_suggestion': outfit['ai_suggestion'],
                'generated_image': outfit['generated_image'],
                'shopping_links': outfit['shopping_links']
            })
        
        db.session.commit()
        
        # 更新衣物穿搭次数
        for outfit in outfits:
            for item_data in outfit['items']:
                item = ClothingItem.query.get(item_data['id'])
                if item:
                    item.wear_count += 1
                    item.last_worn = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'weather': weather,
            'location': location_name,
            'occasion': occasion,
            'outfits': saved_outfits
        })

@app.route('/api/outfits', methods=['GET'])
def get_outfits():
    """获取用户的穿搭历史"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    limit = request.args.get('limit', 20)
    offset = request.args.get('offset', 0)
    occasion = request.args.get('occasion')
    style = request.args.get('style')
    
    query = Outfit.query.filter_by(user_id=user.id)
    
    if occasion:
        query = query.filter_by(occasion=occasion)
    if style:
        query = query.filter_by(style=style)
    
    outfits = query.order_by(Outfit.created_at.desc())\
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
    share_content = {
        'title': f"AI穿搭推荐 - {outfit.occasion}场合{outfit.style}风格",
        'description': f"温度{outfit.weather_temp}°C，{outfit.weather_desc}，AI为我推荐了这套穿搭！",
        'image': outfit.generated_image,
        'url': f"https://ai-outfit.com/share/{outfit.id}",
        'hashtags': ['#AI穿搭', f'#{outfit.occasion}', f'#{outfit.style}', '#智能穿搭']
    }
    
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

# 天气API
@app.route('/api/weather', methods=['GET'])
def get_weather_api():
    """获取天气信息"""
    lat = request.args.get('lat', 39.9042)
    lon = request.args.get('lon', 116.4074)
    
    weather = weather_service.get_weather_for_outfit(lat, lon)
    location_name = get_location_name(lat, lon)
    
    return jsonify({
        'weather': weather,
        'location': location_name
    })

@app.route('/api/weather/forecast', methods=['GET'])
def get_weather_forecast():
    """获取天气预报"""
    lat = request.args.get('lat', 39.9042)
    lon = request.args.get('lon', 116.4074)
    days = request.args.get('days', 5)
    
    forecast = weather_service.get_forecast(lat, lon, days)
    
    return jsonify({
        'forecast': forecast
    })

# 统计分析API
@app.route('/api/analytics/clothes', methods=['GET'])
def get_clothing_analytics():
    """获取衣物统计分析"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    stats = analytics_service.get_clothing_stats(user.id, clothes)
    
    return jsonify(stats)

@app.route('/api/analytics/outfits', methods=['GET'])
def get_outfit_analytics():
    """获取穿搭统计分析"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    outfits = Outfit.query.filter_by(user_id=user.id).all()
    stats = analytics_service.get_outfit_stats(user.id, outfits)
    
    return jsonify(stats)

@app.route('/api/analytics/consumption', methods=['GET'])
def get_consumption_analytics():
    """获取消费分析"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    analysis = analytics_service.get_consumption_analysis(user.id, clothes)
    
    return jsonify(analysis)

@app.route('/api/analytics/recommendations', methods=['GET'])
def get_style_recommendations():
    """获取风格推荐"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    outfits = Outfit.query.filter_by(user_id=user.id).all()
    
    recommendations = analytics_service.get_style_recommendations(user.id, clothes, outfits)
    
    return jsonify(recommendations)

# 备份API
@app.route('/api/backup/create', methods=['POST'])
def create_backup():
    """创建备份"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    result = backup_service.create_backup(user.id)
    
    return jsonify(result)

@app.route('/api/backup/list', methods=['GET'])
def list_backups():
    """获取备份列表"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    backups = backup_service.list_backups()
    stats = backup_service.get_backup_stats()
    
    return jsonify({
        'backups': backups,
        'stats': stats
    })

@app.route('/api/backup/restore', methods=['POST'])
def restore_backup():
    """恢复备份"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    data = request.json
    backup_file = data.get('backup_file')
    
    if not backup_file:
        return jsonify({'error': '请选择备份文件'}), 400
    
    result = backup_service.restore_backup(backup_file, user.id)
    
    return jsonify(result)

@app.route('/api/backup/export', methods=['POST'])
def export_user_data():
    """导出用户数据"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    clothes = ClothingItem.query.filter_by(user_id=user.id).all()
    outfits = Outfit.query.filter_by(user_id=user.id).all()
    
    user_data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'gender': user.gender,
        'style_preference': json.loads(user.style_preference) if user.style_preference else ['休闲'],
        'avatar': user.avatar,
        'bio': user.bio,
        'created_at': user.created_at.isoformat()
    }
    
    result = backup_service.export_user_data(user.id, user_data, clothes, outfits)
    
    return jsonify(result)

@app.route('/api/backup/import', methods=['POST'])
def import_user_data():
    """导入用户数据"""
    user = get_auth_user()
    if not user:
        return jsonify({'error': '未认证'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': '请选择导入文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '请选择导入文件'}), 400
    
    # 保存上传的文件
    filename = f"import_{uuid.uuid4()}.zip"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    result = backup_service.import_user_data(filepath, user.id)
    
    # 删除临时文件
    if os.path.exists(filepath):
        os.remove(filepath)
    
    return jsonify(result)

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
