// pages/rank/rank.js
const request = require('../../utils/request');

Page({
  data: {
    activeTab: 'coins', // coins | level | friends
    rankings: [],
    myRank: null,
    loading: true,
  },

  onLoad() { this.loadData(); },
  onPullDownRefresh() {
    this.loadData().then(() => wx.stopPullDownRefresh());
  },

  async loadData() {
    this.setData({ loading: true });
    try {
      const res = await request.get(`/leaderboard/${this.data.activeTab}`);
      const rankings = (res.rankings || []).map((item, index) => ({
        ...item,
        rank: index + 1,
        medal: index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : '',
      }));
      this.setData({ rankings, myRank: res.my_rank || null, loading: false });
    } catch (err) { this.setData({ loading: false }); }
  },

  onTabChange(e) {
    this.setData({ activeTab: e.currentTarget.dataset.tab });
    this.loadData();
  },
});
