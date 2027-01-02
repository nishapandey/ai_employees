"""
URL configuration for ai_employees project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from orders import views as orders_views

urlpatterns = [
    path('', orders_views.home, name='home'),
    path('cart/', orders_views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', orders_views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/', orders_views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', orders_views.remove_from_cart, name='remove_from_cart'),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('orders/', include('orders.urls')),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('support/', include('support.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
