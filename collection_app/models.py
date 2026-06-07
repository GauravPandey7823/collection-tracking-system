# from django.db import models

# Create your models here.
from django.db import models


class Collection(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Collected', 'Collected'),
    )

    customer_name = models.CharField(max_length=100)
    mobile_number = models.CharField(max_length=15)
    address = models.TextField()

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    collection_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    remarks = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.customer_name
