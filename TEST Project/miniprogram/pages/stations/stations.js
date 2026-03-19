const { request } = require("../../utils/api");

Page({
  data: {
    stations: [],
    latitude: 31.2304,  // 默认上海坐标（定位失败时使用）
    longitude: 121.4737,
    markers: [],        // 地图标记点
    sort: "distance"    // 排序方式：distance/rating/available
  },
  onLoad() {
    this.getLocation();
  },
  // 获取用户定位
  getLocation() {
    wx.getLocation({
      type: "gcj02",
      success: (res) => {
        this.setData({ latitude: res.latitude, longitude: res.longitude });
        this.fetchStations();
      },
      fail: () => {
        // 定位失败时仍可加载站点列表
        this.fetchStations();
      }
    });
  },
  // 拉取站点列表，并生成地图 markers
  fetchStations() {
    const { latitude, longitude, sort } = this.data;
    request({
      url: `/stations?lat=${latitude}&lng=${longitude}&sort=${sort}`
    })
      .then((data) => {
        const markers = data.map((item) => ({
          id: item.id,
          latitude: item.latitude,
          longitude: item.longitude,
          title: item.name,
          width: 28,
          height: 28
        }));
        this.setData({ stations: data, markers });
      })
      .catch(() => {
        this.setData({ stations: [], markers: [] });
      });
  },
  // 切换排序规则
  changeSort(e) {
    const sort = e.currentTarget.dataset.sort;
    this.setData({ sort });
    this.fetchStations();
  },
  // 点击地图标记进入详情
  onMarkerTap(e) {
    const id = e.detail.markerId;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  },
  // 点击列表项进入详情
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  }
});