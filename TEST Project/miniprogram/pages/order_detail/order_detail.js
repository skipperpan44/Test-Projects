const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    order: null,
    loading: false
  },
  onLoad(options) {
    const id = options.id;
    // 订单详情需要登录
    if (!requireAuth(`/pages/order_detail/order_detail?id=${id}`)) return;
    this.fetchOrder(id);
  },
  // 拉取订单详情
  fetchOrder(id) {
    this.setData({ loading: true });
    request({ url: `/orders/${id}` })
      .then((data) => {
        this.setData({ order: data });
      })
      .catch(() => {
        this.setData({ order: null });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },
  // 退订订单（pending/paid）
  cancelOrder() {
    const { order } = this.data;
    if (!order) return;
    request({ url: `/orders/${order.id}/cancel`, method: "POST" })
      .then((data) => {
        this.setData({ order: data });
        wx.showToast({ title: "已退订", icon: "success" });
      })
      .catch(() => {
        wx.showToast({ title: "退订失败", icon: "none" });
      });
  },
  // 结算订单（running）
  completeOrder() {
    const { order } = this.data;
    if (!order) return;
    request({ url: `/orders/${order.id}/complete`, method: "POST" })
      .then((data) => {
        this.setData({ order: data });
        wx.showToast({ title: "已结算", icon: "success" });
      })
      .catch(() => {
        wx.showToast({ title: "结算失败", icon: "none" });
      });
  }
});