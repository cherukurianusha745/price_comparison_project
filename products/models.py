

# Create your models here.
from django.db import models


class Product(models.Model):

    title = models.CharField(max_length=255)

    price = models.FloatField()

    store = models.CharField(max_length=100)

    image = models.URLField()

    link = models.URLField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return self.title