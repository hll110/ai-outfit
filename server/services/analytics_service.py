"""
数据分析服务模块
提供衣物统计、穿搭分析、消费分析等功能
"""

import json
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import statistics

class AnalyticsService:
    def __init__(self):
        pass
    
    def get_clothing_stats(self, user_id, clothes):
        """获取衣物统计"""
        if not clothes:
            return self._get_empty_stats()
        
        # 基础统计
        total_count = len(clothes)
        total_value = sum(item.purchase_price for item in clothes if item.purchase_price)
        
        # 按类别统计
        category_stats = Counter(item.category for item in clothes)
        
        # 按风格统计
        style_stats = Counter(item.style for item in clothes if item.style)
        
        # 按颜色统计
        color_stats = Counter(item.color for item in clothes if item.color)
        
        # 按季节统计
        season_stats = Counter(item.season for item in clothes if item.season)
        
        # 按品牌统计
        brand_stats = Counter(item.brand for item in clothes if item.brand)
        
        # 收藏统计
        favorite_count = sum(1 for item in clothes if item.favorite)
        
        # 穿搭频率统计
        wear_counts = [item.wear_count for item in clothes if item.wear_count]
        avg_wear_count = statistics.mean(wear_counts) if wear_counts else 0
        max_wear_count = max(wear_counts) if wear_counts else 0
        min_wear_count = min(wear_counts) if wear_counts else 0
        
        # 最常穿的衣物
        most_worn = sorted(clothes, key=lambda x: x.wear_count or 0, reverse=True)[:5]
        
        # 最近添加的衣物
        recent_added = sorted(clothes, key=lambda x: x.created_at, reverse=True)[:5]
        
        # 未穿过的衣物
        unworn_count = sum(1 for item in clothes if not item.wear_count)
        
        # 消费分析
        purchase_prices = [item.purchase_price for item in clothes if item.purchase_price]
        avg_price = statistics.mean(purchase_prices) if purchase_prices else 0
        max_price = max(purchase_prices) if purchase_prices else 0
        min_price = min(purchase_prices) if purchase_prices else 0
        
        return {
            'total_count': total_count,
            'total_value': round(total_value, 2),
            'category_stats': dict(category_stats),
            'style_stats': dict(style_stats),
            'color_stats': dict(color_stats),
            'season_stats': dict(season_stats),
            'brand_stats': dict(brand_stats),
            'favorite_count': favorite_count,
            'wear_stats': {
                'avg_wear_count': round(avg_wear_count, 1),
                'max_wear_count': max_wear_count,
                'min_wear_count': min_wear_count,
                'total_wear_count': sum(wear_counts),
                'unworn_count': unworn_count
            },
            'most_worn': [{
                'id': item.id,
                'subcategory': item.subcategory,
                'color': item.color,
                'wear_count': item.wear_count,
                'image_path': item.image_path
            } for item in most_worn],
            'recent_added': [{
                'id': item.id,
                'subcategory': item.subcategory,
                'color': item.color,
                'created_at': item.created_at.isoformat(),
                'image_path': item.image_path
            } for item in recent_added],
            'price_stats': {
                'avg_price': round(avg_price, 2),
                'max_price': max_price,
                'min_price': min_price,
                'total_spent': round(total_value, 2)
            }
        }
    
    def get_outfit_stats(self, user_id, outfits):
        """获取穿搭统计"""
        if not outfits:
            return self._get_empty_outfit_stats()
        
        # 基础统计
        total_count = len(outfits)
        
        # 按场合统计
        occasion_stats = Counter(outfit.occasion for outfit in outfits if outfit.occasion)
        
        # 按风格统计
        style_stats = Counter(outfit.style for outfit in outfits if outfit.style)
        
        # 评分统计
        ratings = [outfit.rating for outfit in outfits if outfit.rating]
        avg_rating = statistics.mean(ratings) if ratings else 0
        
        # 最近穿搭
        recent_outfits = sorted(outfits, key=lambda x: x.created_at, reverse=True)[:10]
        
        # 高分穿搭
        high_rated = sorted([o for o in outfits if o.rating and o.rating >= 4], 
                          key=lambda x: x.rating, reverse=True)[:5]
        
        # 穿搭频率分析
        outfit_dates = [outfit.created_at.date() for outfit in outfits]
        date_counts = Counter(outfit_dates)
        
        # 最近7天穿搭频率
        week_ago = datetime.utcnow().date() - timedelta(days=7)
        recent_week_count = sum(1 for date in outfit_dates if date >= week_ago)
        
        # 平均每天穿搭次数
        if outfit_dates:
            date_range = (max(outfit_dates) - min(outfit_dates)).days + 1
            daily_avg = total_count / max(date_range, 1)
        else:
            daily_avg = 0
        
        return {
            'total_count': total_count,
            'occasion_stats': dict(occasion_stats),
            'style_stats': dict(style_stats),
            'rating_stats': {
                'avg_rating': round(avg_rating, 1),
                'total_rated': len(ratings),
                'rating_distribution': dict(Counter(ratings))
            },
            'frequency_stats': {
                'recent_week_count': recent_week_count,
                'daily_avg': round(daily_avg, 2),
                'most_active_date': max(date_counts.items(), key=lambda x: x[1])[0].isoformat() if date_counts else None
            },
            'recent_outfits': [{
                'id': outfit.id,
                'occasion': outfit.occasion,
                'style': outfit.style,
                'rating': outfit.rating,
                'generated_image': outfit.generated_image,
                'created_at': outfit.created_at.isoformat()
            } for outfit in recent_outfits],
            'high_rated': [{
                'id': outfit.id,
                'occasion': outfit.occasion,
                'style': outfit.style,
                'rating': outfit.rating,
                'generated_image': outfit.generated_image,
                'created_at': outfit.created_at.isoformat()
            } for outfit in high_rated]
        }
    
    def get_consumption_analysis(self, user_id, clothes):
        """消费分析"""
        if not clothes:
            return self._get_empty_consumption_analysis()
        
        # 按类别消费
        category_spending = defaultdict(float)
        for item in clothes:
            if item.purchase_price:
                category_spending[item.category] += item.purchase_price
        
        # 按品牌消费
        brand_spending = defaultdict(float)
        for item in clothes:
            if item.purchase_price and item.brand:
                brand_spending[item.brand] += item.purchase_price
        
        # 按月消费
        monthly_spending = defaultdict(float)
        for item in clothes:
            if item.purchase_price and item.purchase_date:
                month_key = item.purchase_date.strftime('%Y-%m')
                monthly_spending[month_key] += item.purchase_price
        
        # 消费趋势
        sorted_months = sorted(monthly_spending.items())
        
        # 平均消费
        purchase_items = [item for item in clothes if item.purchase_price]
        total_spent = sum(item.purchase_price for item in purchase_items)
        avg_per_item = total_spent / len(purchase_items) if purchase_items else 0
        
        # 性价比分析
        cost_effectiveness = []
        for item in clothes:
            if item.purchase_price and item.wear_count:
                cost_per_wear = item.purchase_price / item.wear_count
                cost_effectiveness.append({
                    'item': item,
                    'cost_per_wear': cost_per_wear
                })
        
        # 最具性价比的衣物
        best_value = sorted(cost_effectiveness, key=lambda x: x['cost_per_wear'])[:5]
        
        return {
            'total_spent': round(total_spent, 2),
            'avg_per_item': round(avg_per_item, 2),
            'item_count': len(purchase_items),
            'category_spending': {k: round(v, 2) for k, v in category_spending.items()},
            'brand_spending': {k: round(v, 2) for k, v in brand_spending.items()},
            'monthly_spending': {k: round(v, 2) for k, v in sorted_months},
            'best_value': [{
                'id': item['item'].id,
                'subcategory': item['item'].subcategory,
                'color': item['item'].color,
                'purchase_price': item['item'].purchase_price,
                'wear_count': item['item'].wear_count,
                'cost_per_wear': round(item['cost_per_wear'], 2)
            } for item in best_value]
        }
    
    def get_style_recommendations(self, user_id, clothes, outfits):
        """风格推荐"""
        if not clothes:
            return []
        
        # 分析用户现有风格
        style_counts = Counter(item.style for item in clothes if item.style)
        total_items = len(clothes)
        
        # 计算风格占比
        style_ratios = {style: count / total_items for style, count in style_counts.items()}
        
        # 识别用户偏好风格
        preferred_style = max(style_counts.items(), key=lambda x: x[1])[0] if style_counts else '休闲'
        
        # 推荐缺失的风格
        all_styles = ['休闲', '正式', '运动', '潮流', '复古', '街头', '简约', '文艺']
        missing_styles = [style for style in all_styles if style not in style_counts]
        
        # 推荐补充的风格
        recommendations = []
        
        # 基于现有风格推荐相关风格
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
        
        for style in missing_styles[:3]:
            recommendations.append({
                'style': style,
                'reason': f"您还没有{style}风格的衣物",
                'related_style': preferred_style,
                'suggestion': f"可以考虑添加一些{style}风格的单品，丰富您的衣柜"
            })
        
        # 基于穿搭频率推荐
        if outfits:
            outfit_style_counts = Counter(outfit.style for outfit in outfits if outfit.style)
            least_used_style = min(outfit_style_counts.items(), key=lambda x: x[1])[0] if outfit_style_counts else None
            
            if least_used_style:
                recommendations.append({
                    'style': least_used_style,
                    'reason': f"您的{least_used_style}风格衣物穿搭频率较低",
                    'related_style': preferred_style,
                    'suggestion': f"可以尝试将{least_used_style}风格与其他风格混搭"
                })
        
        return recommendations
    
    def _get_empty_stats(self):
        """返回空的统计结果"""
        return {
            'total_count': 0,
            'total_value': 0,
            'category_stats': {},
            'style_stats': {},
            'color_stats': {},
            'season_stats': {},
            'brand_stats': {},
            'favorite_count': 0,
            'wear_stats': {
                'avg_wear_count': 0,
                'max_wear_count': 0,
                'min_wear_count': 0,
                'total_wear_count': 0,
                'unworn_count': 0
            },
            'most_worn': [],
            'recent_added': [],
            'price_stats': {
                'avg_price': 0,
                'max_price': 0,
                'min_price': 0,
                'total_spent': 0
            }
        }
    
    def _get_empty_outfit_stats(self):
        """返回空的穿搭统计"""
        return {
            'total_count': 0,
            'occasion_stats': {},
            'style_stats': {},
            'rating_stats': {
                'avg_rating': 0,
                'total_rated': 0,
                'rating_distribution': {}
            },
            'frequency_stats': {
                'recent_week_count': 0,
                'daily_avg': 0,
                'most_active_date': None
            },
            'recent_outfits': [],
            'high_rated': []
        }
    
    def _get_empty_consumption_analysis(self):
        """返回空的消费分析"""
        return {
            'total_spent': 0,
            'avg_per_item': 0,
            'item_count': 0,
            'category_spending': {},
            'brand_spending': {},
            'monthly_spending': {},
            'best_value': []
        }

# 创建全局实例
analytics_service = AnalyticsService()
