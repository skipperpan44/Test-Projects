const { request } = require("../../utils/api");

Page({
  data: {
    // 首页轮播图列表
    banners: [
      "/assets/banners/banner-1.jpg",
      "/assets/banners/banner-2.jpg",
      "/assets/banners/banner-3.jpg"
    ],
    // 推荐站点列表（取前 4 条）
    stations: []
  },
  onLoad() {
    this.fetchStations();
  },
  // 拉取站点列表并截取前 4 条作为推荐
  fetchStations() {
    request({ url: "/stations" })
      .then((data) => {
        this.setData({ stations: data.slice(0, 4) });
      })
      .catch(() => {
        this.setData({ stations: [] });
      });
  },
  // 进入站点页
  goStations() {
    wx.switchTab({ url: "/pages/stations/stations" });
  },
  // 进入订单页
  goOrders() {
    wx.switchTab({ url: "/pages/orders/orders" });
  },
  // 扫码启动（演示流程）
  scanStart() {
    wx.scanCode({
      success: () => {
        wx.showToast({ title: "扫码成功，选择站点", icon: "none" });
        this.goStations();
      },
      fail: () => {
        wx.showToast({ title: "扫码取消", icon: "none" });
      }
    });
  },
  // 进入站点详情
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  }
});