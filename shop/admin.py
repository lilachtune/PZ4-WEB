from django.contrib import admin
from django.utils.html import format_html
from .models import Customer, Product, Cart, CartItem


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Админка для покупателей"""
    list_display = ("id", "full_name", "email", "phone")
    search_fields = ("full_name", "email", "phone")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Админка для товаров: можно редактировать описание, год выпуска и добавлять новые товары"""
    list_display = ("id", "name", "price", "year")
    list_filter = ("year",)
    search_fields = ("name", "description")


class CartItemInline(admin.TabularInline):
    """Инлайн-редактирование товаров внутри карточки корзины:
    позволяет добавлять и удалять товары и менять их количество"""
    model = CartItem
    extra = 1
    readonly_fields = ("line_total",)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Админка для корзин: список с основной информацией, фильтрация и поиск"""
    list_display = (
        "id",
        "customer",
        "status_colored",
        "created_at",
        "products_count",
        "total_quantity",
        "total_price",
    )
    list_filter = ("status", "created_at")
    search_fields = ("customer__full_name", "customer__email")
    # Навигация по датам (вверху списка появляется навигатор по годам/месяцам/дням)
    date_hierarchy = "created_at"
    inlines = [CartItemInline]
    readonly_fields = ("created_at", "total_quantity_display", "total_price_display")

    fieldsets = (
        (None, {
            "fields": ("customer", "status", "created_at"),
        }),
        ("Вычисляемые поля", {
            "fields": ("total_quantity_display", "total_price_display"),
        }),
    )

    def status_colored(self, obj):
        """Цветовая подсветка статуса: неактивные (отменённые) корзины выделяются красным"""
        if obj.status == "cancelled":
            return format_html(
                '<span style="color: #fff; background: #e74c3c; padding: 2px 6px; '
                'border-radius: 4px;">{}</span>',
                obj.get_status_display(),
            )
        return obj.get_status_display()

    status_colored.short_description = "Статус"

    def total_quantity_display(self, obj):
        """Суммарное количество единиц товара (для карточки корзины)"""
        return obj.total_quantity()

    total_quantity_display.short_description = "Суммарное кол-во единиц товара"

    def total_price_display(self, obj):
        """Итоговая стоимость корзины (для карточки корзины)"""
        return f"{obj.total_price()} ₽"

    total_price_display.short_description = "Итоговая стоимость корзины"
