from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from customers.views import CustomerViewSet
from inventory.views import GoodsViewSet
from finance.views import IncomeExpenseViewSet, InvoiceViewSet
from finance.views import UnsettledIncomeViewSet





# 注册路由
router = DefaultRouter()
router.register(r'customers', CustomerViewSet)   # 客户接口
router.register(r'goods', GoodsViewSet)   # 商品管理
router.register(r'finances', IncomeExpenseViewSet)   # 收支记录
router.register(r'invoices', InvoiceViewSet)         # 发票管理
router.register(r'unsettled', UnsettledIncomeViewSet)
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),                     # 所有API接口
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
