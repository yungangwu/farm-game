// pages/friends/friends.js
const request = require('../../utils/request');

Page({
  data: {
    friends: [],
    notifications: [],
    activeTab: 'friends', // friends | notify
    loading: true,
  },

  onLoad() { this.loadData(); },
  onShow() { this.loadData(); },
  onPullDownRefresh() {
    this.loadData().then(() => wx.stopPullDownRefresh());
  },

  async loadData() {
    this.setData({ loading: true });
    try {
      const [friendsRes, notifyRes] = await Promise.all([
        request.get('/social/friends'),
        request.get('/social/notifications'),
      ]);
      this.setData({
        friends: friendsRes.friends || [],
        notifications: notifyRes.notifications || [],
        loading: false,
      });
    } catch (err) { this.setData({ loading: false }); }
  },

  onTabChange(e) {
    this.setData({ activeTab: e.currentTarget.dataset.tab });
  },

  // 访问好友农场
  async onVisitFriend(e) {
    const { friendid } = e.currentTarget.dataset;
    wx.showLoading({ title: '进入农场...' });
    try {
      const res = await request.get(`/social/visit/${friendid}`);
      wx.hideLoading();
      // 跳转到好友农场查看（复用index页，传参区分）
      wx.navigateTo({ url: `/pages/index/index?friend_id=${friendid}` });
    } catch (err) { wx.hideLoading(); }
  },

  // 偷菜
  async onStealCrop(e) {
    const { friendid, plotid } = e.currentTarget.dataset;
    wx.showLoading({ title: '偷菜中...' });
    try {
      const res = await request.post('/social/steal', {
        friend_id: friendid,
        plot_id: plotid,
      });
      wx.hideLoading();
      if (res.stolen) {
        wx.showToast({ title: `偷到${res.crop_name}!`, icon: 'success' });
        this.loadData();
      } else {
        wx.showToast({ title: res.message || '偷菜失败', icon: 'none' });
      }
    } catch (err) { wx.hideLoading(); }
  },

  // 添加好友
  onAddFriend() {
    wx.showModal({
      title: '添加好友',
      editable: true,
      placeholderText: '输入好友昵称或ID',
      success: async (res) => {
        if (res.confirm && res.content) {
          try {
            await request.post('/social/add-friend', { keyword: res.content });
            wx.showToast({ title: '已发送请求', icon: 'success' });
          } catch (err) { /* handled */ }
        }
      }
    });
  },
});
