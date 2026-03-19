"""运营看板（OA Dashboard）视图：基于订单/工位数据做统计展示。"""
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg, F
from django.db.models.functions import TruncDate, TruncHour
from django.utils import timezone
from django.shortcuts import render
from datetime import timedelta
import json

from api.models import Station, WashBay, Order


@staff_member_required
def dashboard(request):
    """
    管理看板入口：
    - days 参数控制统计区间（默认 7 天）
    - 返回给模板的 context 为图表数据（Chart.js 使用）
    """
    days = int(request.GET.get("days", 7)) if str(request.GET.get("days", "7")).isdigit() else 7
    start = timezone.now() - timedelta(days=days)

    # 统计区间内订单
    orders_qs = Order.objects.filter(created_at__gte=start)

    # ===== 按天统计订单量 =====
    daily = (
        orders_qs.annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )
    daily_labels = [d["day"].strftime("%m-%d") for d in daily]
    daily_counts = [d["count"] for d in daily]

    # ===== 按小时统计订单量（峰谷时段） =====
    hourly = (
        orders_qs.annotate(hour=TruncHour("created_at"))
        .values("hour")
        .annotate(count=Count("id"))
        .order_by("hour")
    )
    hour_counts = {h["hour"].hour: h["count"] for h in hourly}
    hourly_labels = [str(h).zfill(2) for h in range(24)]
    hourly_counts = [hour_counts.get(h, 0) for h in range(24)]

    # ===== 订单完成率与取消率 =====
    total_orders = orders_qs.count()
    canceled_orders = orders_qs.filter(status=Order.STATUS_CANCELED).count()
    completed_orders = orders_qs.filter(status=Order.STATUS_COMPLETED).count()
    cancel_rate = (canceled_orders / total_orders * 100) if total_orders else 0
    completion_rate = (completed_orders / total_orders * 100) if total_orders else 0

    # ===== 平均服务时长（仅统计已完成订单） =====
    completed_with_time = orders_qs.filter(status=Order.STATUS_COMPLETED, started_at__isnull=False, ended_at__isnull=False)
    avg_duration = None
    if completed_with_time.exists():
        durations = [
            (o.ended_at - o.started_at).total_seconds() / 60
            for o in completed_with_time
        ]
        avg_duration = sum(durations) / len(durations) if durations else None

    # ===== 站点利用率（粗略估算） =====
    # 说明：以订单开始/结束时间估算工位占用时长，非设备真实日志。
    stations = Station.objects.all()
    station_util = []
    range_minutes = days * 24 * 60
    now = timezone.now()

    for station in stations:
        bays_count = station.bays.count() or 1
        total_minutes = bays_count * range_minutes
        orders = Order.objects.filter(station=station, started_at__isnull=False).filter(created_at__gte=start)
        busy_minutes = 0
        for o in orders:
            s = max(o.started_at, start)
            e = o.ended_at or now
            if e < s:
                continue
            busy_minutes += (e - s).total_seconds() / 60
        utilization = min(busy_minutes / total_minutes * 100, 100) if total_minutes else 0
        station_util.append({
            "name": station.name,
            "utilization": round(utilization, 2),
            "free_rate": round(max(0, 100 - utilization), 2),
        })

    # ===== 当前工位状态分布 =====
    bay_counts = {
        "idle": WashBay.objects.filter(status=WashBay.STATUS_IDLE).count(),
        "busy": WashBay.objects.filter(status=WashBay.STATUS_BUSY).count(),
        "maintenance": WashBay.objects.filter(status=WashBay.STATUS_MAINTENANCE).count(),
    }

    context = {
        "days": days,
        "daily_labels": json.dumps(daily_labels, ensure_ascii=False),
        "daily_counts": json.dumps(daily_counts),
        "hourly_labels": json.dumps(hourly_labels),
        "hourly_counts": json.dumps(hourly_counts),
        "cancel_rate": round(cancel_rate, 2),
        "completion_rate": round(completion_rate, 2),
        "avg_duration": round(avg_duration, 1) if avg_duration is not None else None,
        "station_util": station_util,
        "bay_counts": bay_counts,
        "total_orders": total_orders,
    }
    return render(request, "ops/dashboard.html", context)