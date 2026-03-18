from django.contrib import admin
from django.utils import timezone
from .models import Station, WashBay, ServicePackage, Order, Favorite, Feedback, UserProfile, SmsCode

@admin.action(description="站点启用")
def make_station_active(modeladmin, request, queryset):
    queryset.update(is_active=True)

@admin.action(description="站点停用")
def make_station_inactive(modeladmin, request, queryset):
    queryset.update(is_active=False)

@admin.action(description="工位释放为空闲")
def release_bays(modeladmin, request, queryset):
    queryset.update(status=WashBay.STATUS_IDLE, last_used_at=timezone.now())

@admin.action(description="订单强制退订")
def force_cancel_orders(modeladmin, request, queryset):
    for order in queryset:
        if order.status in [Order.STATUS_PENDING, Order.STATUS_PAID]:
            order.status = Order.STATUS_CANCELED
            order.ended_at = timezone.now()
            order.save()
            if order.bay:
                order.bay.status = WashBay.STATUS_IDLE
                order.bay.save()

@admin.action(description="订单强制结算")
def force_complete_orders(modeladmin, request, queryset):
    for order in queryset:
        if order.status == Order.STATUS_RUNNING:
            order.status = Order.STATUS_COMPLETED
            order.ended_at = timezone.now()
            order.save()
            if order.bay:
                order.bay.status = WashBay.STATUS_IDLE
                order.bay.save()

@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "is_active", "rating", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "address")
    actions = [make_station_active, make_station_inactive]

@admin.register(WashBay)
class WashBayAdmin(admin.ModelAdmin):
    list_display = ("station", "code", "status", "last_used_at")
    list_filter = ("status", "station")
    search_fields = ("code",)
    actions = [release_bays]

@admin.register(ServicePackage)
class ServicePackageAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_minutes", "station", "is_active")
    list_filter = ("is_active", "station")
    search_fields = ("name",)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "station", "package", "status", "amount", "created_at")
    list_filter = ("status", "station")
    search_fields = ("id", "user__username")
    actions = [force_cancel_orders, force_complete_orders]

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "station", "created_at")
    search_fields = ("user__username", "station__name")

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("user", "station", "feedback_type", "created_at")
    search_fields = ("user__username", "station__name", "content")

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "openid", "phone", "created_at")
    search_fields = ("user__username", "openid", "phone")

@admin.register(SmsCode)
class SmsCodeAdmin(admin.ModelAdmin):
    list_display = ("phone", "code", "purpose", "expires_at", "is_used", "created_at")
    list_filter = ("purpose", "is_used")
    search_fields = ("phone", "code")
