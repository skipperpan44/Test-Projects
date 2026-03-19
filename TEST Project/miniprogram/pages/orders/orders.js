const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    orders: [] // 仅展示进行中的订单
  },
  onShow() {
    // 登录拦截：未登录时不加载数据
    if (!requireAuth()) {
      this.setData({ orders: [] });
      return;
    }
    this.fetchOrders();
  },
  // 获取订单列表并过滤“活跃订单”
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
  // 启动洗车（演示流程）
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
  // 进入订单详情
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/order_detail/order_detail?id=${id}` });
  },
  // 进入历史订单
  goHistory() {
    wx.navigateTo({ url: "/pages/order_history/order_history" });
  }
});