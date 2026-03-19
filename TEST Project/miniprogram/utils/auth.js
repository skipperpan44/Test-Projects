// Tab 页列表：决定登录后使用 switchTab 还是 redirectTo
const TAB_PAGES = [
  "/pages/home/home",
  "/pages/stations/stations",
  "/pages/orders/orders",
  "/pages/profile/profile"
];

// 判断是否已登录（不包含演示 token）
function isLoggedIn() {
  const token = wx.getStorageSync("token");
  const user = wx.getStorageSync("user");
  if (!token || !user) return false;
  if (token === "demo-token") return false;
  return true;
}

// 获取当前页面完整路径（带查询参数），用于登录后回跳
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

// 登录拦截：未登录则跳转登录页
function requireAuth(redirectUrl) {
  if (isLoggedIn()) return true;
  const target = encodeURIComponent(redirectUrl || getCurrentFullPath());
  wx.navigateTo({ url: `/pages/login/login?redirect=${target}` });
  return false;
}

// 退出登录/切换账号：清空缓存并跳转登录页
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

// 登录完成后的回跳逻辑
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