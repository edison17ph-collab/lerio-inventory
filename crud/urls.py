from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [

    path('login', RedirectView.as_view(url='/login/')),
    path('logout', RedirectView.as_view(url='/logout/')),
    path('register', RedirectView.as_view(url='/register/')),
    path('dashboard', RedirectView.as_view(url='/dashboard/')),
    path('employee/dashboard', RedirectView.as_view(url='/employee/dashboard/')),
    path('product/list', RedirectView.as_view(url='/product/list/')),
    path('product/add', RedirectView.as_view(url='/product/add/')),
    path('category', RedirectView.as_view(url='/category/')),
    path('category/list', RedirectView.as_view(url='/category/list/')),
    path('category/add', RedirectView.as_view(url='/category/add/')),
    path('sales', RedirectView.as_view(url='/sales/')),
    path('sales/add', RedirectView.as_view(url='/sales/add/')),
    path('stock', RedirectView.as_view(url='/stock/')),
    path('stock/add', RedirectView.as_view(url='/stock/add/')),
    path('supplier', RedirectView.as_view(url='/supplier/')),
    path('supplier/add', RedirectView.as_view(url='/supplier/add/')),
    path('analytics', RedirectView.as_view(url='/analytics/')),

    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),

    path('product/list/', views.product_list, name='product_list'),
    path('product/', views.product_list),
    path('product/add/', views.add_product, name='add_product'),
    path('product/edit/<int:productId>/', views.edit_product, name='edit_product'),
    path('product/delete/<int:productId>/', views.delete_product, name='delete_product'),

    path('category/', views.category_list, name='category_list'),
    path('category/list/', views.category_list),
    path('category/add/', views.add_category, name='add_category'),
    path('category/edit/<int:categoryId>/', views.edit_category, name='edit_category'),
    path('category/delete/<int:categoryId>/', views.delete_category, name='delete_category'),

    path('sales/', views.sale_list, name='sale_list'),
    path('sales/add/', views.add_sale, name='add_sale'),

    path('stock/', views.stock_list, name='stock_list'),
    path('stock/add/', views.add_stock, name='add_stock'),

    path('supplier/', views.supplier_list, name='supplier_list'),
    path('supplier/add/', views.add_supplier, name='add_supplier'),
    path('supplier/edit/<int:supplierId>/', views.edit_supplier, name='edit_supplier'),
    path('supplier/delete/<int:supplierId>/', views.delete_supplier, name='delete_supplier'),

    path('analytics/', views.analytics, name='analytics'),
]