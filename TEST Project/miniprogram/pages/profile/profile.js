const { request } = require("../../utils/api");
const { requireAuth, isLoggedIn, logout } = require("../../utils/auth");

Page({
  data: {
    user: null,
    favorites: []
  },
  onShow() {
    // 我的页面需要登录
    if (!requireAuth()) return;
    const app = getApp();
    this.setData({ user: app.globalData.user });
    this.fetchFavorites();
  },
  // 拉取收藏列表
  fetchFavorites() {
    request({ url: "/favorites" })
      .then((data) => {
        this.setData({ favorites: data });
      })
      .catch(() => {
        this.setData({ favorites: [] });
      });
  },
  // 反馈入口
  goFeedback() {
    wx.navigateTo({ url: "/pages/feedback/feedback" });
  },
  // 进入站点详情
  goStation(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  },
  // 点击头像：退出登录 / 切换账号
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
  // 进入历史订单
  goHistory() {
    wx.navigateTo({ url: "/pages/order_history/order_history" });
  }
});