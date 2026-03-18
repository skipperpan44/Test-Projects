const { request } = require("../../utils/api");

Page({
  data: {
    stations: []
  },
  onLoad() {
    this.fetchStations();
  },
  fetchStations() {
    request({ url: "/stations" })
      .then((data) => {
        this.setData({ stations: data.slice(0, 4) });
      })
      .catch(() => {
        this.setData({ stations: [] });
      });
  },
  goStations() {
    wx.switchTab({ url: "/pages/stations/stations" });
  },
  goOrders() {
    wx.switchTab({ url: "/pages/orders/orders" });
  },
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
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  }
});
