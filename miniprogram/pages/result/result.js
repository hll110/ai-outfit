// pages/result/result.js
const app = getApp();

Page({
  data: {
    outfitId: '',
    outfit: null,
    isLoading: true,
    showShareModal: false,
    shareContent: null,
    shoppingLinks: []
  },

  onLoad: function (options) {
    if (options.id) {
      this.setData({ outfitId: options.id });
      this.loadOutfit();
    }
  },

  loadOutfit: function () {
    const that = this;
    
    // 这里应该调用API获取搭配详情
    // 暂时使用模拟数据
    setTimeout(() => {
      that.setData({
        outfit: {
          id: that.data.outfitId,
          weather_temp: 22,
          weather_desc: '晴朗',
          weather_humidity: 45,
          weather_wind: 3.5,
          location: '北京市',
          occasion: '日常',
          style: '休闲',
          generated_image: '/static/default_outfit.jpg',
          selected_items: [
            { 
              id: '1',
              category: 'top', 
              subcategory: '白色T恤', 
              color: '白色',
              color_hex: '#FFFFFF',
              brand: '优衣库',
              style: '休闲',
              image_path: '/static/default_clothing.jpg'
            },
            { 
              id: '2',
              category: 'bottom', 
              subcategory: '蓝色牛仔裤', 
              color: '蓝色',
              color_hex: '#0000FF',
              brand: '李维斯',
              style: '休闲',
              image_path: '/static/default_clothing.jpg'
            },
            { 
              id: '3',
              category: 'shoes', 
              subcategory: '白色运动鞋', 
              color: '白色',
              color_hex: '#FFFFFF',
              brand: '耐克',
              style: '运动',
              image_path: '/static/default_clothing.jpg'
            }
          ],
          ai_suggestion: `今日穿搭建议：

天气情况：晴朗，温度22°C，湿度45%，风速3.5m/s
场合：日常
风格：休闲
穿搭原则：春季款，薄款，单层搭配

推荐搭配：
上衣：白色T恤（白色）
下装：蓝色牛仔裤（蓝色）
鞋子：白色运动鞋（白色）

搭配小贴士：
1. 颜色搭配建议选择同色系或对比色
2. 注意整体风格的协调统一
3. 根据场合适当调整正式程度
4. 注意季节和天气的适应性
5. 休闲风格要点：注重舒适`,
          shopping_links: [
            {
              item_id: '1',
              item_name: '白色T恤',
              links: [
                { platform: '淘宝', url: 'https://s.taobao.com/search?q=白色T恤', price: '59-99', image: '/static/default_product.jpg' },
                { platform: '京东', url: 'https://search.jd.com/Search?keyword=白色T恤', price: '79-129', image: '/static/default_product.jpg' },
                { platform: '拼多多', url: 'https://mobile.yangkeduo.com/search_result.html?search_key=白色T恤', price: '29-59', image: '/static/default_product.jpg' }
              ]
            },
            {
              item_id: '2',
              item_name: '蓝色牛仔裤',
              links: [
                { platform: '淘宝', url: 'https://s.taobao.com/search?q=蓝色牛仔裤', price: '99-199', image: '/static/default_product.jpg' },
                { platform: '京东', url: 'https://search.jd.com/Search?keyword=蓝色牛仔裤', price: '129-299', image: '/static/default_product.jpg' },
                { platform: '拼多多', url: 'https://mobile.yangkeduo.com/search_result.html?search_key=蓝色牛仔裤', price: '59-129', image: '/static/default_product.jpg' }
              ]
            },
            {
              item_id: '3',
              item_name: '白色运动鞋',
              links: [
                { platform: '淘宝', url: 'https://s.taobao.com/search?q=白色运动鞋', price: '199-399', image: '/static/default_product.jpg' },
                { platform: '京东', url: 'https://search.jd.com/Search?keyword=白色运动鞋', price: '299-499', image: '/static/default_product.jpg' },
                { platform: '拼多多', url: 'https://mobile.yangkeduo.com/search_result.html?search_key=白色运动鞋', price: '99-199', image: '/static/default_product.jpg' }
              ]
            }
          ]
        },
        isLoading: false
      });
    }, 1000);
  },

  saveImage: function () {
    const that = this;
    
    wx.saveImageToPhotosAlbum({
      filePath: that.data.outfit.generated_image,
      success: function () {
        wx.showToast({
          title: '保存成功',
          icon: 'success'
        });
      },
      fail: function (err) {
        console.error('保存失败:', err);
        wx.showToast({
          title: '保存失败',
          icon: 'none'
        });
      }
    });
  },

  showShare: function () {
    const that = this;
    const outfit = that.data.outfit;
    
    // 生成分享内容
    const shareContent = {
      title: `AI穿搭推荐 - ${outfit.occasion}场合${outfit.style}风格`,
      description: `温度${outfit.weather_temp}°C，${outfit.weather_desc}，AI为我推荐了这套穿搭！`,
      image: outfit.generated_image,
      url: `https://ai-outfit.com/share/${outfit.id}`,
      hashtags: ['#AI穿搭', `#${outfit.occasion}`, `#${outfit.style}`, '#智能穿搭']
    };
    
    that.setData({
      showShareModal: true,
      shareContent: shareContent
    });
  },

  hideShare: function () {
    this.setData({ showShareModal: false });
  },

  shareToWechat: function () {
    const that = this;
    
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    });
    
    that.hideShare();
    
    wx.showToast({
      title: '请点击右上角分享',
      icon: 'none'
    });
  },

  shareToWeibo: function () {
    const that = this;
    const content = that.data.shareContent;
    
    // 复制到剪贴板
    wx.setClipboardData({
      data: `${content.title}\n${content.description}\n${content.hashtags.join(' ')}\n${content.url}`,
      success: function () {
        wx.showToast({
          title: '已复制到剪贴板',
          icon: 'success'
        });
      }
    });
    
    that.hideShare();
  },

  shareToQQ: function () {
    const that = this;
    const content = that.data.shareContent;
    
    // 复制到剪贴板
    wx.setClipboardData({
      data: `${content.title}\n${content.description}\n${content.hashtags.join(' ')}\n${content.url}`,
      success: function () {
        wx.showToast({
          title: '已复制到剪贴板',
          icon: 'success'
        });
      }
    });
    
    that.hideShare();
  },

  copyLink: function () {
    const that = this;
    const content = that.data.shareContent;
    
    wx.setClipboardData({
      data: content.url,
      success: function () {
        wx.showToast({
          title: '链接已复制',
          icon: 'success'
        });
      }
    });
    
    that.hideShare();
  },

  regenerate: function () {
    wx.showLoading({
      title: '重新生成中...'
    });
    
    setTimeout(() => {
      wx.hideLoading();
      this.loadOutfit();
    }, 2000);
  },

  goToShopping: function (e) {
    const url = e.currentTarget.dataset.url;
    
    wx.navigateTo({
      url: `/pages/webview/webview?url=${encodeURIComponent(url)}`
    });
  },

  goBack: function () {
    wx.navigateBack();
  },

  onShareAppMessage: function () {
    const that = this;
    const outfit = that.data.outfit;
    
    return {
      title: `AI穿搭推荐 - ${outfit.occasion}场合${outfit.style}风格`,
      path: `/pages/result/result?id=${outfit.id}`,
      imageUrl: outfit.generated_image
    };
  }
});
