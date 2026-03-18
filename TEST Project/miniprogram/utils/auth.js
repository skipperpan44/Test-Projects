const TAB_PAGES = [
  "/pages/home/home",
  "/pages/stations/stations",
  "/pages/orders/orders",
  "/pages/profile/profile"
];

function isLoggedIn() {
  const token = wx.getStorageSync("token");
  const user = wx.getStorageSync("user");
  if (!token || !user) return false;
  if (token === "demo-token") return false;
  return true;
}

function getCurrentFullPath() {
  const pages = getCurrentPages();
  if (!pages.length) return "/pages/home/home";
  const current = pages[pages.length - 1];
  const route = current.route ? `/${current.route}` : "/pages/home/home";
  const options = current.options || {};
  const query = Object.keys(options)
    .map((key) => `${key}=${options[key]}`)
    .join("&");
  return query ? `${route}?${query}` : route;
}

function requireAuth(redirectUrl) {
  if (isLoggedIn()) return true;
  const target = encodeURIComponent(redirectUrl || getCurrentFullPath());
  wx.navigateTo({ url: `/pages/login/login?redirect=${target}` });
  return false;
}

function logout(redirect) {
  wx.removeStorageSync("token");
  wx.removeStorageSync("user");
  try {
    getApp().globalData.user = null;
  } catch (e) {
    // ignore
  }
  const target = encodeURIComponent(redirect || "/pages/home/home");
  wx.reLaunch({ url: `/pages/login/login?redirect=${target}` });
}

function navigateAfterLogin(redirect) {
  if (!redirect) {
    wx.switchTab({ url: "/pages/home/home" });
    return;
  }
  const decoded = decodeURIComponent(redirect);
  const pathOnly = decoded.split("?")[0];
  if (TAB_PAGES.includes(pathOnly)) {
    wx.switchTab({ url: pathOnly });
    return;
  }
  wx.redirectTo({ url: decoded });
}

module.exports = {
  isLoggedIn,
  requireAuth,
  logout,
  navigateAfterLogin
};