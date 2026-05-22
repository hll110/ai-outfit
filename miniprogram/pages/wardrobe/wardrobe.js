// pages/wardrobe/wardrobe.js
const app = getApp();

Page({
  data: {
    clothes: [],
    categories: [
      { id: 'top', name: '上衣', icon: '👕' },
      { id: 'bottom', name: '下装', icon: '👖' },
      { id: 'shoes', name: '鞋子', icon: '👟' },
      { id: 'accessory', name: '配饰', icon: '🧢' }
    ],
    selectedCategory: 'top',
    isUploading: false,
    showUploadModal: false,
    showRecognitionModal: false,
    recognitionResult: null,
    uploadForm: {
      category: 'top',
      subcategory: '',
      color: '',
      color_hex: '#FFFFFF',
      style: '',
      brand: '',
      season: '',
      material: '',
      pattern: '',
      tags: [],
      purchase_price: '',
      purchase_date: '',
      shopping_link: ''
    },
    seasons: ['春季', '夏季', '秋季', '冬季'],
    styles: ['休闲', '正式', '运动', '潮流', '复古', '街头', '简约', '文艺'],
    materials: ['棉', '聚酯纤维', '羊毛', '丝绸', '麻', '牛仔', '皮革'],
    patterns: ['纯色', '条纹', '格子', '碎花', '印花', '迷彩']
  },

  onLoad: function () {
    this.loadClothes();
  },

  onShow: function () {
    this.loadClothes();
  },

  loadClothes: function () {
    const that = this;
    
    app.request({
      url: `/clothes?category=${that.data.selectedCategory}`
    }).then(res => {
      that.setData({ clothes: res });
    }).catch(err => {
      console.error('加载衣物失败:', err);
      if (err === '登录已过期') {
        wx.reLaunch({
          url: '/pages/login/login'
        });
      }
    });
  },

  selectCategory: function (e) {
    const category = e.currentTarget.dataset.category;
    this.setData({ selectedCategory: category });
    this.loadClothes();
  },

  showUpload: function () {
    this.setData({
      showUploadModal: true,
      uploadForm: {
        category: this.data.selectedCategory,
        subcategory: '',
        color: '',
        color_hex: '#FFFFFF',
        style: '',
        brand: '',
        season: '',
        material: '',
        pattern: '',
        tags: [],
        purchase_price: '',
        purchase_date: '',
        shopping_link: ''
      }
    });
  },

  hideUpload: function () {
    this.setData({ showUploadModal: false });
  },

  chooseImage: function () {
    const that = this;
    
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: function (res) {
        const tempFilePath = res.tempFilePaths[0];
        that.uploadImage(tempFilePath);
      }
    });
  },

  uploadImage: function (filePath) {
    const that = this;
    that.setData({ isUploading: true });
    
    const { category, subcategory, color, color_hex, style, brand, season, material, pattern, tags, purchase_price, purchase_date, shopping_link } = that.data.uploadForm;
    
    wx.uploadFile({
      url: `${app.globalData.baseUrl}/clothes`,
      filePath: filePath,
      name: 'file',
      header: {
        'Authorization': `Bearer ${app.globalData.token}`
      },
      formData: {
        'category': category,
        'subcategory': subcategory,
        'color': color,
        'color_hex': color_hex,
        'style': style,
        'brand': brand,
        'season': season,
        'material': material,
        'pattern': pattern,
        'tags': JSON.stringify(tags),
        'purchase_price': purchase_price,
        'purchase_date': purchase_date,
        'shopping_link': shopping_link
      },
      success: function (res) {
        const data = JSON.parse(res.data);
        
        // 显示AI识别结果
        if (data.ai_recognition) {
          that.setData({
            showRecognitionModal: true,
            recognitionResult: data.ai_recognition
          });
        }
        
        wx.showToast({
          title: '上传成功',
          icon: 'success'
        });
        
        that.hideUpload();
        that.loadClothes();
      },
      fail: function (err) {
        console.error('上传失败:', err);
        wx.showToast({
          title: '上传失败',
          icon: 'none'
        });
      },
      complete: function () {
        that.setData({ isUploading: false });
      }
    });
  },

  hideRecognition: function () {
    this.setData({ showRecognitionModal: false });
  },

  applyRecognition: function () {
    const that = this;
    const result = that.data.recognitionResult;
    
    if (result) {
      that.setData({
        uploadForm: {
          ...that.data.uploadForm,
          category: result.category || that.data.uploadForm.category,
          subcategory: result.subcategory || that.data.uploadForm.subcategory,
          color: result.color || that.data.uploadForm.color,
          color_hex: result.color_hex || that.data.uploadForm.color_hex,
          style: result.style || that.data.uploadForm.style,
          material: result.material || that.data.uploadForm.material,
          pattern: result.pattern || that.data.uploadForm.pattern
        }
      });
    }
    
    that.hideRecognition();
  },

  updateFormField: function (e) {
    const field = e.currentTarget.dataset.field;
    const value = e.detail.value;
    const uploadForm = this.data.uploadForm;
    uploadForm[field] = value;
    this.setData({ uploadForm });
  },

  toggleTag: function (e) {
    const tag = e.currentTarget.dataset.tag;
    const uploadForm = this.data.uploadForm;
    const index = uploadForm.tags.indexOf(tag);
    
    if (index > -1) {
      uploadForm.tags.splice(index, 1);
    } else {
      uploadForm.tags.push(tag);
    }
    
    this.setData({ uploadForm });
  },

  toggleFavorite: function (e) {
    const that = this;
    const id = e.currentTarget.dataset.id;
    const item = that.data.clothes.find(c => c.id === id);
    
    app.request({
      url: `/clothes/${id}`,
      method: 'PUT',
      data: {
        favorite: !item.favorite
      }
    }).then(res => {
      that.loadClothes();
    }).catch(err => {
      console.error('更新失败:', err);
    });
  },

  deleteClothing: function (e) {
    const that = this;
    const id = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这件衣物吗？',
      success: function (res) {
        if (res.confirm) {
          app.request({
            url: `/clothes/${id}`,
            method: 'DELETE'
          }).then(() => {
            wx.showToast({
              title: '删除成功',
              icon: 'success'
            });
            that.loadClothes();
          }).catch(err => {
            console.error('删除失败:', err);
          });
        }
      }
    });
  },

  previewImage: function (e) {
    const url = e.currentTarget.dataset.url;
    wx.previewImage({
      urls: [url]
    });
  },

  goToShopping: function (e) {
    const item = e.currentTarget.dataset.item;
    const url = item.shopping_link || `https://s.taobao.com/search?q=${item.subcategory}+${item.color}+${item.style}`;
    
    wx.navigateTo({
      url: `/pages/webview/webview?url=${encodeURIComponent(url)}`
    });
  }
});
