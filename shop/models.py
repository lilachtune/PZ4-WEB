from django.db import models


class Customer(models.Model):
    """Модель покупателя"""
    full_name = models.CharField("ФИО", max_length=200)
    email = models.EmailField("Email")
    phone = models.CharField("Телефон", max_length=20, blank=True)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Покупатель"
        verbose_name_plural = "Покупатели"


class Product(models.Model):
    """Модель товара"""
    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    year = models.PositiveIntegerField("Год выпуска", null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"


class Cart(models.Model):
    """Модель корзины: содержит покупателя и список товаров (через CartItem)"""

    STATUS_CHOICES = [
        ("new", "Новая"),
        ("paid", "Оплачена"),
        ("cancelled", "Отменена"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        verbose_name="Покупатель",
        related_name="carts",
    )
    # Товары связаны с корзиной через промежуточную модель CartItem,
    # которая хранит количество каждого товара
    products = models.ManyToManyField(
        Product,
        through="CartItem",
        verbose_name="Товары",
        related_name="carts",
        blank=True,
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default="new"
    )

    def __str__(self):
        return f"Корзина #{self.pk} ({self.customer.full_name})"

    def is_active(self):
        """Корзина считается неактивной, если она отменена"""
        return self.status != "cancelled"

    is_active.short_description = "Активна"
    is_active.boolean = True

    def products_count(self):
        """Количество позиций (различных товаров) в корзине"""
        return self.items.count()

    products_count.short_description = "Кол-во позиций"

    def total_quantity(self):
        """Суммарное количество единиц товара в корзине"""
        return sum(item.quantity for item in self.items.all())

    total_quantity.short_description = "Кол-во единиц"

    def total_price(self):
        """Итоговая стоимость корзины"""
        return sum(item.quantity * item.product.price for item in self.items.all())

    total_price.short_description = "Итоговая стоимость"

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"


class CartItem(models.Model):
    """Промежуточная модель: товар в корзине и его количество"""

    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE, verbose_name="Корзина", related_name="items"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, verbose_name="Товар"
    )
    quantity = models.PositiveIntegerField("Количество", default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def line_total(self):
        """Стоимость данной позиции (цена * количество)"""
        return self.product.price * self.quantity

    line_total.short_description = "Сумма"

    class Meta:
        verbose_name = "Позиция корзины"
        verbose_name_plural = "Позиции корзины"
