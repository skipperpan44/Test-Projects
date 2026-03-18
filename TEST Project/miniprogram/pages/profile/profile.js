const { request } = require("../../utils/api");
const { requireAuth, isLoggedIn, logout } = require("../../utils/auth");

Page({
  data: {
    user: null,
    favorites: []
  },
  onShow() {
    if (!requireAuth()) return;
    const app = getApp();
    this.setData({ user: app.globalData.user });
    this.fetchFavorites();
  },
  fetchFavorites() {
    request({ url: "/favorites" })
      .then((data) => {
        this.setData({ favorites: data });
      })
      .catch(() => {
        this.setData({ favorites: [] });
      });
  },
  goFeedback() {
    wx.navigateTo({ url: "/pages/feedback/feedback" });
  },
  goStation(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  },
  onAvatarTap() {
    if (!isLoggedIn()) {
      requireAuth("/pages/profile/profile");
      return;
    }
    wx.showActionSheet({
      itemList: ["退出登录", "切换账号"],
      success: (res) => {
        if (res.tapIndex === 0) {
          logout("/pages/home/home");
          return;
        }
        if (res.tapIndex === 1) {
          logout("/pages/login/login");
        }
      }
    });
  },
  goHistory() {
    wx.navigateTo({ url: "/pages/order_history/order_history" });
  }
});