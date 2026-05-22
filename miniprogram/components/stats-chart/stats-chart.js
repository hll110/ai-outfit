// components/stats-chart/stats-chart.js
Component({
  properties: {
    title: {
      type: String,
      value: ''
    },
    subtitle: {
      type: String,
      value: ''
    },
    type: {
      type: String,
      value: 'number' // number, pie, bar, progress
    },
    data: {
      type: Array,
      value: []
    },
    total: {
      type: Number,
      value: 0
    },
    centerLabel: {
      type: String,
      value: ''
    }
  },

  data: {},

  methods: {}
});
