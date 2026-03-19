"""
API 视图（DRF）：负责处理小程序请求。
重点说明：
- 站点列表/详情：公开可访问
- 订单/收藏/反馈：需要登录
- 短信登录：演示版，不真实发送验证码，仅打印到控制台
"""
import random
from datetime import timedelta
from math import radians, sin, cos, asin, sqrt
from django.contrib.auth.models import User
from django.db import transaction, models
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.conf import settings
import requests
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Station, WashBay, ServicePackage, Order, Favorite, Feedback, UserProfile, SmsCode
from .serializers import (
    StationSerializer,
    StationDetailSerializer,
    WashBaySerializer,
    ServicePackageSerializer,
    OrderSerializer,
    OrderCreateSerializer,
    FavoriteSerializer,
    FeedbackSerializer,
    UserSerializer,
    SmsRequestSerializer,
    SmsLoginSerializer,
)


def haversine_km(lat1, lon1, lat2, lon2):
    """计算两点间地理距离（公里），用于站点列表距离排序。"""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return 6371 * c


class WxLoginView(APIView):
    """微信登录（后续可用，当前演示版未启用）。"""

    permission_classes = [AllowAny]

    def post(self, request):
        code = request.data.get("code")
        nickname = request.data.get("nickname", "")
        avatar_url = request.data.get("avatar_url", "")

        if not code:
            return Response({"detail": "code is required"}, status=status.HTTP_400_BAD_REQUEST)

        appid = getattr(settings, "WECHAT_APPID", "")
        secret = getattr(settings, "WECHAT_SECRET", "")
        if not appid or not secret:
            return Response({"detail": "WECHAT_APPID/WECHAT_SECRET is not configured"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 调用微信 jscode2session 以换取 openid
            resp = requests.get(
                "https://api.weixin.qq.com/sns/jscode2session",
                params={
                    "appid": appid,
                    "secret": secret,
                    "js_code": code,
                    "grant_type": "authorization_code",
                },
                timeout=6,
            )
            data = resp.json()
        except Exception:
            return Response({"detail": "wechat auth request failed"}, status=status.HTTP_400_BAD_REQUEST)

        if data.get("errcode"):
            return Response(
                {"detail": "wechat auth error", "errcode": data.get("errcode"), "errmsg": data.get("errmsg")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        openid = data.get("openid")
        if not openid:
            return Response({"detail": "wechat auth missing openid"}, status=status.HTTP_400_BAD_REQUEST)

        # 创建/更新用户与 Profile
        with transaction.atomic():
            user, created = User.objects.get_or_create(username=openid)
            profile, _ = UserProfile.objects.get_or_create(user=user, openid=openid)
            if nickname and profile.nickname != nickname:
                profile.nickname = nickname
            if avatar_url and profile.avatar_url != avatar_url:
                profile.avatar_url = avatar_url
            profile.save()

        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            "token": token.key,
            "user": UserSerializer(user).data,
        })


class SmsRequestView(APIView):
    """短信验证码请求（演示版：写入 DB 并打印到控制台）。"""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SmsRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data["phone"]

        # 生成 6 位验证码，5 分钟有效
        code = "".join([str(random.randint(0, 9)) for _ in range(6)])
        expires_at = timezone.now() + timedelta(minutes=5)
        SmsCode.objects.create(phone=phone, code=code, expires_at=expires_at, purpose=SmsCode.PURPOSE_LOGIN)

        # 注意：演示版不发送短信，仅打印控制台
        print(f"[SMS DEMO] phone={phone} code={code}")
        return Response({"ok": True})


class SmsLoginView(APIView):
    """短信验证码登录（校验成功后返回 Token）。"""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SmsLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data["phone"]
        code = serializer.validated_data["code"]

        # 校验验证码：手机号 + 码 + 用途 + 未过期 + 未使用
        sms = SmsCode.objects.filter(
            phone=phone,
            code=code,
            purpose=SmsCode.PURPOSE_LOGIN,
            is_used=False,
            expires_at__gt=timezone.now(),
        ).order_by("-created_at").first()

        if not sms:
            return Response({"detail": "invalid code"}, status=status.HTTP_400_BAD_REQUEST)

        sms.is_used = True
        sms.save(update_fields=["is_used"])

        # 演示版用户名：phone_手机号
        username = f"phone_{phone}"
        with transaction.atomic():
            user, created = User.objects.get_or_create(username=username)
            profile, _ = UserProfile.objects.get_or_create(user=user, openid=username)
            if profile.phone != phone:
                profile.phone = phone
            profile.save()

        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            "token": token.key,
            "user": UserSerializer(user).data,
        })


class StationListView(APIView):
    """站点列表（公开）：支持距离/评分/空闲数排序。"""

    permission_classes = [AllowAny]

    def get(self, request):
        stations = Station.objects.filter(is_active=True).prefetch_related("bays")
        lat = request.query_params.get("lat")
        lng = request.query_params.get("lng")
        sort = request.query_params.get("sort")

        # 若提供经纬度，则计算距离
        distances = {}
        if lat and lng:
            try:
                lat_val = float(lat)
                lng_val = float(lng)
                for station in stations:
                    distances[station.id] = haversine_km(lat_val, lng_val, station.latitude, station.longitude)
            except ValueError:
                distances = {}

        if sort == "distance" and distances:
            stations = sorted(stations, key=lambda s: distances.get(s.id, 9999))
        elif sort == "rating":
            stations = stations.order_by("-rating")
        elif sort == "available":
            stations = sorted(stations, key=lambda s: s.bays.filter(status=WashBay.STATUS_IDLE).count(), reverse=True)

        serializer = StationSerializer(stations, many=True, context={"distances": distances})
        return Response(serializer.data)


class StationDetailView(APIView):
    """站点详情（公开）。"""

    permission_classes = [AllowAny]

    def get(self, request, station_id):
        station = get_object_or_404(Station.objects.prefetch_related("bays", "packages"), id=station_id, is_active=True)
        serializer = StationDetailSerializer(station)
        return Response(serializer.data)


class StationBaysView(APIView):
    """站点工位列表（公开）。"""

    permission_classes = [AllowAny]

    def get(self, request, station_id):
        bays = WashBay.objects.filter(station_id=station_id)
        return Response(WashBaySerializer(bays, many=True).data)


class PackageListView(APIView):
    """套餐列表（公开）：可按站点过滤。"""

    permission_classes = [AllowAny]

    def get(self, request):
        station_id = request.query_params.get("station_id")
        packages = ServicePackage.objects.filter(is_active=True)
        if station_id:
            packages = packages.filter(models.Q(station_id=station_id) | models.Q(station__isnull=True))
        return Response(ServicePackageSerializer(packages, many=True).data)


class OrderListCreateView(APIView):
    """订单列表/创建（登录后）。"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        # 仅返回当前用户订单，避免越权
        orders = Order.objects.filter(user=request.user).select_related("station", "package", "bay").order_by("-created_at")
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        station_id = serializer.validated_data["station_id"]
        package_id = serializer.validated_data["package_id"]
        bay_id = serializer.validated_data.get("bay_id")
        pay_now = serializer.validated_data.get("pay_now", True)

        station = get_object_or_404(Station, id=station_id)
        package = get_object_or_404(ServicePackage, id=package_id)
        bay = get_object_or_404(WashBay, id=bay_id) if bay_id else None

        order = Order.objects.create(
            user=request.user,
            station=station,
            package=package,
            bay=bay,
            amount=package.price,
            status=Order.STATUS_PAID if pay_now else Order.STATUS_PENDING,
        )

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    """订单详情（登录后）。"""

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        order = get_object_or_404(Order.objects.select_related("station", "package", "bay"), id=order_id, user=request.user)
        return Response(OrderSerializer(order).data)


class OrderStartView(APIView):
    """启动洗车（演示流程）：订单进入 running，工位置 busy。"""

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(Order.objects.select_related("bay"), id=order_id, user=request.user)
        if order.status not in [Order.STATUS_PAID, Order.STATUS_PENDING]:
            return Response({"detail": "order not ready"}, status=status.HTTP_400_BAD_REQUEST)

        order.status = Order.STATUS_RUNNING
        order.started_at = timezone.now()
        order.save()

        if order.bay:
            order.bay.status = WashBay.STATUS_BUSY
            order.bay.last_used_at = timezone.now()
            order.bay.save()

        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    """退订订单：仅 pending/paid 可退订，释放工位。"""

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(Order.objects.select_related("bay"), id=order_id, user=request.user)
        if order.status not in [Order.STATUS_PENDING, Order.STATUS_PAID]:
            return Response({"detail": "order not cancellable"}, status=status.HTTP_400_BAD_REQUEST)
        order.status = Order.STATUS_CANCELED
        order.ended_at = timezone.now()
        order.save()
        if order.bay:
            order.bay.status = WashBay.STATUS_IDLE
            order.bay.save()
        return Response(OrderSerializer(order).data)


class OrderCompleteView(APIView):
    """结算订单：仅 running 可结算，释放工位。"""

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(Order.objects.select_related("bay"), id=order_id, user=request.user)
        if order.status != Order.STATUS_RUNNING:
            return Response({"detail": "order not running"}, status=status.HTTP_400_BAD_REQUEST)
        order.status = Order.STATUS_COMPLETED
        order.ended_at = timezone.now()
        order.save()
        if order.bay:
            order.bay.status = WashBay.STATUS_IDLE
            order.bay.save()
        return Response(OrderSerializer(order).data)


class FavoriteListCreateView(APIView):
    """收藏列表/新增（登录后）。"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        favorites = Favorite.objects.filter(user=request.user).select_related("station")
        return Response(FavoriteSerializer(favorites, many=True).data)

    def post(self, request):
        station_id = request.data.get("station_id")
        if not station_id:
            return Response({"detail": "station_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        favorite, _ = Favorite.objects.get_or_create(user=request.user, station_id=station_id)
        return Response(FavoriteSerializer(favorite).data, status=status.HTTP_201_CREATED)


class FavoriteDeleteView(APIView):
    """删除收藏（登录后）。"""

    permission_classes = [IsAuthenticated]

    def delete(self, request, favorite_id):
        Favorite.objects.filter(id=favorite_id, user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FeedbackCreateView(APIView):
    """提交反馈（登录后）。"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        feedback = serializer.save(user=request.user)
        return Response(FeedbackSerializer(feedback).data, status=status.HTTP_201_CREATED)