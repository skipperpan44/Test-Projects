from django.db import models
from django.contrib.auth.models import User

class Station(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    latitude = models.FloatField()
    longitude = models.FloatField()
    open_hours = models.CharField(max_length=100, default="00:00-24:00")
    phone = models.CharField(max_length=30, blank=True, default="")
    tags = models.CharField(max_length=200, blank=True, default="")
    cover_image = models.URLField(blank=True, default="")
    rating = models.FloatField(default=4.6)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class WashBay(models.Model):
    STATUS_IDLE = "idle"
    STATUS_BUSY = "busy"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_CHOICES = [
        (STATUS_IDLE, "Idle"),
        (STATUS_BUSY, "Busy"),
        (STATUS_MAINTENANCE, "Maintenance"),
    ]

    station = models.ForeignKey(Station, related_name="bays", on_delete=models.CASCADE)
    code = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_IDLE)
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.station.name}-{self.code}"

class ServicePackage(models.Model):
    station = models.ForeignKey(Station, related_name="packages", null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_minutes = models.IntegerField(default=15)
    description = models.CharField(max_length=200, blank=True, default="")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, related_name="profile", on_delete=models.CASCADE)
    openid = models.CharField(max_length=64, unique=True)
    nickname = models.CharField(max_length=80, blank=True, default="")
    avatar_url = models.URLField(blank=True, default="")
    phone = models.CharField(max_length=30, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.openid

class Order(models.Model):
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
    bay = models.ForeignKey(WashBay, related_name="orders", null=True, blank=True, on_delete=models.SET_NULL)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Order#{self.id}"

class Favorite(models.Model):
    user = models.ForeignKey(User, related_name="favorites", on_delete=models.CASCADE)
    station = models.ForeignKey(Station, related_name="favorites", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "station")

    def __str__(self) -> str:
        return f"{self.user.username}-{self.station.name}"

class Feedback(models.Model):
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
    station = models.ForeignKey(Station, related_name="feedbacks", null=True, blank=True, on_delete=models.SET_NULL)
    feedback_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default=TYPE_GENERAL)
    content = models.TextField()
    contact = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Feedback#{self.id}"

class SmsCode(models.Model):
    PURPOSE_LOGIN = "login"
    PURPOSE_CHOICES = [
        (PURPOSE_LOGIN, "Login"),
    ]

    phone = models.CharField(max_length=20, db_index=True)
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default=PURPOSE_LOGIN)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.phone}-{self.code}"
