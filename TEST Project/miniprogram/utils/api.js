const { BASE_URL, safeGetAppId, shouldUseOffline } = require("./config");
const { mockResponse } = require("./mock");
const { requireAuth } = require("./auth");

/**
 * 统一请求封装：
 * - 自动拼接 BASE_URL
 * - 自动附加 Token
 * - 离线模式走 mock 数据
 * - 401/403 时触发登录拦截
 */
function request({ url, method = "GET", data = {}, header = {} }) {
  const token = wx.getStorageSync("token");
  const authHeader = token ? { Authorization: "Token " + token } : {};

  return new Promise((resolve, reject) => {
    const appId = safeGetAppId();
    const offline = shouldUseOffline(appId);

    if (offline) {
      // 离线演示：直接返回 mock 数据
      resolve(mockResponse(url, method, data));
      return;
    }

    wx.request({
      url: BASE_URL + url,
      method,
      data,
      header: { ...authHeader, ...header },
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data);
          return;
        }
        // 登录过期：清理本地并跳转登录页
        if (res.statusCode === 401 || res.statusCode === 403) {
          wx.removeStorageSync("token");
          wx.removeStorageSync("user");
          try {
            getApp().globalData.user = null;
          } catch (e) {
            // ignore
          }
          requireAuth();
        }
        reject(res.data || { detail: "Request failed" });
      },
      fail: (err) => {
        reject(err);
      }
    });
  });
}

module.exports = {
  request
};