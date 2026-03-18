const { request } = require("../../utils/api");
const { isLoggedIn, requireAuth } = require("../../utils/auth");

Page({
  data: {
    station: null,
    selectedPackageId: null,
    selectedBayId: null
  },
  onLoad(options) {
    const id = options.id;
    this.fetchStation(id);
  },
  fetchStation(id) {
    request({ url: `/stations/${id}` })
      .then((data) => {
        const firstPackage = data.packages && data.packages.length ? data.packages[0].id : null;
        this.setData({ station: data, selectedPackageId: firstPackage });
      })
      .catch(() => {
        this.setData({ station: null });
      });
  },
  selectPackage(e) {
    this.setData({ selectedPackageId: e.currentTarget.dataset.id });
  },
  selectBay(e) {
    const { id, status } = e.currentTarget.dataset;
    if (status !== "idle") {
      wx.showToast({ title: "该工位不可用", icon: "none" });
      return;
    }
    this.setData({ selectedBayId: id });
  },
  goOrder() {
    const { station, selectedPackageId, selectedBayId } = this.data;
    if (!selectedPackageId) {
      wx.showToast({ title: "请选择套餐", icon: "none" });
      return;
    }
    const params = `station_id=${station.id}&package_id=${selectedPackageId}&bay_id=${selectedBayId || ""}`;
    const targetUrl = `/pages/order_create/order_create?${params}`;
    if (!isLoggedIn()) {
      requireAuth(targetUrl);
      return;
    }
    wx.navigateTo({ url: targetUrl });
  }
});