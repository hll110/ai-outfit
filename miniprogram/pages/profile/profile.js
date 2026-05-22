// pages/profile/profile.js
const app = getApp();

Page({
  data: {
    userInfo: null,
    stats: null,
    clothingStats: null,
    outfitStats: null,
    consumptionStats: null,
    recommendations: [],
    isLoading: true,
    activeTab: 'overview'
  },

  onLoad: function () {
    this.loadUserInfo();
    this.loadStats();
  },

  onShow: function () {
    this.loadUserInfo();
    this.loadStats();
  },

  loadUserInfo: function () {
    const that = this;
    
    app.request({
      url: '/auth/profile'
    }).then(res => {
      that.setData({ userInfo: res });
    }).catch(err => {
      console.error('加载用户信息失败:', err);
    });
  },

  loadStats: function () {
    const that = this;
    that.setData({ isLoading: true });
    
    Promise.all([
      app.request({ url: '/analytics/clothes' }),
      app.request({ url: '/analytics/outfits' }),
      app.request({ url: '/analytics/consumption' }),
      app.request({ url: '/analytics/recommendations' })
    ]).then(([clothingRes, outfitRes, consumptionRes, recommendationsRes]) => {
      that.setData({
        clothingStats: clothingRes,
        outfitStats: outfitRes,
        consumptionStats: consumptionRes,
        recommendations: recommendationsRes,
        isLoading: false
      });
    }).catch(err => {
      console.error('加载统计失败:', err);
      that.setData({ isLoading: false });
    });
  },

  switchTab: function (e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ activeTab: tab });
  },

  goToWardrobe: function () {
    wx.switchTab({
      url: '/pages/wardrobe/wardrobe'
    });
  },

  goToOutfits: function () {
    wx.switchTab({
      url: '/pages/result/result'
    });
  },

  createBackup: function () {
    wx.showLoading({
      title: '备份中...'
    });
    
    app.request({
      url: '/backup/create',
      method: 'POST'
    }).then(res => {
      wx.hideLoading();
      
      if (res.success) {
        wx.showToast({
          title: '备份成功',
          icon: 'success'
        });
      } else {
        wx.showToast({
          title: '备份失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      console.error('备份失败:', err);
      wx.showToast({
        title: '备份失败',
        icon: 'none'
      });
    });
  },

  exportData: function () {
    wx.showLoading({
      title: '导出中...'
    });
    
    app.request({
      url: '/backup/export',
      method: 'POST'
    }).then(res => {
      wx.hideLoading();
      
      if (res.success) {
        wx.showToast({
          title: '导出成功',
          icon: 'success'
        });
      } else {
        wx.showToast({
          title: '导出失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      console.error('导出失败:', err);
      wx.showToast({
        title: '导出失败',
        icon: 'none'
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
      content: '版本：2.0.0\n\nAI穿搭助手是一款智能穿搭推荐应用，通过AI技术为您推荐最适合的穿搭方案。',
      showCancel: false
    });
  }
});
