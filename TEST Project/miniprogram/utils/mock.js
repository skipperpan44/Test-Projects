// 离线演示数据：用于无后端时的页面渲染
const demoStations = [
  {
    id: 1,
    name: "虹桥自助洗车站",
    address: "上海市长宁区虹桥路 123 号",
    latitude: 31.2015,
    longitude: 121.4087,
    open_hours: "00:00-24:00",
    phone: "400-123-8888",
    tags: "24H,自助,泡沫,吸尘",
    cover_image: "",
    rating: 4.6,
    available_bays: 2,
    distance_km: 3.2,
    bays: [
      { id: 11, code: "A1", status: "idle" },
      { id: 12, code: "A2", status: "busy" },
      { id: 13, code: "A3", status: "idle" },
      { id: 14, code: "A4", status: "maintenance" }
    ],
    packages: [
      { id: 101, name: "极速冲洗", price: 12.0, duration_minutes: 10, description: "快速清洁" },
      { id: 102, name: "标准洗护", price: 22.0, duration_minutes: 20, description: "含泡沫和水蜡" },
      { id: 103, name: "深度养护", price: 36.0, duration_minutes: 30, description: "含轮毂清洁" }
    ]
  },
  {
    id: 2,
    name: "徐汇滨江洗车站",
    address: "上海市徐汇区龙腾大道 88 号",
    latitude: 31.1886,
    longitude: 121.4571,
    open_hours: "00:00-24:00",
    phone: "400-123-8888",
    tags: "24H,自助,泡沫,吸尘",
    cover_image: "",
    rating: 4.5,
    available_bays: 3,
    distance_km: 5.1,
    bays: [
      { id: 21, code: "B1", status: "idle" },
      { id: 22, code: "B2", status: "idle" },
      { id: 23, code: "B3", status: "busy" }
    ],
    packages: [
      { id: 201, name: "极速冲洗", price: 12.0, duration_minutes: 10, description: "快速清洁" },
      { id: 202, name: "标准洗护", price: 22.0, duration_minutes: 20, description: "含泡沫和水蜡" },
      { id: 203, name: "深度养护", price: 36.0, duration_minutes: 30, description: "含轮毂清洁" }
    ]
  }
];

// 演示订单数据
const demoOrders = [
  {
    id: 9001,
    station: demoStations[0],
    package: demoStations[0].packages[1],
    bay: demoStations[0].bays[0],
    amount: 22.0,
    status: "completed",
    created_at: "2026-03-13T08:00:00Z"
  }
];

// 演示收藏数据
const demoFavorites = [
  {
    id: 3001,
    station: demoStations[0],
    created_at: "2026-03-13T07:00:00Z"
  }
];

function matchStation(id) {
  return demoStations.find((item) => String(item.id) === String(id));
}

// 根据请求路径/方法返回 mock 数据
function mockResponse(url, method, data) {
  if (url.startsWith("/stations")) {
    const parts = url.split("/");
    if (parts.length === 3 && parts[2]) {
      const station = matchStation(parts[2]);
      return station || demoStations[0];
    }
    return demoStations;
  }

  if (url.startsWith("/orders")) {
    if (method === "POST") {
      return {
        id: 9002,
        station: demoStations[0],
        package: demoStations[0].packages[0],
        bay: demoStations[0].bays[0],
        amount: 12.0,
        status: data && data.pay_now ? "paid" : "pending",
        created_at: new Date().toISOString()
      };
    }
    return demoOrders;
  }

  if (url.startsWith("/favorites")) {
    if (method === "POST") {
      return demoFavorites[0];
    }
    return demoFavorites;
  }

  if (url.startsWith("/feedback")) {
    return { id: 1, status: "ok" };
  }

  return {};
}

module.exports = {
  mockResponse
};