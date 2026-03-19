const { request } = require("./utils/api");
const { shouldUseOffline, safeGetAppId } = require("./utils/config");

App({
  // 全局数据：用于页面间共享当前用户
  globalData: {
    user: null
  },

  // 小程序启动入口
  onLaunch() {
    const appId = safeGetAppId();
    const offline = shouldUseOffline(appId);

    // 离线演示模式：写入本地演示账号
    if (offline) {
      wx.setStorageSync("token", "demo-token");
      const demoUser = { profile: { nickname: "演示用户", openid: "openid_demo" } };
      wx.setStorageSync("user", demoUser);
      this.globalData.user = demoUser;
      return;
    }

    // 正常模式：尝试读取本地登录缓存
    const token = wx.getStorageSync("token");
    const user = wx.getStorageSync("user");
    if (token && user && token !== "demo-token") {
      this.globalData.user = user;
      return;
    }

    // 未登录：清理缓存并跳转登录页
    wx.removeStorageSync("token");
    wx.removeStorageSync("user");
    wx.reLaunch({ url: "/pages/login/login" });
  },

  // 微信登录（当前演示版不再使用，保留便于后续扩展）
  login(profile) {
    wx.login({
      success: (res) => {
        if (!res.code) {
          return;
        }
        request({
          url: "/auth/wx-login",
          method: "POST",
          data: {
            code: res.code,
            nickname: profile && profile.nickName ? profile.nickName : "",
            avatar_url: profile && profile.avatarUrl ? profile.avatarUrl : ""
          }
        })
          .then((data) => {
            wx.setStorageSync("token", data.token);
            wx.setStorageSync("user", data.user);
            this.globalData.user = data.user;
          })
          .catch(() => {
            // 微信登录失败时暂不处理（可在此弹 Toast）
          });
      }
    });
  }
});