from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'loja'

urlpatterns = [
    path('', views.home, name='home'),
    path('produtos/', views.produtos, name='produtos'),
    path('produto/<slug:slug>/', views.produto_detalhe, name='produto_detalhe'),
    path('departamento/<slug:departamento_slug>/', views.produtos_por_departamento, name='produtos_por_departamento'),
    path('departamento/<slug:departamento_slug>/categoria/<slug:categoria_slug>/', views.produtos_por_categoria, name='produtos_por_categoria'),
    path('departamentos/', views.departamentos, name='departamentos'),
    
    path('carrinho/', views.carrinho, name='carrinho'),
    path('contato/', views.contato, name='contato'),
    path('sobre/', views.sobre, name='sobre'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/increase/<int:product_id>/', views.cart_increase, name='cart_increase'),
    path('cart/decrease/<int:product_id>/', views.cart_decrease, name='cart_decrease'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),

    # API para o carrinho (AJAX)
    path('api/cart/add/', views.cart_add_ajax, name='cart_add_ajax'),
    path('api/calcular-frete/', views.calcular_frete, name='calcular_frete'),

    # Contas
    path('login/', auth_views.LoginView.as_view(template_name='loja/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('perfil/', views.perfil, name='perfil'),
]