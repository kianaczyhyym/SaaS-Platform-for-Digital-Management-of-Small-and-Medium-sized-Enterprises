from django.db import models
from django.contrib.auth.models import User
from inventory.models import Goods

class Customer(models.Model):
    name = models.CharField(max_length=100, verbose_name='客户名称')
    contact_person = models.CharField(max_length=50, blank=True, verbose_name='联系人')
    phone = models.CharField(max_length=20, blank=True, verbose_name='联系电话')
    email = models.EmailField(blank=True, verbose_name='邮箱')
    address = models.TextField(blank=True, verbose_name='地址')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class CustomerRequiredGoods(models.Model):
    """客户所需商品清单"""
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='required_goods')
    goods = models.ForeignKey(Goods, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, verbose_name='所需数量')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'goods')  # 同一客户同一商品只能有一条记录

    def __str__(self):
        return f"{self.customer.name} 需要 {self.goods.name} x{self.quantity}"
