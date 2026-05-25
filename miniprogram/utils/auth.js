// utils/auth.js - 微信登录封装
const request = require('./request');

/**
 * 微信登录流程:
 * 1. wx.login() 获取 code
 * 2. 发送 code 到后端
 * 3. 后端调用微信JSAPI换取 openid/session_key
 * 4. 返回 JWT token + 用户信息
 */
async function wxLogin() {
  // 1. 获取微信登录code
  const loginRes = await new Promise((resolve, reject) => {
    wx.login({
      success: resolve,
      fail: reject
    });
  });

  if (!loginRes.code) {
    throw new Error('wx.login获取code失败');
  }

  // 2. 发送到后端换取token
  const res = await request.post('/api/v1/auth/wx-login', {
    code: loginRes.code
  });

  // 3. 缓存token
  wx.setStorageSync('token', res.token);
  wx.setStorageSync('userInfo', res.user);

  return res;
}

/**
 * 获取用户信息（头像昵称）
 */
async function getUserProfile() {
  const profileRes = await new Promise((resolve, reject) => {
    wx.getUserProfile({
      desc: '用于展示农场主人信息',
      success: resolve,
      fail: reject
    });
  });

  // 更新到后端
  await request.put('/api/v1/user/profile', {
    nickname: profileRes.userInfo.nickName,
    avatar_url: profileRes.userInfo.avatarUrl
  });

  // 更新本地
  const userInfo = profileRes.userInfo;
  wx.setStorageSync('userInfo', userInfo);
  getApp().globalData.userInfo = userInfo;

  return userInfo;
}

/**
 * 检查是否已登录，未登录则自动登录
 */
async function ensureLogin() {
  const app = getApp();
  if (app.checkLogin()) return true;

  try {
    await wxLogin();
    return true;
  } catch (err) {
    console.error('登录失败:', err);
    return false;
  }
}

/**
 * 退出登录
 */
function logout() {
  wx.removeStorageSync('token');
  wx.removeStorageSync('userInfo');
  const app = getApp();
  app.globalData.token = null;
  app.globalData.userInfo = null;
  app.globalData.isLoggedIn = false;
}

module.exports = { wxLogin, getUserProfile, ensureLogin, logout };
