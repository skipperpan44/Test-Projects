const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

// 按用户区分的“本地删除记录”存储 key
function getDeleteKey(userId) {
  return `order_history_deleted_${userId || "guest"}`;
}

Page({
  data: {
    orders: [],
    manageMode: false, // 是否进入管理模式（可勾选删除）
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
  // 获取历史订单（仅 completed/canceled），并过滤本地删除记录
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
  // 进入/退出管理模式
  toggleManage() {
    this.setData({ manageMode: !this.data.manageMode, selectedIds: [] });
  },
  // 勾选变化
  onSelectChange(e) {
    this.setData({ selectedIds: e.detail.value.map((v) => Number(v)) });
  },
  // 删除：仅在本地隐藏（不删除数据库）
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
  // 进入详情页
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/order_detail/order_detail?id=${id}` });
  }
});