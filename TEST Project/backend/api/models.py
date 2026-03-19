"""
核心业务模型定义（站点/工位/套餐/订单/收藏/反馈/短信验证码）。
说明：
1) 该文件只负责“数据结构”与“字段语义”，不含业务流程逻辑。
2) 字段中文注释用于帮助快速理解数据含义与上下游使用场景。
"""
from django.db import models
from django.contrib.auth.models import User

class Station(models.Model):
    """自助洗车站点信息（对外展示 + 后台管理）。"""
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    latitude = models.FloatField()
    longitude = models.FloatField()
    # 营业时间字符串，演示版统一用 00:00-24:00
    open_hours = models.CharField(max_length=100, default="00:00-24:00")
    # 联系电话（可选）
    phone = models.CharField(max_length=30, blank=True, default="")
    # 站点标签（逗号分隔）
    tags = models.CharField(max_length=200, blank=True, default="")
    # 站点封面图（可为空，前端会用占位图）
    cover_image = models.URLField(blank=True, default="")
    rating = models.FloatField(default=4.6)
    # 站点是否对外可用（后台停用时前端隐藏）
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class WashBay(models.Model):
    """洗车工位（同一站点内的具体可用位置）。"""
    STATUS_IDLE = "idle"
    STATUS_BUSY = "busy"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_CHOICES = [
        (STATUS_IDLE, "Idle"),
        (STATUS_BUSY, "Busy"),
        (STATUS_MAINTENANCE, "Maintenance"),
    ]

    station = models.ForeignKey(Station, related_name="bays", on_delete=models.CASCADE)
    # 工位编号（站点内唯一即可，如 A1/A2）
    code = models.CharField(max_length=20)
    # 工位状态：空闲/使用中/维护
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_IDLE)
    # 最近一次使用时间（运营统计可用）
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.station.name}-{self.code}"

class ServicePackage(models.Model):
    """服务套餐（价格/时长/描述），可绑定站点，也可全局通用。"""
    station = models.ForeignKey(Station, related_name="packages", null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_minutes = models.IntegerField(default=15)
    description = models.CharField(max_length=200, blank=True, default="")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

class UserProfile(models.Model):
    """用户扩展信息（与 Django User 绑定）。"""
    user = models.OneToOneField(User, related_name="profile", on_delete=models.CASCADE)
    # openid/手机号账号标识（演示版：短信登录使用 phone_xxx）
    openid = models.CharField(max_length=64, unique=True)
    nickname = models.CharField(max_length=80, blank=True, default="")
    avatar_url = models.URLField(blank=True, default="")
    phone = models.CharField(max_length=30, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.openid

class Order(models.Model):
    """订单（用户下单后的业务记录）。"""
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_RUNNING = "running"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELED = "canceled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_RUNNING, "Running"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELED, "Canceled"),
    ]

    user = models.ForeignKey(User, related_name="orders", on_delete=models.CASCADE)
    station = models.ForeignKey(Station, related_name="orders", on_delete=models.CASCADE)
    package = models.ForeignKey(ServicePackage, related_name="orders", on_delete=models.PROTECT)
    # 绑定工位（可为空：未指定或未分配）
    bay = models.ForeignKey(WashBay, related_name="orders", null=True, blank=True, on_delete=models.SET_NULL)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    # 订单状态：待支付/已支付/进行中/已完成/已取消
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    # 服务开始/结束时间（用于统计时长与峰谷）
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Order#{self.id}"

class Favorite(models.Model):
    """用户收藏站点（用于“我的收藏”列表）。"""
    user = models.ForeignKey(User, related_name="favorites", on_delete=models.CASCADE)
    station = models.ForeignKey(Station, related_name="favorites", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "station")

    def __str__(self) -> str:
        return f"{self.user.username}-{self.station.name}"

class Feedback(models.Model):
    """用户反馈/投诉记录（客服与运营查看）。"""
    TYPE_GENERAL = "general"
    TYPE_EQUIPMENT = "equipment"
    TYPE_SERVICE = "service"
    TYPE_BILLING = "billing"
    TYPE_CHOICES = [
        (TYPE_GENERAL, "General"),
        (TYPE_EQUIPMENT, "Equipment"),
        (TYPE_SERVICE, "Service"),
        (TYPE_BILLING, "Billing"),
    ]

    user = models.ForeignKey(User, related_name="feedbacks", on_delete=models.CASCADE)
    # 关联站点（可选，用户不一定选择具体站点）
    station = models.ForeignKey(Station, related_name="feedbacks", null=True, blank=True, on_delete=models.SET_NULL)
    feedback_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default=TYPE_GENERAL)
    content = models.TextField()
    contact = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Feedback#{self.id}"

class SmsCode(models.Model):
    """短信验证码（演示版：不真实发送，仅打印控制台）。"""
    PURPOSE_LOGIN = "login"
    PURPOSE_CHOICES = [
        (PURPOSE_LOGIN, "Login"),
    ]

    # 业务主键：手机号 + 验证码 + 用途
    phone = models.CharField(max_length=20, db_index=True)
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default=PURPOSE_LOGIN)
    # 有效期/是否已使用（防止重复登录）
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.phone}-{self.code}"
