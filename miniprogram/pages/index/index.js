// pages/index/index.js
const app = getApp();

Page({
  data: {
    weather: null,
    location: '',
    userId: '',
    gender: '',
    stylePreference: '休闲',
    isGenerating: false,
    outfitResult: null
  },

  onLoad: function () {
    this.setData({
      userId: app.globalData.userId,
      location: app.globalData.location.name
    });
    
    this.getWeather();
  },

  onShow: function () {
    // 每次显示页面时刷新天气
    this.getWeather();
  },

  getWeather: function () {
    const that = this;
    const { latitude, longitude } = app.globalData.location;
    
    wx.request({
      url: `${app.globalData.baseUrl}/weather?lat=${latitude}&lon=${longitude}`,
      success: function (res) {
        if (res.data && res.data.weather) {
          that.setData({
            weather: res.data.weather,
            location: res.data.location || app.globalData.location.name
          });
        }
      }
    });
  },

  selectGender: function (e) {
    const gender = e.currentTarget.dataset.gender;
    this.setData({ gender });
    
    // 保存用户信息
    app.request({
      url: '/user',
      method: 'POST',
      data: {
        gender: gender,
        style_preference: this.data.stylePreference
      }
    }).then(res => {
      wx.setStorageSync('userInfo', res);
    });
  },

  selectStyle: function (e) {
    const style = e.currentTarget.dataset.style;
    this.setData({ stylePreference: style });
  },

  generateOutfit: function () {
    const that = this;
    
    if (!that.data.gender) {
      wx.showToast({
        title: '请先选择性别',
        icon: 'none'
      });
      return;
    }
    
    that.setData({ isGenerating: true });
    
    const { latitude, longitude } = app.globalData.location;
    
    app.request({
      url: '/generate_outfit',
      method: 'POST',
      data: {
        user_id: that.data.userId,
        lat: latitude,
        lon: longitude
      }
    }).then(res => {
      that.setData({
        outfitResult: res,
        isGenerating: false
      });
      
      // 跳转到结果页
      wx.navigateTo({
        url: `/pages/result/result?id=${res.id}`
      });
    }).catch(err => {
      console.error('生成搭配失败:', err);
      that.setData({ isGenerating: false });
      
      wx.showToast({
        title: '生成失败，请先添加衣物',
        icon: 'none'
      });
    });
  },

  goToWardrobe: function () {
    wx.switchTab({
      url: '/pages/wardrobe/wardrobe'
    });
  }
});
