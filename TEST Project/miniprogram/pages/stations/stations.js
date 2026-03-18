const { request } = require("../../utils/api");

Page({
  data: {
    stations: [],
    latitude: 31.2304,
    longitude: 121.4737,
    markers: [],
    sort: "distance"
  },
  onLoad() {
    this.getLocation();
  },
  getLocation() {
    wx.getLocation({
      type: "gcj02",
      success: (res) => {
        this.setData({ latitude: res.latitude, longitude: res.longitude });
        this.fetchStations();
      },
      fail: () => {
        this.fetchStations();
      }
    });
  },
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
  changeSort(e) {
    const sort = e.currentTarget.dataset.sort;
    this.setData({ sort });
    this.fetchStations();
  },
  onMarkerTap(e) {
    const id = e.detail.markerId;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  },
  goDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/station_detail/station_detail?id=${id}` });
  }
});
