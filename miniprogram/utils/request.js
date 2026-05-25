// utils/request.js - 网络请求封装
const app = getApp();

const BASE_URL = ''; // 使用app.serverUrl，留空由拦截器注入

/**
 * 封装wx.request
 * 自动携带token、统一错误处理
 */
const request = (method, url, data, options = {}) => {
  return new Promise((resolve, reject) => {
    const serverUrl = app.globalData.serverUrl;
    const token = app.globalData.token;

    wx.request({
      url: serverUrl + url,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : '',
        ...options.header
      },
      success(res) {
        if (res.statusCode === 200) {
          resolve(res.data);
        } else if (res.statusCode === 401) {
          // token过期，重新登录
          app.autoLogin().then(() => {
            // 重试一次
            return request(method, url, data, options);
          }).then(resolve).catch(reject);
        } else {
          const msg = res.data?.detail || res.data?.message || `请求失败(${res.statusCode})`;
          wx.showToast({ title: msg, icon: 'none' });
          reject(new Error(msg));
        }
      },
      fail(err) {
        wx.showToast({ title: '网络错误', icon: 'none' });
        reject(err);
      }
    });
  });
};

const get = (url, params) => {
  if (params) {
    const qs = Object.entries(params)
      .filter(([_, v]) => v !== undefined && v !== null)
      .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
      .join('&');
    if (qs) url += `?${qs}`;
  }
  return request('GET', url);
};

const post = (url, data) => request('POST', url, data);

const put = (url, data) => request('PUT', url, data);

const del = (url) => request('DELETE', url);

module.exports = { get, post, put, del, request };
