const { request } = require("../../utils/api");
const { requireAuth } = require("../../utils/auth");

Page({
  data: {
    types: ["general", "equipment", "service", "billing"],
    typeLabels: ["综合", "设备", "服务", "计费"],
    typeIndex: 0,
    content: "",
    contact: ""
  },
  onShow() {
    // 反馈页需要登录
    if (!requireAuth()) return;
  },
  onTypeChange(e) {
    this.setData({ typeIndex: e.detail.value });
  },
  onContentInput(e) {
    this.setData({ content: e.detail.value });
  },
  onContactInput(e) {
    this.setData({ contact: e.detail.value });
  },
  // 提交反馈
  submit() {
    const { types, typeIndex, content, contact } = this.data;
    if (!content) {
      wx.showToast({ title: "请输入反馈内容", icon: "none" });
      return;
    }
    request({
      url: "/feedback",
      method: "POST",
      data: {
        feedback_type: types[typeIndex],
        content,
        contact
      }
    })
      .then(() => {
        wx.showToast({ title: "已提交", icon: "success" });
        wx.navigateBack();
      })
      .catch(() => {
        wx.showToast({ title: "提交失败", icon: "none" });
      });
  }
});