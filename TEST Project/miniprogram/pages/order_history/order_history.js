const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

function getDeleteKey(userId) {
  return `order_history_deleted_${userId || "guest"}`;
}

Page({
  data: {
    orders: [],
    manageMode: false,
    selectedIds: [],
    userId: null
  },
  onShow() {
    if (!requireAuth("/pages/order_history/order_history")) {
      this.setData({ orders: [] });
      return;
    }
    const user = wx.getStorageSync("user");
    const userId = user && user.id ? user.id : "guest";
    this.setData({ userId });
    this.fetchOrders();
  },
  fetchOrders() {
    request({ url: "/orders" })
      .then((data) => {
        const history = data.filter((item) => item.status === "completed" || item.status === "canceled");
        const deletedIds = wx.getStorageSync(getDeleteKey(this.data.userId)) || [];
        const filtered = history.filter((item) => deletedIds.indexOf(item.id) === -1);
        this.setData({ orders: filtered });
      })
      .catch(() => {
        this.setData({ orders: [] });
      });
  },
  toggleManage() {
    this.setData({ manageMode: !this.data.manageMode, selectedIds: [] });
  },
  onSelectChange(e) {
    this.setData({ selectedIds: e.detail.value.map((v) => Number(v)) });
  },
  deleteSelected() {
    const { selectedIds, userId } = this.data;
    if (!selectedIds.length) {
      wx.showToast({ title: "请选择订单", icon: "none" });
      return;
    }
    const key = getDeleteKey(userId);
    const existing = wx.getStorageSync(key) || [];
    const merged = Array.from(new Set(existing.concat(selectedIds)));
    wx.setStorageSync(key, merged);
    this.setData({ selectedIds: [] });
    this.fetchOrders();
  },
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/order_detail/order_detail?id=${id}` });
  }
});