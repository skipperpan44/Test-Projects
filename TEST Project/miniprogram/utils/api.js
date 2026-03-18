const { BASE_URL, safeGetAppId, shouldUseOffline } = require("./config");
const { mockResponse } = require("./mock");
const { requireAuth } = require("./auth");

function request({ url, method = "GET", data = {}, header = {} }) {
  const token = wx.getStorageSync("token");
  const authHeader = token ? { Authorization: "Token " + token } : {};

  return new Promise((resolve, reject) => {
    const appId = safeGetAppId();
    const offline = shouldUseOffline(appId);

    if (offline) {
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