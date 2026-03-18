const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    orders: []
  },
  onShow() {
    if (!requireAuth()) {
      this.setData({ orders: [] });
      return;
    }
    this.fetchOrders();
  },
  fetchOrders() {
    request({ url: "/orders" })
      .then((data) => {
        const active = data.filter((item) => ["pending", "paid", "running"].includes(item.status));
        this.setData({ orders: active });
      })
      .catch(() => {
        this.setData({ orders: [] });
      });
  },
  startOrder(e) {
    const id = e.currentTarget.dataset.id;
    request({ url: `/orders/${id}/start`, method: "POST" })
      .then(() => {
        wx.showToast({ title: "已启动", icon: "success" });
        this.fetchOrders();
      })
      .catch(() => {
        wx.showToast({ title: "启动失败", icon: "none" });
      });
  },
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/order_detail/order_detail?id=${id}` });
  },
  goHistory() {
    wx.navigateTo({ url: "/pages/order_history/order_history" });
  }
});