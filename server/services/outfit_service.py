"""
AI穿搭服务模块
提供智能穿搭推荐、图像生成等功能
"""

import os
import json
import uuid
from datetime import datetime
import openai
import requests
import base64
from PIL import Image
import random

class OutfitService:
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY', '')
        openai.api_key = self.openai_api_key
        
    def generate_outfit(self, user, clothes, weather, occasion='日常', style='休闲'):
        """生成穿搭方案"""
        try:
            # 筛选合适的衣物
            suitable_clothes = self._filter_suitable_clothes(clothes, weather, occasion, style)
            
            if not suitable_clothes:
                return None
            
            # 生成穿搭方案
            outfit_plan = self._create_outfit_plan(suitable_clothes, weather, occasion, style)
            
            # 生成AI建议
            ai_suggestion = self._generate_ai_suggestion(outfit_plan, weather, occasion, style)
            
            # 生成效果图
            generated_image = self._generate_outfit_image(outfit_plan, weather, occasion, style)
            
            # 生成购物链接
            shopping_links = self._generate_shopping_links(outfit_plan)
            
            return {
                'id': str(uuid.uuid4()),
                'items': outfit_plan,
                'ai_suggestion': ai_suggestion,
                'generated_image': generated_image,
                'shopping_links': shopping_links,
                'weather': weather,
                'occasion': occasion,
                'style': style,
                'created_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            print(f"生成穿搭失败: {e}")
            return None
    
    def generate_multiple_outfits(self, user, clothes, weather, occasion='日常', style='休闲', count=3):
        """生成多个穿搭方案"""
        outfits = []
        
        # 生成不同风格的搭配
        styles = [style] + self._get_related_styles(style)
        
        for i in range(min(count, len(styles))):
            current_style = styles[i]
            outfit = self.generate_outfit(user, clothes, weather, occasion, current_style)
            if outfit:
                outfit['style_variation'] = current_style
                outfits.append(outfit)
        
        return outfits
    
    def _filter_suitable_clothes(self, clothes, weather, occasion, style):
        """筛选合适的衣物"""
        temp = weather.get('temp', 22)
        season = weather.get('season', 'spring')
        
        suitable = []
        
        for item in clothes:
            # 季节筛选
            if item.season and item.season.lower() != season:
                continue
            
            # 场合筛选
            if occasion == '工作' and item.style not in ['正式', '简约']:
                continue
            elif occasion == '运动' and item.style not in ['运动', '休闲']:
                continue
            elif occasion == '约会' and item.style not in ['潮流', '文艺', '休闲']:
                continue
            elif occasion == '正式场合' and item.style not in ['正式', '简约']:
                continue
            
            # 温度筛选
            if temp < 10:
                if item.category == 'top' and '短袖' in item.subcategory:
                    continue
                if item.category == 'bottom' and '短裤' in item.subcategory:
                    continue
            elif temp > 25:
                if item.category == 'top' and ('羽绒服' in item.subcategory or '厚外套' in item.subcategory):
                    continue
            
            suitable.append(item)
        
        return suitable
    
    def _create_outfit_plan(self, clothes, weather, occasion, style):
        """创建穿搭方案"""
        # 按类别分组
        tops = [c for c in clothes if c.category == 'top']
        bottoms = [c for c in clothes if c.category == 'bottom']
        shoes = [c for c in clothes if c.category == 'shoes']
        accessories = [c for c in clothes if c.category == 'accessory']
        
        # 选择衣物
        selected = []
        
        # 选择上衣
        if tops:
            # 根据风格选择
            style_tops = [t for t in tops if t.style == style] or tops
            selected.append(random.choice(style_tops))
        
        # 选择下装
        if bottoms:
            # 根据颜色搭配选择
            if selected:
                top_color = selected[0].color
                # 简单的颜色搭配逻辑
                if top_color in ['白色', '黑色', '灰色']:
                    suitable_bottoms = bottoms
                else:
                    suitable_bottoms = [b for b in bottoms if b.color in ['黑色', '白色', '灰色', '蓝色']]
                selected.append(random.choice(suitable_bottoms or bottoms))
            else:
                selected.append(random.choice(bottoms))
        
        # 选择鞋子
        if shoes:
            # 根据场合选择
            if occasion == '运动':
                suitable_shoes = [s for s in shoes if '运动' in s.subcategory or '跑鞋' in s.subcategory]
            elif occasion in ['工作', '正式场合']:
                suitable_shoes = [s for s in shoes if '皮鞋' in s.subcategory or '高跟' in s.subcategory]
            else:
                suitable_shoes = shoes
            selected.append(random.choice(suitable_shoes or shoes))
        
        # 选择配饰
        if accessories and random.random() > 0.3:  # 70%概率选择配饰
            selected.append(random.choice(accessories))
        
        return [{
            'id': item.id,
            'category': item.category,
            'subcategory': item.subcategory,
            'color': item.color,
            'color_hex': item.color_hex,
            'brand': item.brand,
            'style': item.style,
            'image_path': item.image_path
        } for item in selected]
    
    def _generate_ai_suggestion(self, outfit_plan, weather, occasion, style):
        """生成AI建议"""
        temp = weather.get('temp', 22)
        description = weather.get('description', '晴朗')
        humidity = weather.get('humidity', 45)
        wind_speed = weather.get('wind_speed', 3.5)
        
        # 基础建议
        suggestion = f"""今日穿搭建议：

天气情况：{description}，温度{temp}°C，湿度{humidity}%，风速{wind_speed}m/s
场合：{occasion}
风格：{style}

推荐搭配："""
        
        # 添加具体衣物
        for item in outfit_plan:
            category_name = {
                'top': '上衣',
                'bottom': '下装',
                'shoes': '鞋子',
                'accessory': '配饰'
            }.get(item['category'], item['category'])
            
            suggestion += f"\n{category_name}：{item['subcategory']}（{item['color']}）"
        
        # 添加搭配建议
        suggestion += "\n\n搭配小贴士："
        
        # 颜色搭配建议
        colors = [item['color'] for item in outfit_plan if item['color']]
        if len(set(colors)) <= 2:
            suggestion += "\n1. 颜色搭配简洁统一，整体感强"
        else:
            suggestion += "\n1. 颜色丰富有层次，注意主次分明"
        
        # 场合建议
        if occasion == '工作':
            suggestion += "\n2. 工作场合建议选择得体、专业的服装"
        elif occasion == '运动':
            suggestion += "\n2. 运动场合建议选择透气、舒适的运动装"
        elif occasion == '约会':
            suggestion += "\n2. 约会场合建议选择有品味、时尚的服装"
        elif occasion == '正式场合':
            suggestion += "\n2. 正式场合建议选择正装或礼服"
        
        # 风格建议
        style_tips = {
            '休闲': '注重舒适和随意感',
            '正式': '注重细节和品质感',
            '运动': '注重功能性和活力感',
            '潮流': '注重个性和时尚感',
            '复古': '注重经典和优雅感',
            '街头': '注重自由和个性感',
            '简约': '注重简洁和干净感',
            '文艺': '注重清新和自然感'
        }
        suggestion += f"\n3. {style}风格要点：{style_tips.get(style, '注重整体协调')}"
        
        return suggestion
    
    def _generate_outfit_image(self, outfit_plan, weather, occasion, style):
        """生成穿搭效果图"""
        try:
            if not self.openai_api_key:
                return "/static/default_outfit.jpg"
            
            # 构建提示词
            prompt = f"Generate a stylish outfit photo for {occasion} occasion with {style} style. "
            
            # 添加衣物描述
            for item in outfit_plan:
                prompt += f"{item['color']} {item['subcategory']}, "
            
            # 添加天气信息
            temp = weather.get('temp', 22)
            description = weather.get('description', '晴朗')
            prompt += f"weather: {description}, {temp}°C. "
            
            # 添加风格要求
            prompt += "Fashion photography, full body shot, studio lighting, high quality, realistic, "
            prompt += "professional fashion model, clean background, detailed clothing texture."
            
            # 调用DALL-E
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
                filepath = f"uploads/{filename}"
                with open(filepath, 'wb') as f:
                    f.write(image_response.content)
                return f"/uploads/{filename}"
            
        except Exception as e:
            print(f"生成图片失败: {e}")
        
        return "/static/default_outfit.jpg"
    
    def _generate_shopping_links(self, outfit_plan):
        """生成购物链接"""
        shopping_links = []
        
        for item in outfit_plan:
            # 构建搜索关键词
            keywords = f"{item['subcategory']} {item['color']}"
            if item.get('brand'):
                keywords += f" {item['brand']}"
            
            links = {
                'item_id': item['id'],
                'item_name': item['subcategory'],
                'links': [
                    {
                        'platform': '淘宝',
                        'url': f"https://s.taobao.com/search?q={keywords}",
                        'price_range': '99-299'
                    },
                    {
                        'platform': '京东',
                        'url': f"https://search.jd.com/Search?keyword={keywords}",
                        'price_range': '129-399'
                    },
                    {
                        'platform': '拼多多',
                        'url': f"https://mobile.yangkeduo.com/search_result.html?search_key={keywords}",
                        'price_range': '59-199'
                    }
                ]
            }
            
            shopping_links.append(links)
        
        return shopping_links
    
    def _get_related_styles(self, style):
        """获取相关风格"""
        style_relations = {
            '休闲': ['简约', '运动'],
            '正式': ['简约', '文艺'],
            '运动': ['休闲', '街头'],
            '潮流': ['街头', '复古'],
            '复古': ['文艺', '简约'],
            '街头': ['潮流', '运动'],
            '简约': ['正式', '休闲'],
            '文艺': ['复古', '简约']
        }
        
        return style_relations.get(style, ['休闲', '简约', '正式'])
    
    def recognize_clothing(self, image_path):
        """识别衣物"""
        try:
            if not self.openai_api_key:
                return self._get_mock_recognition()
            
            # 读取图片
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # 调用GPT-4 Vision
            response = openai.ChatCompletion.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """请识别这张衣物图片，返回JSON格式：
{
  "category": "top/bottom/shoes/accessory",
  "subcategory": "具体类型（如T恤、牛仔裤、运动鞋等）",
  "color": "颜色名称",
  "color_hex": "#HEX颜色代码",
  "style": "风格（休闲/正式/运动/潮流/复古/街头/简约/文艺）",
  "material": "材质（棉/聚酯纤维/羊毛/丝绸/麻/牛仔/皮革等）",
  "pattern": "图案（纯色/条纹/格子/碎花/印花/迷彩等）",
  "brand": "品牌（如果可见）",
  "confidence": 0.95
}"""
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
            
            result_text = response.choices[0].message.content
            
            # 解析JSON
            import re
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            
        except Exception as e:
            print(f"AI识别失败: {e}")
        
        return self._get_mock_recognition()
    
    def _get_mock_recognition(self):
        """返回模拟识别结果"""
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

# 创建全局实例
outfit_service = OutfitService()
