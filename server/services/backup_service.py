"""
数据备份服务模块
提供数据备份、恢复、导出等功能
"""

import os
import json
import shutil
import sqlite3
from datetime import datetime
import zipfile
import tempfile

class BackupService:
    def __init__(self, db_path='outfit.db', upload_folder='uploads'):
        self.db_path = db_path
        self.upload_folder = upload_folder
        self.backup_folder = 'backups'
        
        # 确保备份目录存在
        os.makedirs(self.backup_folder, exist_ok=True)
    
    def create_backup(self, user_id=None):
        """创建备份"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f"backup_{timestamp}"
            
            # 创建临时目录
            with tempfile.TemporaryDirectory() as temp_dir:
                backup_dir = os.path.join(temp_dir, backup_name)
                os.makedirs(backup_dir)
                
                # 备份数据库
                if os.path.exists(self.db_path):
                    backup_db_path = os.path.join(backup_dir, 'outfit.db')
                    shutil.copy2(self.db_path, backup_db_path)
                
                # 备份上传文件
                if os.path.exists(self.upload_folder):
                    backup_uploads_path = os.path.join(backup_dir, 'uploads')
                    shutil.copytree(self.upload_folder, backup_uploads_path)
                
                # 创建备份信息文件
                backup_info = {
                    'created_at': datetime.now().isoformat(),
                    'user_id': user_id,
                    'version': '1.0',
                    'files': {
                        'database': 'outfit.db',
                        'uploads': 'uploads/'
                    }
                }
                
                with open(os.path.join(backup_dir, 'backup_info.json'), 'w', encoding='utf-8') as f:
                    json.dump(backup_info, f, ensure_ascii=False, indent=2)
                
                # 创建ZIP文件
                backup_zip = os.path.join(self.backup_folder, f"{backup_name}.zip")
                with zipfile.ZipFile(backup_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(backup_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, temp_dir)
                            zipf.write(file_path, arcname)
                
                return {
                    'success': True,
                    'backup_file': backup_zip,
                    'backup_name': backup_name,
                    'created_at': datetime.now().isoformat(),
                    'file_size': os.path.getsize(backup_zip)
                }
                
        except Exception as e:
            print(f"创建备份失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def restore_backup(self, backup_file, user_id=None):
        """恢复备份"""
        try:
            if not os.path.exists(backup_file):
                return {
                    'success': False,
                    'error': '备份文件不存在'
                }
            
            # 创建临时目录
            with tempfile.TemporaryDirectory() as temp_dir:
                # 解压备份文件
                with zipfile.ZipFile(backup_file, 'r') as zipf:
                    zipf.extractall(temp_dir)
                
                # 查找备份目录
                backup_dirs = [d for d in os.listdir(temp_dir) if d.startswith('backup_')]
                if not backup_dirs:
                    return {
                        'success': False,
                        'error': '无效的备份文件'
                    }
                
                backup_dir = os.path.join(temp_dir, backup_dirs[0])
                
                # 读取备份信息
                backup_info_path = os.path.join(backup_dir, 'backup_info.json')
                if os.path.exists(backup_info_path):
                    with open(backup_info_path, 'r', encoding='utf-8') as f:
                        backup_info = json.load(f)
                else:
                    backup_info = {}
                
                # 恢复数据库
                backup_db_path = os.path.join(backup_dir, 'outfit.db')
                if os.path.exists(backup_db_path):
                    # 备份当前数据库
                    if os.path.exists(self.db_path):
                        backup_current = f"{self.db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        shutil.copy2(self.db_path, backup_current)
                    
                    # 恢复数据库
                    shutil.copy2(backup_db_path, self.db_path)
                
                # 恢复上传文件
                backup_uploads_path = os.path.join(backup_dir, 'uploads')
                if os.path.exists(backup_uploads_path):
                    # 备份当前上传文件
                    if os.path.exists(self.upload_folder):
                        backup_current_uploads = f"{self.upload_folder}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        shutil.copytree(self.upload_folder, backup_current_uploads)
                    
                    # 恢复上传文件
                    if os.path.exists(self.upload_folder):
                        shutil.rmtree(self.upload_folder)
                    shutil.copytree(backup_uploads_path, self.upload_folder)
                
                return {
                    'success': True,
                    'backup_info': backup_info,
                    'restored_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"恢复备份失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_backups(self):
        """列出所有备份"""
        backups = []
        
        if not os.path.exists(self.backup_folder):
            return backups
        
        for filename in os.listdir(self.backup_folder):
            if filename.endswith('.zip'):
                file_path = os.path.join(self.backup_folder, filename)
                file_stat = os.stat(file_path)
                
                backups.append({
                    'filename': filename,
                    'path': file_path,
                    'size': file_stat.st_size,
                    'created_at': datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                    'modified_at': datetime.fromtimestamp(file_stat.st_mtime).isoformat()
                })
        
        # 按创建时间排序
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        
        return backups
    
    def delete_backup(self, backup_file):
        """删除备份"""
        try:
            if os.path.exists(backup_file):
                os.remove(backup_file)
                return {
                    'success': True,
                    'message': '备份已删除'
                }
            else:
                return {
                    'success': False,
                    'error': '备份文件不存在'
                }
        except Exception as e:
            print(f"删除备份失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_user_data(self, user_id, user_data, clothes, outfits):
        """导出用户数据"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            export_name = f"user_export_{user_id}_{timestamp}"
            
            # 创建临时目录
            with tempfile.TemporaryDirectory() as temp_dir:
                export_dir = os.path.join(temp_dir, export_name)
                os.makedirs(export_dir)
                
                # 导出用户信息
                user_info = {
                    'user': user_data,
                    'exported_at': datetime.now().isoformat(),
                    'version': '1.0'
                }
                
                with open(os.path.join(export_dir, 'user_info.json'), 'w', encoding='utf-8') as f:
                    json.dump(user_info, f, ensure_ascii=False, indent=2)
                
                # 导出衣物数据
                clothes_data = []
                for item in clothes:
                    clothes_data.append({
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
                        'tags': json.loads(item.tags) if item.tags else [],
                        'favorite': item.favorite,
                        'wear_count': item.wear_count,
                        'last_worn': item.last_worn.isoformat() if item.last_worn else None,
                        'purchase_price': item.purchase_price,
                        'purchase_date': item.purchase_date.isoformat() if item.purchase_date else None,
                        'shopping_link': item.shopping_link,
                        'created_at': item.created_at.isoformat(),
                        'updated_at': item.updated_at.isoformat()
                    })
                
                with open(os.path.join(export_dir, 'clothes.json'), 'w', encoding='utf-8') as f:
                    json.dump(clothes_data, f, ensure_ascii=False, indent=2)
                
                # 导出穿搭数据
                outfits_data = []
                for outfit in outfits:
                    outfits_data.append({
                        'id': outfit.id,
                        'weather_temp': outfit.weather_temp,
                        'weather_desc': outfit.weather_desc,
                        'weather_humidity': outfit.weather_humidity,
                        'weather_wind': outfit.weather_wind,
                        'location': outfit.location,
                        'occasion': outfit.occasion,
                        'style': outfit.style,
                        'items': json.loads(outfit.items) if outfit.items else [],
                        'ai_suggestion': outfit.ai_suggestion,
                        'generated_image': outfit.generated_image,
                        'rating': outfit.rating,
                        'feedback': outfit.feedback,
                        'is_public': outfit.is_public,
                        'created_at': outfit.created_at.isoformat()
                    })
                
                with open(os.path.join(export_dir, 'outfits.json'), 'w', encoding='utf-8') as f:
                    json.dump(outfits_data, f, ensure_ascii=False, indent=2)
                
                # 复制图片文件
                images_dir = os.path.join(export_dir, 'images')
                os.makedirs(images_dir, exist_ok=True)
                
                for item in clothes:
                    if item.image_path and os.path.exists(item.image_path.lstrip('/')):
                        src_path = item.image_path.lstrip('/')
                        dst_path = os.path.join(images_dir, os.path.basename(src_path))
                        shutil.copy2(src_path, dst_path)
                
                # 创建ZIP文件
                export_zip = os.path.join(self.backup_folder, f"{export_name}.zip")
                with zipfile.ZipFile(export_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(export_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, temp_dir)
                            zipf.write(file_path, arcname)
                
                return {
                    'success': True,
                    'export_file': export_zip,
                    'export_name': export_name,
                    'created_at': datetime.now().isoformat(),
                    'file_size': os.path.getsize(export_zip),
                    'stats': {
                        'clothes_count': len(clothes_data),
                        'outfits_count': len(outfits_data)
                    }
                }
                
        except Exception as e:
            print(f"导出用户数据失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def import_user_data(self, import_file, user_id):
        """导入用户数据"""
        try:
            if not os.path.exists(import_file):
                return {
                    'success': False,
                    'error': '导入文件不存在'
                }
            
            # 创建临时目录
            with tempfile.TemporaryDirectory() as temp_dir:
                # 解压导入文件
                with zipfile.ZipFile(import_file, 'r') as zipf:
                    zipf.extractall(temp_dir)
                
                # 查找导出目录
                export_dirs = [d for d in os.listdir(temp_dir) if d.startswith('user_export_')]
                if not export_dirs:
                    return {
                        'success': False,
                        'error': '无效的导入文件'
                    }
                
                export_dir = os.path.join(temp_dir, export_dirs[0])
                
                # 读取用户信息
                user_info_path = os.path.join(export_dir, 'user_info.json')
                if os.path.exists(user_info_path):
                    with open(user_info_path, 'r', encoding='utf-8') as f:
                        user_info = json.load(f)
                else:
                    user_info = {}
                
                # 读取衣物数据
                clothes_path = os.path.join(export_dir, 'clothes.json')
                clothes_data = []
                if os.path.exists(clothes_path):
                    with open(clothes_path, 'r', encoding='utf-8') as f:
                        clothes_data = json.load(f)
                
                # 读取穿搭数据
                outfits_path = os.path.join(export_dir, 'outfits.json')
                outfits_data = []
                if os.path.exists(outfits_path):
                    with open(outfits_path, 'r', encoding='utf-8') as f:
                        outfits_data = json.load(f)
                
                # 复制图片文件
                images_dir = os.path.join(export_dir, 'images')
                if os.path.exists(images_dir):
                    for filename in os.listdir(images_dir):
                        src_path = os.path.join(images_dir, filename)
                        dst_path = os.path.join(self.upload_folder, filename)
                        shutil.copy2(src_path, dst_path)
                
                return {
                    'success': True,
                    'user_info': user_info,
                    'clothes_count': len(clothes_data),
                    'outfits_count': len(outfits_data),
                    'imported_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"导入用户数据失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_backup_stats(self):
        """获取备份统计"""
        backups = self.list_backups()
        
        if not backups:
            return {
                'total_backups': 0,
                'total_size': 0,
                'latest_backup': None,
                'oldest_backup': None
            }
        
        total_size = sum(backup['size'] for backup in backups)
        
        return {
            'total_backups': len(backups),
            'total_size': total_size,
            'latest_backup': backups[0] if backups else None,
            'oldest_backup': backups[-1] if backups else None
        }

# 创建全局实例
backup_service = BackupService()
