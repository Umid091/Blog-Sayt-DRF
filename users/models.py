
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    bio = models.TextField(blank=True,null=True,verbose_name="Bio")
    image = models.ImageField(upload_to='users/',blank=True,null=True, verbose_name="Rasm" )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.username