const { request } = require("./utils/api");
const { shouldUseOffline, safeGetAppId } = require("./utils/config");

App({
  globalData: {
    user: null
  },
  onLaunch() {
    const appId = safeGetAppId();
    const offline = shouldUseOffline(appId);
    if (offline) {
      wx.setStorageSync("token", "demo-token");
      const demoUser = { profile: { nickname: "演示用户", openid: "openid_demo" } };
      wx.setStorageSync("user", demoUser);
      this.globalData.user = demoUser;
      return;
    }

    const token = wx.getStorageSync("token");
    const user = wx.getStorageSync("user");
    if (token && user && token !== "demo-token") {
      this.globalData.user = user;
      return;
    }

    wx.removeStorageSync("token");
    wx.removeStorageSync("user");
    wx.reLaunch({ url: "/pages/login/login" });
  },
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
            // ignore
          });
      }
    });
  }
});