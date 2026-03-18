from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Station, WashBay, ServicePackage, Order, Favorite, Feedback, UserProfile, SmsCode

class WashBaySerializer(serializers.ModelSerializer):
    class Meta:
        model = WashBay
        fields = ["id", "code", "status", "last_used_at"]

class ServicePackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicePackage
        fields = ["id", "name", "price", "duration_minutes", "description", "station", "is_active"]

class StationSerializer(serializers.ModelSerializer):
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
        return obj.bays.filter(status=WashBay.STATUS_IDLE).count()

    def get_distance_km(self, obj: Station):
        distances = self.context.get("distances") or {}
        distance = distances.get(obj.id)
        return round(distance, 2) if distance is not None else None

class StationDetailSerializer(StationSerializer):
    bays = WashBaySerializer(many=True, read_only=True)
    packages = ServicePackageSerializer(many=True, read_only=True)

    class Meta(StationSerializer.Meta):
        fields = StationSerializer.Meta.fields + ["bays", "packages"]

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["openid", "nickname", "avatar_url", "phone"]

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "profile"]

class OrderSerializer(serializers.ModelSerializer):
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
    station_id = serializers.IntegerField(write_only=True)
    package_id = serializers.IntegerField(write_only=True)
    bay_id = serializers.IntegerField(required=False, write_only=True, allow_null=True)
    pay_now = serializers.BooleanField(default=True, write_only=True)

    class Meta:
        model = Order
        fields = ["station_id", "package_id", "bay_id", "pay_now"]

class FavoriteSerializer(serializers.ModelSerializer):
    station = StationSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ["id", "station", "created_at"]

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ["id", "station", "feedback_type", "content", "contact", "created_at"]

class SmsRequestSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)

class SmsLoginSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    code = serializers.CharField(max_length=6)
