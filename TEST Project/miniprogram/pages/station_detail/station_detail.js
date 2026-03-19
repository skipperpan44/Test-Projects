const { request } = require("../../utils/api");
const { isLoggedIn, requireAuth } = require("../../utils/auth");

Page({
  data: {
    station: null,          // 当前站点详情
    selectedPackageId: null, // 选中的套餐
    selectedBayId: null      // 选中的工位（可为空）
  },
  onLoad(options) {
    const id = options.id;
    this.fetchStation(id);
  },
  // 获取站点详情（包含工位与套餐）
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
  // 选择套餐
  selectPackage(e) {
    this.setData({ selectedPackageId: e.currentTarget.dataset.id });
  },
  // 选择工位（仅空闲可选）
  selectBay(e) {
    const { id, status } = e.currentTarget.dataset;
    if (status !== "idle") {
      wx.showToast({ title: "该工位不可用", icon: "none" });
      return;
    }
    this.setData({ selectedBayId: id });
  },
  // 进入下单页（未登录会被拦截）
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