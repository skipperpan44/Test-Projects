"""
序列化器：控制 API 输入输出结构。
说明：
1) 负责将模型转为 JSON（响应）或将请求数据转为模型字段（校验）。
2) OrderCreateSerializer 用于写入，OrderSerializer 用于读取。
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Station, WashBay, ServicePackage, Order, Favorite, Feedback, UserProfile, SmsCode


class WashBaySerializer(serializers.ModelSerializer):
    """工位信息输出（用于站点详情/订单关联展示）。"""

    class Meta:
        model = WashBay
        fields = ["id", "code", "status", "last_used_at"]


class ServicePackageSerializer(serializers.ModelSerializer):
    """套餐信息输出（用于站点详情/下单页）。"""

    class Meta:
        model = ServicePackage
        fields = ["id", "name", "price", "duration_minutes", "description", "station", "is_active"]


class StationSerializer(serializers.ModelSerializer):
    """站点列表序列化器（包含空闲数与距离）。"""

    available_bays = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model = Station
        fields = [
            "id",
            "name",
            "address",
            "latitude",
            "longitude",
            "open_hours",
            "phone",
            "tags",
            "cover_image",
            "rating",
            "available_bays",
            "distance_km",
        ]

    def get_available_bays(self, obj: Station) -> int:
        # 统计空闲工位数量（前端用于展示“空闲 x”）
        return obj.bays.filter(status=WashBay.STATUS_IDLE).count()

    def get_distance_km(self, obj: Station):
        # 距离由 view 计算后通过 context 注入
        distances = self.context.get("distances") or {}
        distance = distances.get(obj.id)
        return round(distance, 2) if distance is not None else None


class StationDetailSerializer(StationSerializer):
    """站点详情序列化器：在列表字段基础上追加工位与套餐。"""

    bays = WashBaySerializer(many=True, read_only=True)
    packages = ServicePackageSerializer(many=True, read_only=True)

    class Meta(StationSerializer.Meta):
        fields = StationSerializer.Meta.fields + ["bays", "packages"]


class UserProfileSerializer(serializers.ModelSerializer):
    """用户扩展信息（头像/昵称/手机号）。"""

    class Meta:
        model = UserProfile
        fields = ["openid", "nickname", "avatar_url", "phone"]


class UserSerializer(serializers.ModelSerializer):
    """用户主信息（嵌套 Profile）。"""

    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "profile"]


class OrderSerializer(serializers.ModelSerializer):
    """订单读取序列化（含站点/套餐/工位关联信息）。"""

    station = StationSerializer(read_only=True)
    package = ServicePackageSerializer(read_only=True)
    bay = WashBaySerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "station",
            "package",
            "bay",
            "amount",
            "status",
            "started_at",
            "ended_at",
            "created_at",
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    """订单创建输入（前端提交 station_id/package_id/bay_id）。"""

    station_id = serializers.IntegerField(write_only=True)
    package_id = serializers.IntegerField(write_only=True)
    bay_id = serializers.IntegerField(required=False, write_only=True, allow_null=True)
    pay_now = serializers.BooleanField(default=True, write_only=True)

    class Meta:
        model = Order
        fields = ["station_id", "package_id", "bay_id", "pay_now"]


class FavoriteSerializer(serializers.ModelSerializer):
    """收藏输出（含站点信息）。"""

    station = StationSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ["id", "station", "created_at"]


class FeedbackSerializer(serializers.ModelSerializer):
    """反馈提交与读取（内容+类型+联系方式）。"""

    class Meta:
        model = Feedback
        fields = ["id", "station", "feedback_type", "content", "contact", "created_at"]


class SmsRequestSerializer(serializers.Serializer):
    """短信验证码请求入参。"""

    phone = serializers.CharField(max_length=20)


class SmsLoginSerializer(serializers.Serializer):
    """短信验证码登录入参。"""

    phone = serializers.CharField(max_length=20)
    code = serializers.CharField(max_length=6)