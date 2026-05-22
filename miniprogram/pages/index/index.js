// pages/index/index.js
const app = getApp();

Page({
  data: {
    weather: null,
    location: '',
    userId: '',
    gender: '',
    stylePreference: '休闲',
    occasion: '日常',
    style: '休闲',
    isGenerating: false,
    outfitResult: null,
    styles: [
      { name: '休闲', icon: '👕', description: '舒适随意' },
      { name: '正式', icon: '👔', description: '专业得体' },
      { name: '运动', icon: '👟', description: '活力动感' },
      { name: '潮流', icon: '🕶️', description: '时尚个性' },
      { name: '复古', icon: '🎩', description: '经典怀旧' },
      { name: '街头', icon: '🧢', description: '个性自由' },
      { name: '简约', icon: '✨', description: '简洁干净' },
      { name: '文艺', icon: '📚', description: '清新自然' }
    ],
    occasions: ['日常', '工作', '运动', '约会', '正式场合']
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
      url: '/auth/profile',
      method: 'PUT',
      data: {
        gender: gender
      }
    }).then(res => {
      wx.showToast({
        title: '保存成功',
        icon: 'success'
      });
    });
  },

  selectStyle: function (e) {
    const style = e.currentTarget.dataset.style;
    this.setData({ style: style });
  },

  selectOccasion: function (e) {
    const occasion = e.currentTarget.dataset.occasion;
    this.setData({ occasion: occasion });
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
        lat: latitude,
        lon: longitude,
        occasion: that.data.occasion,
        style: that.data.style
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
