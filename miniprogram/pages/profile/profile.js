// pages/profile/profile.js
const app = getApp();

Page({
  data: {
    userId: '',
    userInfo: null,
    clothesCount: 0,
    outfitsCount: 0,
    stylePreference: '休闲',
    gender: ''
  },

  onLoad: function () {
    this.setData({
      userId: app.globalData.userId
    });
    this.loadUserInfo();
  },

  onShow: function () {
    this.loadUserInfo();
  },

  loadUserInfo: function () {
    const that = this;
    
    app.request({
      url: `/user/${that.data.userId}`
    }).then(res => {
      that.setData({
        userInfo: res,
        clothesCount: res.clothes_count || 0,
        gender: res.gender || '',
        stylePreference: res.style_preference || '休闲'
      });
    }).catch(err => {
      console.error('加载用户信息失败:', err);
    });
  },

  selectGender: function (e) {
    const gender = e.currentTarget.dataset.gender;
    this.setData({ gender });
    this.updateUserInfo();
  },

  selectStyle: function (e) {
    const style = e.currentTarget.dataset.style;
    this.setData({ stylePreference: style });
    this.updateUserInfo();
  },

  updateUserInfo: function () {
    const that = this;
    
    app.request({
      url: '/user',
      method: 'POST',
      data: {
        gender: that.data.gender,
        style_preference: that.data.stylePreference
      }
    }).then(res => {
      wx.showToast({
        title: '保存成功',
        icon: 'success'
      });
    });
  },

  clearCache: function () {
    wx.showModal({
      title: '确认清除',
      content: '确定要清除缓存吗？',
      success: function (res) {
        if (res.confirm) {
          wx.clearStorageSync();
          wx.showToast({
            title: '清除成功',
            icon: 'success'
          });
          setTimeout(() => {
            wx.reLaunch({
              url: '/pages/index/index'
            });
          }, 1500);
        }
      }
    });
  },

  aboutApp: function () {
    wx.showModal({
      title: '关于AI穿搭助手',
      content: '版本：1.0.0\n\nAI穿搭助手是一款智能穿搭推荐应用，通过AI技术为您推荐最适合的穿搭方案。',
      showCancel: false
    });
  }
});
