from django.urls import path
from . import views

urlpatterns = [
    path("auth/wx-login", views.WxLoginView.as_view(), name="wx-login"),
    path("auth/sms/request", views.SmsRequestView.as_view(), name="sms-request"),
    path("auth/sms/login", views.SmsLoginView.as_view(), name="sms-login"),
    path("stations", views.StationListView.as_view(), name="station-list"),
    path("stations/<int:station_id>", views.StationDetailView.as_view(), name="station-detail"),
    path("stations/<int:station_id>/bays", views.StationBaysView.as_view(), name="station-bays"),
    path("packages", views.PackageListView.as_view(), name="package-list"),
    path("orders", views.OrderListCreateView.as_view(), name="order-list-create"),
    path("orders/<int:order_id>", views.OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:order_id>/start", views.OrderStartView.as_view(), name="order-start"),
    path("orders/<int:order_id>/cancel", views.OrderCancelView.as_view(), name="order-cancel"),
    path("orders/<int:order_id>/complete", views.OrderCompleteView.as_view(), name="order-complete"),
    path("favorites", views.FavoriteListCreateView.as_view(), name="favorite-list-create"),
    path("favorites/<int:favorite_id>", views.FavoriteDeleteView.as_view(), name="favorite-delete"),
    path("feedback", views.FeedbackCreateView.as_view(), name="feedback-create"),
]
