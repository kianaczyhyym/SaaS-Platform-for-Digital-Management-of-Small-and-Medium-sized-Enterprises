from django.db import models
from django.contrib.auth.models import User

class Goods(models.Model):
    """商品信息"""
    name = models.CharField(max_length=100, verbose_name='商品名称')
    specification = models.CharField(max_length=100, blank=True, verbose_name='规格')
    unit = models.CharField(max_length=10, default='件', verbose_name='单位')
    bar_code = models.CharField(max_length=100, unique=True, verbose_name='条形码')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='单价')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Inventory(models.Model):
    """库存（每个商品一条记录）"""
    goods = models.OneToOneField(Goods, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.IntegerField(default=0, verbose_name='当前库存数量')
    alert_threshold = models.IntegerField(default=10, verbose_name='预警阈值')

    def __str__(self):
        return f"{self.goods.name} - {self.quantity}"

class StockRecord(models.Model):
    """出入库记录"""
    IN = 1
    OUT = 2
    TYPE_CHOICES = [
        (IN, '入库'),
        (OUT, '出库'),
    ]
    goods = models.ForeignKey(Goods, on_delete=models.CASCADE, related_name='records')
    type = models.SmallIntegerField(choices=TYPE_CHOICES, verbose_name='类型')
    quantity = models.IntegerField(verbose_name='数量')
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    remark = models.CharField(max_length=200, blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_type_display()} {self.goods.name} x{self.quantity}"