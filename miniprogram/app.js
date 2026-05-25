// app.js - 快乐农场微信小程序入口
const auth = require('./utils/auth');
const request = require('./utils/request');

App({
  globalData: {
    userInfo: null,
    token: null,
    serverUrl: 'https://your-server.com', // 替换为实际后端地址
    farmData: null,
   isLoggedIn: false
  },

  onLaunch() {
    // 自动登录
    this.autoLogin();
  },

  async autoLogin() {
    try {
      const loginRes = await auth.wxLogin();
      this.globalData.token = loginRes.token;
      this.globalData.userInfo = loginRes.user;
      this.globalData.isLoggedIn = true;

      // 获取农场数据
      await this.loadFarmData();
    } catch (err) {
      console.error('自动登录失败:', err);
      this.globalData.isLoggedIn = false;
    }
  },

  async loadFarmData() {
    try {
      const res = await request.get('/farm/my-farm');
      this.globalData.farmData = res.data;
    } catch (err) {
      console.error('加载农场数据失败:', err);
    }
  },

  // 检查登录状态
  checkLogin() {
    return this.globalData.isLoggedIn && this.globalData.token;
  }
});
