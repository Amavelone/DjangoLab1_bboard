from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    username = None  # отключаем username, будем использовать email
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=50)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    def __str__(self):
        return self.name

class Announcement(models.Model):
    CATEGORY_CHOICES = [
        ('realty', 'Недвижимость'),
        ('transport', 'Транспорт'),
    ]

    HEADING_CHOICES = {
        'realty': [
            ('housing', 'Жилье'),
            ('storage', 'Склады'),
            ('garage', 'Гаражи'),
        ],
        'transport': [
            ('passenger', 'Легковой'),
            ('cargo', 'Грузовой'),
        ]
    }

    title = models.CharField(max_length=100)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    heading = models.CharField(max_length=20)  # choices зададим динамически в форме
    description = models.TextField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="announcement_images")
    location = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.heading} ({self.price} руб.)"
    
class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Комментарий от {self.user.name} к {self.announcement.heading}"    
