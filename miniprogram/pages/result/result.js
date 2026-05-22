// pages/result/result.js
const app = getApp();

Page({
  data: {
    outfitId: '',
    outfit: null,
    isLoading: true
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
          location: '北京市',
          generated_image: '/static/default_outfit.jpg',
          selected_items: [
            { category: 'top', subcategory: '白色T恤', color: '白色' },
            { category: 'bottom', subcategory: '蓝色牛仔裤', color: '蓝色' },
            { category: 'shoes', subcategory: '白色运动鞋', color: '白色' }
          ],
          ai_suggestion: `今日穿搭建议：

天气情况：晴朗，温度22°C，湿度45%
穿搭原则：薄款，单层搭配

推荐搭配：
上衣：白色T恤（白色）
下装：蓝色牛仔裤（蓝色）
鞋子：白色运动鞋（白色）

搭配小贴士：
1. 颜色搭配建议选择同色系或对比色
2. 注意整体风格的协调统一
3. 根据场合适当调整正式程度`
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

  shareOutfit: function () {
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    });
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

  goBack: function () {
    wx.navigateBack();
  }
});
