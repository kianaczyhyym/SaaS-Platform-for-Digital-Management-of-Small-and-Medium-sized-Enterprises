from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from django.utils.timezone import now
from datetime import datetime
from .models import IncomeExpense, Invoice
from .serializers import IncomeExpenseSerializer, InvoiceSerializer
from customers.models import Customer   # 导入客户模型
from .models import UnsettledIncome
from .serializers import UnsettledIncomeSerializer
from datetime import date


class IncomeExpenseViewSet(viewsets.ModelViewSet):
    queryset = IncomeExpense.objects.all()   # 保留
    serializer_class = IncomeExpenseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncomeExpense.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        customer_id = self.request.data.get('customer_id')
        customer = None
        if customer_id:
            customer = Customer.objects.filter(id=customer_id).first()
        serializer.save(user=self.request.user, company=customer)
    serializer_class = IncomeExpenseSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def profit(self, request):
        """利润统计：按日/周/月分组"""
        period = request.query_params.get('period', 'month')  # day/week/month
        year = request.query_params.get('year', str(now().year))
        month = request.query_params.get('month', str(now().month))

        from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
        trunc_map = {
            'day': TruncDay('record_date'),
            'week': TruncWeek('record_date'),
            'month': TruncMonth('record_date'),
        }
        trunc_func = trunc_map.get(period, TruncMonth('record_date'))

        # 收入
        income_qs = self.queryset.filter(type=IncomeExpense.INCOME)
        income_data = income_qs.annotate(period_date=trunc_func).values('period_date').annotate(total=Sum('amount')).order_by('period_date')
        # 支出
        expense_qs = self.queryset.filter(type=IncomeExpense.EXPENSE)
        expense_data = expense_qs.annotate(period_date=trunc_func).values('period_date').annotate(total=Sum('amount')).order_by('period_date')

        # 合并
        result = []
        dates = set()
        for item in income_data:
            dates.add(item['period_date'])
        for item in expense_data:
            dates.add(item['period_date'])
        for d in sorted(dates):
            inc = next((x for x in income_data if x['period_date'] == d), {'total': 0})
            exp = next((x for x in expense_data if x['period_date'] == d), {'total': 0})
            result.append({
                'date': d,
                'income': inc['total'] or 0,
                'expense': exp['total'] or 0,
                'profit': (inc['total'] or 0) - (exp['total'] or 0)
            })
        return Response(result)
    # ...
    def perform_create(self, serializer):
        customer_id = self.request.data.get('customer_id')
        customer = None
        if customer_id:
            customer = Customer.objects.filter(id=customer_id).first()
        serializer.save(user=self.request.user, company=customer)



class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 假设 Invoice 模型有 user 字段（如果没有，需要改成正确的字段名）
        return Invoice.objects.filter(user=self.request.user)
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]




class UnsettledIncomeViewSet(viewsets.ModelViewSet):
    queryset = UnsettledIncome.objects.all()
    serializer_class = UnsettledIncomeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 通过客户关联的用户过滤
        return UnsettledIncome.objects.filter(customer__created_by=self.request.user)
    serializer_class = UnsettledIncomeSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def settle(self, request, pk=None):
        unsettled = self.get_object()
        if unsettled.status == 1:
            return Response({'error': '该记录已结算'}, status=status.HTTP_400_BAD_REQUEST)
        # 创建实际收入记录
        income_data = {
            'type': 1,  # 收入
            'amount': unsettled.total_amount,
            'category': '货款结算',
            'record_date': date.today(),
            'remark': f'结算待结算货款 #{unsettled.id} - {unsettled.remark}',
            'customer_id': unsettled.customer.id if unsettled.customer else None
        }
        income_serializer = IncomeExpenseSerializer(data=income_data, context={'request': request})
        income_serializer.is_valid(raise_exception=True)
        income_serializer.save(user=request.user)
        # 更新待结算状态
        unsettled.status = 1
        unsettled.save()
        return Response({'status': 'settled', 'income_id': income_serializer.data['id']})

