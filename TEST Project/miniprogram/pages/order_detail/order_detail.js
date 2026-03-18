const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    order: null,
    loading: false
  },
  onLoad(options) {
    const id = options.id;
    if (!requireAuth(`/pages/order_detail/order_detail?id=${id}`)) return;
    this.fetchOrder(id);
  },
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