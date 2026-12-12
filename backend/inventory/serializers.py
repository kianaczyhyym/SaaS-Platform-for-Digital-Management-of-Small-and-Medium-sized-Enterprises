from rest_framework import serializers
from .models import Goods, Inventory, StockRecord

class GoodsSerializer(serializers.ModelSerializer):
    current_quantity = serializers.IntegerField(source='inventory.quantity', read_only=True)
    alert_threshold = serializers.IntegerField(source='inventory.alert_threshold', read_only=True)

    class Meta:
        model = Goods
        fields = '__all__'

class StockRecordSerializer(serializers.ModelSerializer):
    goods_name = serializers.CharField(source='goods.name', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)

    class Meta:
        model = StockRecord
        fields = '__all__'
        read_only_fields = ['created_at']