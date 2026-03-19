const { request } = require("../../utils/api");
const { navigateAfterLogin, isLoggedIn } = require("../../utils/auth");

Page({
  data: {
    redirect: "", // 登录成功后的回跳地址
    phone: "",    // 手机号
    code: "",     // 验证码
    sending: false // 是否正在请求验证码
  },

  onLoad(options) {
    // 接收登录拦截传递的 redirect 参数
    this.setData({ redirect: options.redirect || "" });
  },

  onShow() {
    // 已登录则直接回跳
    if (isLoggedIn()) {
      navigateAfterLogin(this.data.redirect);
    }
  },

  onPhoneInput(e) {
    this.setData({ phone: e.detail.value });
  },

  onCodeInput(e) {
    this.setData({ code: e.detail.value });
  },

  // 获取验证码（演示版：后端打印验证码到控制台）
  requestCode() {
    const { phone } = this.data;
    if (!phone || phone.length < 6) {
      wx.showToast({ title: "请输入手机号", icon: "none" });
      return;
    }
    this.setData({ sending: true });
    request({
      url: "/auth/sms/request",
      method: "POST",
      data: { phone }
    })
      .then(() => {
        wx.showToast({ title: "验证码已生成", icon: "success" });
      })
      .catch((err) => {
        wx.showToast({ title: err && err.detail ? err.detail : "获取失败", icon: "none" });
      })
      .finally(() => {
        this.setData({ sending: false });
      });
  },

  // 提交登录
  login() {
    const { phone, code } = this.data;
    if (!phone || phone.length < 6) {
      wx.showToast({ title: "请输入手机号", icon: "none" });
      return;
    }
    if (!code || code.length < 4) {
      wx.showToast({ title: "请输入验证码", icon: "none" });
      return;
    }
    request({
      url: "/auth/sms/login",
      method: "POST",
      data: { phone, code }
    })
      .then((data) => {
        // 登录成功：写入本地缓存并跳转
        wx.setStorageSync("token", data.token);
        wx.setStorageSync("user", data.user);
        getApp().globalData.user = data.user;
        navigateAfterLogin(this.data.redirect);
      })
      .catch((err) => {
        wx.showToast({ title: err && err.detail ? err.detail : "登录失败", icon: "none" });
      });
  }
});