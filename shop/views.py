from django.shortcuts import render
from .models import Cart


def cart_list(request):
    """Отображает список всех корзин с информацией о покупателе, товарах, дате создания и статусе"""
    carts = Cart.objects.select_related("customer").prefetch_related("items__product").all()
    return render(request, "shop/cart_list.html", {"carts": carts})
