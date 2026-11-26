from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Goods, Inventory, StockRecord
from .serializers import GoodsSerializer, StockRecordSerializer

class GoodsViewSet(viewsets.ModelViewSet):
    queryset = Goods.objects.all()   # 保留
    serializer_class = GoodsSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Goods.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        with transaction.atomic():
            goods = serializer.save(created_by=self.request.user)
            Inventory.objects.create(goods=goods, quantity=0, alert_threshold=10)
    # ...
    serializer_class = GoodsSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        with transaction.atomic():
            goods = serializer.save(created_by=self.request.user)
            # 自动创建对应的库存记录
            Inventory.objects.create(goods=goods, quantity=0, alert_threshold=10)

    def perform_update(self, serializer):
        serializer.save()

    @action(detail=False, methods=['post'])
    def stock_inout(self, request):
        """扫码出入库"""
        bar_code = request.data.get('bar_code')
        type_code = request.data.get('type')  # 1入库 2出库
        quantity = request.data.get('quantity')
        remark = request.data.get('remark', '')

        if not bar_code or type_code not in [1, 2] or not quantity:
            return Response({'error': '缺少必要参数'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            goods = Goods.objects.get(bar_code=bar_code)
        except Goods.DoesNotExist:
            return Response({'error': '商品不存在'}, status=status.HTTP_404_NOT_FOUND)

        inventory = goods.inventory
        if type_code == 2 and inventory.quantity < quantity:
            return Response({'error': '库存不足'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            # 更新库存
            if type_code == 1:
                inventory.quantity += quantity
            else:
                inventory.quantity -= quantity
            inventory.save()

            # 记录流水
            record = StockRecord.objects.create(
                goods=goods,
                type=type_code,
                quantity=quantity,
                operator=request.user,
                remark=remark
            )

        return Response({
            'goods_id': goods.id,
            'goods_name': goods.name,
            'new_quantity': inventory.quantity,
            'record_id': record.id
        })

    @action(detail=False, methods=['get'])
    def alerts(self, request):
        """库存预警列表"""
        low_stock = Inventory.objects.filter(quantity__lte=models.F('alert_threshold'))
        data = []
        for inv in low_stock:
            data.append({
                'id': inv.goods.id,
                'name': inv.goods.name,
                'bar_code': inv.goods.bar_code,
                'current_quantity': inv.quantity,
                'alert_threshold': inv.alert_threshold,
            })
        return Response(data)