from django.db import models
from django.contrib.auth.models import User


# ==========================
# CATEGORY
# ==========================

class Category(models.Model):

    name = models.CharField(max_length=100)

    image = models.ImageField(upload_to='categories/')

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# ==========================
# PLANT
# ==========================

class Plant(models.Model):

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE
    )

    name = models.CharField(max_length=200)

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    image = models.ImageField(
        upload_to='plants/'
    )

    description = models.TextField()

    # Care Guide

    light = models.CharField(max_length=100)

    water = models.CharField(max_length=100)

    humidity = models.CharField(max_length=100)

    fertilizer = models.CharField(max_length=100)

    # Extra Plant Information

    temperature = models.CharField(
        max_length=100,
        default="18°C - 30°C"
    )

    soil_type = models.CharField(
        max_length=150,
        default="Well-drained Potting Mix"
    )

    pot_size = models.CharField(
        max_length=100,
        default="Medium Pot"
    )

    difficulty = models.CharField(
        max_length=100,
        default="Easy"
    )

    benefits = models.TextField(
        default="Improves air quality."
    )

    stock = models.PositiveIntegerField(default=0)

    featured = models.BooleanField(default=False)

    def __str__(self):
        return self.name


# ==========================
# CART
# ==========================

class Cart(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username


# ==========================
# CART ITEM
# ==========================

class CartItem(models.Model):

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE
    )

    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.plant.price * self.quantity

    def __str__(self):
        return f"{self.plant.name} ({self.quantity})"


# ==========================
# ORDER
# ==========================

class Order(models.Model):

    STATUS = (
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Delivered", "Delivered"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders",
        null=True,
        blank=True
    )

    customer_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(max_length=30)

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.customer_name


# ==========================
# ORDER ITEM
# ==========================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return self.plant.name


# ==========================
# ADDRESS
# ==========================

class Address(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    address = models.TextField()

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    pincode = models.CharField(max_length=10)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


# ==========================
# WISHLIST
# ==========================

class Wishlist(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = ('user', 'plant')

    def __str__(self):
        return f"{self.user.username} - {self.plant.name}"


  # ==========================
# FEEDBACK
# ==========================

class Feedback(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField()

    rating = models.IntegerField()

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name