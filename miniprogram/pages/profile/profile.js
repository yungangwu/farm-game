// pages/profile/profile.js
const request = require('../../utils/request');

Page({
  data: {
    userInfo: null,
    level: 1,
    exp: 0,
    expMax: 100,
    coins: 0,
    diamonds: 0,
    signinDays: 0,
    signinToday: false,
    signinRewards: [],
    achievements: [],
    loading: true,
  },

  onLoad() { this.loadData(); },
  onShow() { this.loadData(); },

  async loadData() {
    this.setData({ loading: true });
    try {
      const [userRes, signinRes, achievementRes] = await Promise.all([
        request.get('/auth/me'),
        request.get('/economy/signin/status'),
        request.get('/leaderboard/achievements'),
      ]);

      const signin = signinRes;
      const signinRewards = [];
      const dayRewards = [10, 20, 30, 50, 80, 100, 200];
      for (let i = 0; i < 7; i++) {
        signinRewards.push({
          day: i + 1,
          reward: dayRewards[i],
          claimed: (signin.consecutive_days || 0) >= (i + 1),
          today: (signin.consecutive_days || 0) === i,
        });
      }

      this.setData({
        userInfo: userRes,
        level: userRes.level,
        exp: userRes.experience,
        coins: userRes.coins,
        diamonds: userRes.diamonds,
        signinDays: signin.consecutive_days || 0,
        signinToday: signin.today_signed || false,
        signinRewards,
        achievements: achievementRes.achievements || [],
        loading: false,
      });
    } catch (err) {
      this.setData({ loading: false });
    }
  },

  // 签到
  async onSignin() {
    if (this.data.signinToday) {
      wx.showToast({ title: '今日已签到', icon: 'none' });
      return;
    }
    try {
      const res = await request.post('/economy/signin');
      wx.showToast({ title: `签到成功! +${res.reward}🪙`, icon: 'success' });
      this.loadData();
    } catch (err) { /* handled */ }
  },

  // 跳转排行榜
  goRank() {
    wx.navigateTo({ url: '/pages/rank/rank' });
  },

  // 跳转背包
  goBag() {
    wx.navigateTo({ url: '/pages/bag/bag' });
  },

  // 编辑头像昵称
  async onUpdateProfile() {
    try {
      const { getUserProfile } = require('../../utils/auth');
      await getUserProfile();
      wx.showToast({ title: '更新成功', icon: 'success' });
      this.loadData();
    } catch (err) {
      wx.showToast({ title: '未授权', icon: 'none' });
    }
  },

  // 土地管理
  goLandManage() {
    wx.showModal({
      title: '土地管理',
      content: `当前等级: Lv.${this.data.level}\n已解锁土地: ${Math.min(24, 6 + this.data.level)}块\n\n升级可解锁更多土地!`,
      showCancel: false,
    });
  },
});
