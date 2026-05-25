// pages/bag/bag.js
const request = require('../../utils/request');
const { getCrop } = require('../../utils/crops');

Page({
  data: {
    items: [],
    loading: true,
  },

  onLoad() { this.loadBag(); },

  async loadBag() {
    this.setData({ loading: true });
    try {
      const res = await request.get('/farm/inventory');
      const items = (res.items || []).map(item => {
        const cropDef = getCrop(item.item_id);
        return { ...item, cropDef };
      });
      this.setData({ items, loading: false });
    } catch (err) { this.setData({ loading: false }); }
  },

  async onSellItem(e) {
    const { itemid, qty } = e.currentTarget.dataset;
    wx.showModal({
      title: '确认出售',
      content: `出售全部 ${qty} 个?`,
      success: async (res) => {
        if (res.confirm) {
          try {
            await request.post('/farm/sell-inventory', { item_id: itemid, quantity: qty });
            wx.showToast({ title: '出售成功!', icon: 'success' });
            this.loadBag();
          } catch (err) { /* handled */ }
        }
      }
    });
  },
});
