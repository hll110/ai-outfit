// components/outfit-card/outfit-card.js
Component({
  properties: {
    outfit: {
      type: Object,
      value: {}
    }
  },

  data: {},

  methods: {
    onTap: function() {
      this.triggerEvent('tap', { outfit: this.properties.outfit });
    },

    onActionTap: function() {
      // 阻止事件冒泡
    },

    shareOutfit: function(e) {
      const id = e.currentTarget.dataset.id;
      this.triggerEvent('share', { id: id });
    },

    rateOutfit: function(e) {
      const id = e.currentTarget.dataset.id;
      this.triggerEvent('rate', { id: id });
    },

    formatDate: function(dateString) {
      if (!dateString) return '';
      const date = new Date(dateString);
      const now = new Date();
      const diff = now - date;
      
      if (diff < 60000) { // 1分钟内
        return '刚刚';
      } else if (diff < 3600000) { // 1小时内
        return `${Math.floor(diff / 60000)}分钟前`;
      } else if (diff < 86400000) { // 1天内
        return `${Math.floor(diff / 3600000)}小时前`;
      } else if (diff < 604800000) { // 1周内
        return `${Math.floor(diff / 86400000)}天前`;
      } else {
        return `${date.getMonth() + 1}月${date.getDate()}日`;
      }
    }
  }
});
