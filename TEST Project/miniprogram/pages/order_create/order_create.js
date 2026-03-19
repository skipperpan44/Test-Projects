const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    station: null,
    package: null,
    bayId: null,
    creating: false
  },
  onLoad(options) {
    const stationId = options.station_id;
    const packageId = options.package_id;
    const bayId = options.bay_id || null;
    const redirectUrl = `/pages/order_create/order_create?station_id=${stationId}&package_id=${packageId}&bay_id=${bayId || ""}`;
    // 下单页需要登录
    if (!requireAuth(redirectUrl)) return;
    this.setData({ bayId });
    this.fetchStation(stationId, packageId);
  },
  // 拉取站点详情与指定套餐信息
  fetchStation(stationId, packageId) {
    request({ url: `/stations/${stationId}` })
      .then((data) => {
        const pkg = (data.packages || []).find((item) => String(item.id) === String(packageId));
        this.setData({ station: data, package: pkg });
      })
      .catch(() => {
        this.setData({ station: null, package: null });
      });
  },
  // 创建订单（payNow=true 模拟支付并启动）
  createOrder(payNow) {
    const { station, package: pkg, bayId } = this.data;
    if (!station || !pkg) {
      wx.showToast({ title: "信息不完整", icon: "none" });
      return;
    }
    this.setData({ creating: true });
    request({
      url: "/orders",
      method: "POST",
      data: {
        station_id: station.id,
        package_id: pkg.id,
        bay_id: bayId || null,
        pay_now: payNow
      }
    })
      .then((order) => {
        // 若选择“支付并启动”，则调用启动接口
        if (payNow) {
          return request({ url: `/orders/${order.id}/start`, method: "POST" });
        }
        return order;
      })
      .then(() => {
        wx.showToast({ title: payNow ? "支付并启动成功" : "下单成功", icon: "success" });
        wx.switchTab({ url: "/pages/orders/orders" });
      })
      .catch(() => {
        wx.showToast({ title: "下单失败", icon: "none" });
      })
      .finally(() => {
        this.setData({ creating: false });
      });
  },
  payAndStart() {
    this.createOrder(true);
  },
  justOrder() {
    this.createOrder(false);
  }
});