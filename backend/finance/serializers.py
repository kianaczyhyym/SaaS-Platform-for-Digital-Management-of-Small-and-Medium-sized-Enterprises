from rest_framework import serializers
from .models import IncomeExpense, Invoice
from .models import UnsettledIncome
class IncomeExpenseSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    class Meta:
        model = IncomeExpense
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class IncomeExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncomeExpense
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'user']
        # 注意 company 需要包含在内，并且可写


class UnsettledIncomeSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    class Meta:
        model = UnsettledIncome
        fields = '__all__'
        read_only_fields = ['id', 'outstock_time']


