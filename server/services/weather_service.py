"""
天气服务模块
提供天气查询、预报、天气建议等功能
"""

import os
import requests
from datetime import datetime, timedelta
import json

class WeatherService:
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY', '')
        self.base_url = "https://api.openweathermap.org/data/2.5"
        
    def get_current_weather(self, lat, lon):
        """获取当前天气"""
        try:
            if not self.api_key:
                return self._get_mock_weather()
            
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric',
                'lang': 'zh_cn'
            }
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            return {
                'temp': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'temp_min': data['main']['temp_min'],
                'temp_max': data['main']['temp_max'],
                'description': data['weather'][0]['description'],
                'icon': data['weather'][0]['icon'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
                'wind_deg': data['wind'].get('deg', 0),
                'pressure': data['main']['pressure'],
                'visibility': data.get('visibility', 10000),
                'clouds': data['clouds']['all'],
                'sunrise': data['sys']['sunrise'],
                'sunset': data['sys']['sunset'],
                'dt': data['dt']
            }
        except Exception as e:
            print(f"获取当前天气失败: {e}")
            return self._get_mock_weather()
    
    def get_forecast(self, lat, lon, days=5):
        """获取天气预报"""
        try:
            if not self.api_key:
                return self._get_mock_forecast(days)
            
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric',
                'lang': 'zh_cn',
                'cnt': days * 8  # 每3小时一个数据点
            }
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            forecasts = []
            for item in data['list']:
                forecasts.append({
                    'dt': item['dt'],
                    'temp': item['main']['temp'],
                    'feels_like': item['main']['feels_like'],
                    'description': item['weather'][0]['description'],
                    'icon': item['weather'][0]['icon'],
                    'humidity': item['main']['humidity'],
                    'wind_speed': item['wind']['speed'],
                    'pop': item.get('pop', 0)  # 降水概率
                })
            
            return forecasts
        except Exception as e:
            print(f"获取天气预报失败: {e}")
            return self._get_mock_forecast(days)
    
    def get_weather_for_outfit(self, lat, lon):
        """获取适合穿搭推荐的天气数据"""
        weather = self.get_current_weather(lat, lon)
        
        # 添加穿搭建议
        weather['outfit_advice'] = self._get_outfit_advice(weather)
        weather['season'] = self._get_season(weather['temp'])
        weather['comfort_index'] = self._calculate_comfort_index(weather)
        
        return weather
    
    def _get_outfit_advice(self, weather):
        """根据天气生成穿搭建议"""
        temp = weather['temp']
        humidity = weather['humidity']
        wind_speed = weather['wind_speed']
        description = weather['description']
        
        advice = []
        
        # 温度建议
        if temp < 5:
            advice.append("天气寒冷，建议穿厚外套、羽绒服，注意保暖")
        elif temp < 15:
            advice.append("天气较冷，建议穿夹克、毛衣，可搭配围巾")
        elif temp < 25:
            advice.append("天气舒适，建议穿长袖衬衫、薄外套")
        else:
            advice.append("天气炎热，建议穿短袖、短裤，注意防晒")
        
        # 湿度建议
        if humidity > 80:
            advice.append("湿度较高，建议选择透气性好的衣物")
        elif humidity < 30:
            advice.append("空气干燥，建议选择柔软舒适的衣物")
        
        # 风速建议
        if wind_speed > 5:
            advice.append("风力较大，建议穿防风外套")
        
        # 天气描述建议
        if '雨' in description:
            advice.append("有雨，建议携带雨具，选择防水鞋子")
        elif '雪' in description:
            advice.append("有雪，注意保暖，选择防滑鞋子")
        elif '雾' in description or '霾' in description:
            advice.append("能见度较低，建议穿鲜艳颜色的衣物")
        
        return advice
    
    def _get_season(self, temp):
        """根据温度判断季节"""
        if temp < 10:
            return 'winter'
        elif temp < 20:
            return 'spring'
        else:
            return 'summer'
    
    def _calculate_comfort_index(self, weather):
        """计算舒适度指数 (0-100)"""
        temp = weather['temp']
        humidity = weather['humidity']
        wind_speed = weather['wind_speed']
        
        # 温度舒适度 (理想温度20-25°C)
        if 20 <= temp <= 25:
            temp_score = 100
        elif 15 <= temp < 20 or 25 < temp <= 30:
            temp_score = 80
        elif 10 <= temp < 15 or 30 < temp <= 35:
            temp_score = 60
        else:
            temp_score = 40
        
        # 湿度舒适度 (理想湿度40-60%)
        if 40 <= humidity <= 60:
            humidity_score = 100
        elif 30 <= humidity < 40 or 60 < humidity <= 70:
            humidity_score = 80
        elif 20 <= humidity < 30 or 70 < humidity <= 80:
            humidity_score = 60
        else:
            humidity_score = 40
        
        # 风速舒适度 (理想风速0-3m/s)
        if wind_speed <= 3:
            wind_score = 100
        elif wind_speed <= 5:
            wind_score = 80
        elif wind_speed <= 8:
            wind_score = 60
        else:
            wind_score = 40
        
        # 综合舒适度
        comfort_index = (temp_score * 0.5 + humidity_score * 0.3 + wind_score * 0.2)
        
        return round(comfort_index, 1)
    
    def _get_mock_weather(self):
        """返回模拟天气数据"""
        return {
            'temp': 22,
            'feels_like': 21,
            'temp_min': 18,
            'temp_max': 26,
            'description': '晴朗',
            'icon': '01d',
            'humidity': 45,
            'wind_speed': 3.5,
            'wind_deg': 180,
            'pressure': 1013,
            'visibility': 10000,
            'clouds': 20,
            'sunrise': 1620000000,
            'sunset': 1620050000,
            'dt': 1620025000,
            'outfit_advice': ['天气舒适，建议穿长袖衬衫、薄外套'],
            'season': 'spring',
            'comfort_index': 85.0
        }
    
    def _get_mock_forecast(self, days):
        """返回模拟天气预报"""
        forecasts = []
        base_time = 1620025000
        
        for i in range(days * 8):
            forecasts.append({
                'dt': base_time + i * 10800,  # 每3小时
                'temp': 20 + (i % 5),
                'feels_like': 19 + (i % 5),
                'description': '晴朗' if i % 3 == 0 else '多云',
                'icon': '01d' if i % 3 == 0 else '02d',
                'humidity': 40 + (i % 20),
                'wind_speed': 2 + (i % 3),
                'pop': (i % 10) / 10
            })
        
        return forecasts

# 创建全局实例
weather_service = WeatherService()
