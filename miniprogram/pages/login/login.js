// pages/login/login.js
const app = getApp();

Page({
  data: {
    isLogin: true,
    username: '',
    password: '',
    email: '',
    gender: '',
    stylePreference: '休闲',
    isLoading: false,
    errorMessage: ''
  },

  onLoad: function () {
    // 检查是否已登录
    if (app.globalData.token) {
      wx.switchTab({
        url: '/pages/index/index'
      });
    }
  },

  switchMode: function () {
    this.setData({
      isLogin: !this.data.isLogin,
      errorMessage: ''
    });
  },

  inputUsername: function (e) {
    this.setData({ username: e.detail.value });
  },

  inputPassword: function (e) {
    this.setData({ password: e.detail.value });
  },

 inputEmail: function (e) {
    this.setData({ email: e.detail.value });
  },

  selectGender: function (e) {
    const gender = e.currentTarget.dataset.gender;
    this.setData({ gender });
  },

  selectStyle: function (e) {
    const style = e.currentTarget.dataset.style;
    this.setData({ stylePreference: style });
  },

  submit: function () {
    const that = this;
    const { isLogin, username, password, email, gender, stylePreference } = that.data;
    
    // 验证输入
    if (!username || !password) {
      that.setData({ errorMessage: '请输入用户名和密码' });
      return;
    }
    
    if (!isLogin && !email) {
      that.setData({ errorMessage: '请输入邮箱' });
      return;
    }
    
    that.setData({ isLoading: true, errorMessage: '' });
    
    if (isLogin) {
      // 登录
      app.login(username, password)
        .then(res => {
          that.setData({ isLoading: false });
          wx.switchTab({
            url: '/pages/index/index'
          });
        })
        .catch(err => {
          that.setData({ 
            isLoading: false,
            errorMessage: err 
          });
        });
    } else {
      // 注册
      app.register({
        username: username,
        password: password,
        email: email,
        gender: gender,
        style_preference: stylePreference
      })
        .then(res => {
          that.setData({ isLoading: false });
          wx.switchTab({
            url: '/pages/index/index'
          });
        })
        .catch(err => {
          that.setData({ 
            isLoading: false,
            errorMessage: err 
          });
        });
    }
  }
});
