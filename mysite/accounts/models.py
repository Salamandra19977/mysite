from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

class CustomUser(AbstractUser):
    age = models.PositiveIntegerField(null=True,
        validators = [
            MaxValueValidator(100),
            MinValueValidator(1)
        ],
        blank=True
    )

    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.username
