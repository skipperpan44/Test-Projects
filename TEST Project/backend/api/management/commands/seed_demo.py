# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from api.models import Station, WashBay, ServicePackage, Order, Favorite, Feedback, UserProfile

class Command(BaseCommand):
    help = "Seed demo data for carwash app"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing demo data")

    def handle(self, *args, **options):
        if options.get("reset"):
            Order.objects.all().delete()
            Favorite.objects.all().delete()
            Feedback.objects.all().delete()
            WashBay.objects.all().delete()
            ServicePackage.objects.all().delete()
            Station.objects.all().delete()
            UserProfile.objects.all().delete()
            User.objects.filter(username__startswith="openid_").delete()

        if Station.objects.exists():
            self.stdout.write(self.style.WARNING("Stations already exist. Use --reset to recreate."))
            return

        stations_data = [
            ("虹桥自助洗车站", "上海市长宁区虹桥路 123 号", 31.2015, 121.4087),
            ("徐汇滨江洗车站", "上海市徐汇区龙腾大道 88 号", 31.1886, 121.4571),
            ("浦东金科洗车站", "上海市浦东新区金科路 456 号", 31.2107, 121.6003),
            ("静安核心洗车站", "上海市静安区南京西路 666 号", 31.2270, 121.4450),
            ("杨浦大学城洗车站", "上海市杨浦区政益路 18 号", 31.3020, 121.5160),
            ("闵行万科洗车站", "上海市闵行区吴中路 999 号", 31.1814, 121.3897),
            ("普陀真如洗车站", "上海市普陀区铜川路 888 号", 31.2464, 121.3970),
            ("宝山环线洗车站", "上海市宝山区逸仙路 77 号", 31.3446, 121.4895),
        ]

        stations = []
        for name, address, lat, lng in stations_data:
            station = Station.objects.create(
                name=name,
                address=address,
                latitude=lat,
                longitude=lng,
                open_hours="00:00-24:00",
                phone="400-123-8888",
                tags="24H,自助,泡沫,吸尘",
                cover_image="",
                rating=4.5,
            )
            stations.append(station)

            for idx in range(1, 5):
                WashBay.objects.create(
                    station=station,
                    code=f"A{idx}",
                    status=WashBay.STATUS_IDLE if idx % 3 else WashBay.STATUS_BUSY,
                )

        packages = []
        for station in stations:
            packages.append(
                ServicePackage.objects.create(
                    station=station,
                    name="极速冲洗",
                    price=12.00,
                    duration_minutes=10,
                    description="快速清洁",
                    is_active=True,
                )
            )
            packages.append(
                ServicePackage.objects.create(
                    station=station,
                    name="标准洗护",
                    price=22.00,
                    duration_minutes=20,
                    description="含泡沫和水蜡",
                    is_active=True,
                )
            )
            packages.append(
                ServicePackage.objects.create(
                    station=station,
                    name="深度养护",
                    price=36.00,
                    duration_minutes=30,
                    description="含轮毂清洁",
                    is_active=True,
                )
            )

        demo_user, _ = User.objects.get_or_create(username="openid_demo")
        UserProfile.objects.get_or_create(user=demo_user, openid="openid_demo", nickname="Demo用户")

        for station in stations[:3]:
            Favorite.objects.create(user=demo_user, station=station)

        for station in stations[:2]:
            Order.objects.create(
                user=demo_user,
                station=station,
                package=station.packages.first(),
                bay=station.bays.first(),
                amount=station.packages.first().price,
                status=Order.STATUS_COMPLETED,
                started_at=timezone.now(),
                ended_at=timezone.now(),
            )

        Feedback.objects.create(
            user=demo_user,
            station=stations[0],
            feedback_type=Feedback.TYPE_EQUIPMENT,
            content="泡沫出水稍慢，希望优化水压。",
            contact="13800000000",
        )

        self.stdout.write(self.style.SUCCESS("Demo data seeded."))
