from django.db import models
from django.contrib.auth.models import User
from customers.models import Customer  # 可选关联客户

class IncomeExpense(models.Model):
    """收支记录"""
    INCOME = 1
    EXPENSE = 2
    TYPE_CHOICES = [
        (INCOME, '收入'),
        (EXPENSE, '支出'),
    ]
    company = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, null=True, blank=True)  # 可选关联客户
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    type = models.SmallIntegerField(choices=TYPE_CHOICES, verbose_name='类型')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='金额')
    category = models.CharField(max_length=50, blank=True, verbose_name='分类')
    remark = models.CharField(max_length=200, blank=True, verbose_name='备注')
    record_date = models.DateField(verbose_name='记录日期')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_type_display()} {self.amount}"

class Invoice(models.Model):
    """电子发票"""
    company = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, null=True, blank=True)
    invoice_no = models.CharField(max_length=50, unique=True, verbose_name='发票号码')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='发票金额')
    issue_date = models.DateField(verbose_name='开票日期')
    file_url = models.CharField(max_length=500, blank=True, verbose_name='文件地址')
    related_record = models.ForeignKey(IncomeExpense, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='关联收支')
    status = models.SmallIntegerField(default=1, choices=[(1, '未关联'), (2, '已关联'), (3, '作废')])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_no




class UnsettledIncome(models.Model):
    customer = models.ForeignKey('customers.Customer', on_delete=models.SET_NULL, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='总金额')
    details = models.JSONField(default=dict, verbose_name='商品明细')  # 格式: [{"goods_name": "xx", "quantity": 1, "price": 100, "subtotal": 100}]
    outstock_time = models.DateTimeField(auto_now_add=True)
    status = models.SmallIntegerField(default=0, choices=((0, '待结算'), (1, '已结算')))
    remark = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.customer.name if self.customer else '未知'} - {self.total_amount}元 - {self.status_display}"
