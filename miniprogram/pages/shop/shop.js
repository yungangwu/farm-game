// pages/shop/shop.js
const app = getApp();
const request = require('../../utils/request');
const { getCropList } = require('../../utils/crops');

Page({
  data: {
    activeTab: 'seeds', // seeds | tools | decor
    seeds: [],
    level: 1,
    coins: 1000,
    loading: true,
  },

  onLoad() {
    this.loadData();
  },

  onShow() {
    this.loadData();
  },

  async loadData() {
    this.setData({ loading: true });
    try {
      const userRes = await request.get('/auth/me');
      const seeds = getCropList(userRes.level);
      this.setData({
        level: userRes.level,
        coins: userRes.coins,
        seeds,
        loading: false,
      });
    } catch (err) {
      this.setData({ loading: false });
    }
  },

  onTabChange(e) {
    this.setData({ activeTab: e.currentTarget.dataset.tab });
  },

  async onBuySeed(e) {
    const { cropid, price } = e.currentTarget.dataset;
    if (this.data.coins < price) {
      wx.showToast({ title: '金币不足', icon: 'none' });
      return;
    }
    wx.showModal({
      title: '确认购买',
      content: `花费 ${price} 🪙 购买种子?`,
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '购买中...' });
          try {
            await request.post('/shop/buy', { item_type: 'seed', item_id: cropid, quantity: 1 });
            wx.hideLoading();
            wx.showToast({ title: '购买成功!', icon: 'success' });
            this.loadData();
          } catch (err) { wx.hideLoading(); }
        }
      }
    });
  },

  // 切到背包页
  goBag() {
    wx.navigateTo({ url: '/pages/bag/bag' });
  },
});
