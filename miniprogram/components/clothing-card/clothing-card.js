// components/clothing-card/clothing-card.js
Component({
  properties: {
    item: {
      type: Object,
      value: {}
    }
  },

  data: {},

  methods: {
    onTap: function() {
      this.triggerEvent('tap', { item: this.properties.item });
    },

    onActionTap: function() {
      // 阻止事件冒泡
    },

    toggleFavorite: function(e) {
      const id = e.currentTarget.dataset.id;
      this.triggerEvent('favorite', { id: id });
    },

    goToShopping: function(e) {
      const url = e.currentTarget.dataset.url;
      this.triggerEvent('shopping', { url: url });
    }
  }
});
