// API 基础地址（真机调试请改为本机局域网 IP）
const BASE_URL = "http://127.0.0.1:8000/api";

// 离线演示开关
const DEMO_OFFLINE_AUTO = false;   // 自动检测（如 touristappid / 获取不到 appId）
const DEMO_OFFLINE_FORCE = false;  // 强制离线
const DEMO_OFFLINE_DISABLE = false; // 强制在线

// 安全获取 appId（游客模式可能抛异常）
function safeGetAppId() {
  try {
    if (wx.getAccountInfoSync) {
      return wx.getAccountInfoSync().miniProgram.appId || "";
    }
  } catch (e) {
    return "";
  }
  return "";
}

// 判断是否走离线 mock 数据
function shouldUseOffline(appId) {
  if (DEMO_OFFLINE_FORCE) return true;
  if (DEMO_OFFLINE_DISABLE) return false;
  if (!DEMO_OFFLINE_AUTO) return false;
  return appId === "touristappid" || !appId;
}

module.exports = {
  BASE_URL,
  DEMO_OFFLINE_AUTO,
  DEMO_OFFLINE_FORCE,
  DEMO_OFFLINE_DISABLE,
  safeGetAppId,
  shouldUseOffline
};