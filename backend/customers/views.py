from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Customer
from .serializers import CustomerSerializer
from django.db import transaction
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from inventory.models import StockRecord, Inventory

from django.shortcuts import get_object_or_404
from .models import CustomerRequiredGoods
from inventory.models import Goods
from inventory.views import GoodsViewSet  # 为了调用库存变动
from inventory.models import StockRecord
from finance.models import UnsettledIncome




class CustomerViewSet(viewsets.ModelViewSet):
    """
    客户视图集，提供增删改查接口
    """
    # 保留这一行（路由器需要它来自动生成 basename）
    queryset = Customer.objects.all()   # 或 Customer.objects.none()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 实际查询时按用户过滤
        return Customer.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    # ... 其他代码不变
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]

    # 可选：自动将当前登录用户设为 created_by
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'])
    def required_goods(self, request, pk=None):
        """获取客户所需商品清单"""
        customer = self.get_object()
        items = customer.required_goods.all()
        data = [{
            'id': item.id,
            'goods_id': item.goods.id,
            'goods_name': item.goods.name,
            'specification': item.goods.specification,
            'unit': item.goods.unit,
            'bar_code': item.goods.bar_code,
            'quantity': item.quantity,
        } for item in items]
        return Response(data)

    @action(detail=True, methods=['post'])
    def add_required_goods(self, request, pk=None):
        """添加所需商品"""
        customer = self.get_object()
        goods_id = request.data.get('goods_id')
        quantity = request.data.get('quantity', 1)

        goods = get_object_or_404(Goods, id=goods_id)
        obj, created = CustomerRequiredGoods.objects.get_or_create(
            customer=customer, goods=goods,
            defaults={'quantity': quantity}
        )
        if not created:
            # 如果已存在，可以选择更新数量或返回错误
            return Response({'error': '该商品已添加，请使用编辑功能修改数量'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'id': obj.id, 'quantity': obj.quantity}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['put'])
    def update_required_goods(self, request, pk=None):
        """更新所需商品数量"""
        customer = self.get_object()
        item_id = request.data.get('id')
        quantity = request.data.get('quantity')
        item = get_object_or_404(CustomerRequiredGoods, id=item_id, customer=customer)
        item.quantity = quantity
        item.save()
        return Response({'id': item.id, 'quantity': item.quantity})

    @action(detail=True, methods=['delete'])
    def remove_required_goods(self, request, pk=None):
        """删除所需商品"""
        customer = self.get_object()
        item_id = request.query_params.get('id')
        item = get_object_or_404(CustomerRequiredGoods, id=item_id, customer=customer)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


    @action(detail=True, methods=['post'])
    def batch_outstock(self, request, pk=None):
        customer = self.get_object()
        items = customer.required_goods.select_related('goods').all()
        success_items = []
        fail_items = []
        total_amount = 0
        details = []

        for item in items:
            goods = item.goods
            if goods.inventory.quantity < item.quantity:
                fail_items.append({'goods': goods.name, 'reason': '库存不足', 'required_qty': item.quantity, 'available': goods.inventory.quantity})
                continue

            # 出库：扣减库存
            goods.inventory.quantity -= item.quantity
            goods.inventory.save()
            # 记录出库流水
            from inventory.models import StockRecord
            StockRecord.objects.create(
                goods=goods,
                type=StockRecord.OUT,
                quantity=item.quantity,
                operator=request.user,
                remark=f"客户 {customer.name} 一键出库"
            )
            # 记录明细
            subtotal = float(goods.price) * item.quantity
            total_amount += subtotal
            details.append({
                'goods_name': goods.name,
                'quantity': item.quantity,
                'price': float(goods.price),
                'subtotal': subtotal
            })
            success_items.append(item)

        # 删除成功出库的商品关联记录
        for item in success_items:
            item.delete()

        # 如果有成功出库的商品，生成待结算记录
        unsettled_id = None
        if success_items:
            unsettled = UnsettledIncome.objects.create(
                customer=customer,
                total_amount=total_amount,
                details=details,
                remark=f"一键出库 - {len(success_items)} 种商品"
            )
            unsettled_id = unsettled.id

        return Response({
            'success': [{'goods': i.goods.name, 'quantity': i.quantity} for i in success_items],
            'fail': fail_items,
            'total_amount': total_amount,
            'unsettled_id': unsettled_id
        })

