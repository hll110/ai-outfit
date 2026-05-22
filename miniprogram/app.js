App({
  globalData: {
    userInfo: null,
    token: null,
    baseUrl: 'http://localhost:9091/api',
    location: {
      latitude: 39.9042,
      longitude: 116.4074,
      name: '北京'
    }
  },

  onLaunch: function () {
    // 检查登录状态
    this.checkLoginStatus();
    
    // 获取位置信息
    this.getLocation();
  },

  checkLoginStatus: function () {
    const token = wx.getStorageSync('token');
    const userInfo = wx.getStorageSync('userInfo');
    
    if (token && userInfo) {
      this.globalData.token = token;
      this.globalData.userInfo = userInfo;
      
      // 验证token有效性
      this.verifyToken(token);
    }
  },

  verifyToken: function (token) {
    const that = this;
    
    wx.request({
      url: `${that.globalData.baseUrl}/auth/profile`,
      header: {
        'Authorization': `Bearer ${token}`
      },
      success: function (res) {
        if (res.statusCode !== 200) {
          // Token无效，清除登录状态
          that.logout();
        }
      },
      fail: function () {
        // 网络错误，保持登录状态
      }
    });
  },

  login: function (username, password) {
    const that = this;
    
    return new Promise((resolve, reject) => {
      wx.request({
        url: `${that.globalData.baseUrl}/auth/login`,
        method: 'POST',
        data: {
          username: username,
          password: password
        },
        success: function (res) {
          if (res.statusCode === 200) {
            const data = res.data;
            
            // 保存登录信息
            wx.setStorageSync('token', data.token);
            wx.setStorageSync('userInfo', data);
            
            that.globalData.token = data.token;
            that.globalData.userInfo = data;
            
            resolve(data);
          } else {
            reject(res.data.error || '登录失败');
          }
        },
        fail: function (err) {
          reject('网络错误');
        }
      });
    });
  },

  register: function (userData) {
    const that = this;
    
    return new Promise((resolve, reject) => {
      wx.request({
        url: `${that.globalData.baseUrl}/auth/register`,
        method: 'POST',
        data: userData,
        success: function (res) {
          if (res.statusCode === 200) {
            const data = res.data;
            
            // 保存登录信息
            wx.setStorageSync('token', data.token);
            wx.setStorageSync('userInfo', data);
            
            that.globalData.token = data.token;
            that.globalData.userInfo = data;
            
            resolve(data);
          } else {
            reject(res.data.error || '注册失败');
          }
        },
        fail: function (err) {
          reject('网络错误');
        }
      });
    });
  },

  logout: function () {
    wx.removeStorageSync('token');
    wx.removeStorageSync('userInfo');
    
    this.globalData.token = null;
    this.globalData.userInfo = null;
    
    // 跳转到登录页
    wx.reLaunch({
      url: '/pages/login/login'
    });
  },

  getLocation: function () {
    const that = this;
    wx.getLocation({
      type: 'wgs84',
      success: function (res) {
        that.globalData.location.latitude = res.latitude;
        that.globalData.location.longitude = res.longitude;
        
        // 获取位置名称
        wx.request({
          url: `${that.globalData.baseUrl}/weather?lat=${res.latitude}&lon=${res.longitude}`,
          success: function (weatherRes) {
            if (weatherRes.data && weatherRes.data.location) {
              that.globalData.location.name = weatherRes.data.location;
            }
          }
        });
      },
      fail: function () {
        console.log('获取位置失败，使用默认位置');
      }
    });
  },

  // API请求封装
  request: function (options) {
    const that = this;
    const token = that.globalData.token;
    
    return new Promise((resolve, reject) => {
      wx.request({
        url: `${that.globalData.baseUrl}${options.url}`,
        method: options.method || 'GET',
        data: options.data || {},
        header: {
          'content-type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: function (res) {
          if (res.statusCode === 200) {
            resolve(res.data);
          } else if (res.statusCode === 401) {
            // Token过期，重新登录
            that.logout();
            reject('登录已过期');
          } else {
            reject(res.data.error || '请求失败');
          }
        },
        fail: function (err) {
          reject(err);
        }
      });
    });
  }
});
