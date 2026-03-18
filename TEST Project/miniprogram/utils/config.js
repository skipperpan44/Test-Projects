const BASE_URL = "http://127.0.0.1:8000/api";
const DEMO_OFFLINE_AUTO = false;
const DEMO_OFFLINE_FORCE = false;
const DEMO_OFFLINE_DISABLE = false;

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