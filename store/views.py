from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q

from .models import (
    Category,
    Plant,
    Wishlist,
    Order,
    OrderItem,
    Address,
    Feedback,
)


def search(request):

    query = request.GET.get('q', '').strip()

    plants = Plant.objects.all()

    if query:

        plants = plants.filter(
            Q(name__icontains=query) |
            Q(category__name__icontains=query) |
            Q(description__icontains=query)
        ).distinct()

    return render(request, 'search.html', {
        'plants': plants,
        'query': query,
    })
# ======================================
# HOME
# ======================================

def home(request):

    categories = Category.objects.all()

    featured_plants = Plant.objects.filter(featured=True)

    return render(request, "home.html", {
        "categories": categories,
        "featured_plants": featured_plants,
    })


# ======================================
# SHOP
# ======================================

def shop(request):
    plants = Plant.objects.all()
    categories = Category.objects.all()

    return render(request, "shop.html", {
        "plants": plants,
        "categories": categories,
    })

# ======================================
# ALL CATEGORIES
# ======================================

def categories(request):

    categories = Category.objects.all()

    return render(request, "categories.html", {
        "categories": categories,
    })


# ======================================
# SINGLE CATEGORY
# ======================================

def category_plants(request, id):
    category = get_object_or_404(Category, id=id)
    plants = Plant.objects.filter(category=category)
    categories = Category.objects.all()

    return render(request, "category.html", {
        "category": category,
        "plants": plants,
        "categories": categories,
    })


# ======================================
# PLANT DETAILS
# ======================================

def plant_details(request, id):
    plant = get_object_or_404(Plant, id=id)
    categories = Category.objects.all()

    return render(request, "plant_details.html", {
        "plant": plant,
        "categories": categories,
    })


# ======================================
# ADD TO CART
# ======================================

def add_to_cart(request, id):

    plant = get_object_or_404(Plant, id=id)

    # Check stock
    if plant.stock <= 0:
        messages.error(request, f"{plant.name} is currently out of stock.")
        return redirect(request.META.get("HTTP_REFERER", "shop"))

    cart = request.session.get("cart", {})

    id = str(id)

    # Add / increase quantity
    if id in cart:

        # Don't allow quantity above available stock
        if cart[id] < plant.stock:
            cart[id] += 1
        else:
            messages.warning(
                request,
                f"Only {plant.stock} {plant.name} available in stock."
            )
            return redirect(request.META.get("HTTP_REFERER", "shop"))

    else:

        cart[id] = 1

    request.session["cart"] = cart
    request.session.modified = True

    # Success message
    messages.success(
        request,
        f"{plant.name} added to cart."
    )

    # Stay on the current page
    return redirect(request.META.get("HTTP_REFERER", "shop"))

# ======================================
# CART PAGE
# ======================================

def cart(request):

    cart = request.session.get(
        "cart",
        {}
    )

    cart_items = []

    total = 0

    total_items = 0

    updated_cart = {}

    for plant_id, quantity in cart.items():

        plant = get_object_or_404(
            Plant,
            id=plant_id
        )

        # Remove invalid quantity
        if quantity <= 0:
            continue

        # If plant is now out of stock
        if plant.stock <= 0:

            messages.warning(
                request,
                f"{plant.name} is out of stock and was removed from your cart."
            )

            continue

        # If cart quantity is greater than available stock
        if quantity > plant.stock:

            quantity = plant.stock

            messages.warning(
                request,
                f"Only {plant.stock} {plant.name} available. Cart quantity updated."
            )

        subtotal = plant.price * quantity

        total += subtotal

        total_items += quantity

        updated_cart[plant_id] = quantity

        cart_items.append({
            "plant": plant,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    # Save corrected cart
    request.session["cart"] = updated_cart

    request.session.modified = True

    return render(
        request,
        "cart.html",
        {
            "cart_items": cart_items,
            "total": total,
            "total_items": total_items,
        }
    )


# ======================================
# INCREASE QUANTITY
# ======================================

def increase_quantity(request, id):

    plant = get_object_or_404(
        Plant,
        id=id
    )

    cart = request.session.get(
        "cart",
        {}
    )

    id = str(id)

    if id not in cart:
        return redirect("cart")

    current_quantity = cart[id]

    if plant.stock <= 0:

        del cart[id]

        request.session["cart"] = cart
        request.session.modified = True

        messages.error(
            request,
            f"{plant.name} is out of stock."
        )

        return redirect("cart")

    if current_quantity >= plant.stock:

        messages.warning(
            request,
            f"Only {plant.stock} {plant.name} available."
        )

        return redirect("cart")

    cart[id] = current_quantity + 1

    request.session["cart"] = cart

    request.session.modified = True

    return redirect("cart")


# ======================================
# DECREASE QUANTITY
# ======================================

def decrease_quantity(request, id):

    cart = request.session.get("cart", {})

    id = str(id)

    if id in cart:

        if cart[id] > 1:

            cart[id] -= 1

        else:

            del cart[id]

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")


# ======================================
# REMOVE FROM CART
# ======================================

def remove_cart(request, id):

    cart = request.session.get("cart", {})

    id = str(id)

    if id in cart:

        del cart[id]

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(request, "Plant removed from cart.")

    return redirect("cart")

# ======================================
# CHECKOUT
# ======================================

# ======================================
# CHECKOUT
# ======================================

@login_required(login_url="login")
def checkout(request):

    # Get cart from session
    cart = request.session.get("cart", {})

    # If cart is empty
    if not cart:
        messages.warning(
            request,
            "Your cart is empty."
        )
        return redirect("cart")

    # Get user's addresses
    addresses = Address.objects.filter(
        user=request.user
    )

    # User must have an address
    if not addresses.exists():
        messages.warning(
            request,
            "Please add an address first."
        )
        return redirect("add_address")

    # Prepare cart items
    cart_items = []
    total = 0

    for plant_id, quantity in cart.items():

        plant = get_object_or_404(
            Plant,
            id=plant_id
        )

        # Check stock before showing checkout
        if plant.stock < quantity:
            messages.error(
                request,
                f"Only {plant.stock} {plant.name} available."
            )
            return redirect("cart")

        subtotal = plant.price * quantity

        total += subtotal

        cart_items.append({
            "plant": plant,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    # ======================================
    # PLACE ORDER
    # ======================================

    if request.method == "POST":

        # Get selected address
        address_id = request.POST.get("address")

        selected_address = get_object_or_404(
            Address,
            id=address_id,
            user=request.user
        )

        # We only allow Cash on Delivery
        payment_method = "Cash on Delivery"

        # Check stock again before creating order
        for item in cart_items:

            plant = item["plant"]
            quantity = item["quantity"]

            if plant.stock < quantity:

                messages.error(
                    request,
                    f"Only {plant.stock} {plant.name} available."
                )

                return redirect("cart")

        # Create order
        order = Order.objects.create(
            user=request.user,

            customer_name=selected_address.full_name,

            email=request.user.email,

            phone=selected_address.phone,

            address=selected_address.address,

            city=selected_address.city,

            pincode=selected_address.pincode,

            total=total,

            payment_method=payment_method,

            status="Pending",
        )

        # Create order items
        for item in cart_items:

            plant = item["plant"]
            quantity = item["quantity"]

            OrderItem.objects.create(

                order=order,

                plant=plant,

                quantity=quantity,

                price=plant.price,
            )

            # Reduce stock
            plant.stock -= quantity

            plant.save()

        # Clear cart
        request.session["cart"] = {}

        request.session.modified = True

        messages.success(
            request,
            "Order placed successfully."
        )

        return redirect("order_success")

    # Show checkout page
    return render(
        request,
        "checkout.html",
        {
            "cart_items": cart_items,
            "total": total,
            "addresses": addresses,
        }
    )

# ======================================
# ORDER SUCCESS
# ======================================

@login_required(login_url='login')
def order_success(request):

    return render(request, "order_success.html")


# ======================================
# MY ORDERS
# ======================================

@login_required(login_url='login')
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items__plant"
    ).order_by("-created_at")

    return render(request, "my_orders.html", {
        "orders": orders,
    })


# ======================================
# REGISTER
# ======================================

def register(request):

    if request.method == "POST":

        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():

            messages.error(request, "Username already exists.")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            "Account created successfully. Please login."
        )

        return redirect("login")

    return render(request, "register.html")


# ======================================
# LOGIN
# ======================================

def login_user(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        username = request.POST.get("username").strip()

        password = request.POST.get("password")

        # Login using Email
        if "@" in username:

            try:

                user_obj = User.objects.get(email=username)

                username = user_obj.username

            except User.DoesNotExist:

                pass

        user = authenticate(

            request,

            username=username,

            password=password

        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                f"Welcome {user.username} 🌿"
            )

            next_url = request.GET.get("next")

            if next_url:

                return redirect(next_url)

            return redirect("home")

        else:

            messages.error(
                request,
                "Invalid Username/Email or Password."
            )

    return render(request, "login.html")


# ======================================
# LOGOUT
# ======================================

@login_required(login_url='login')
def logout_user(request):

    logout(request)

    messages.success(
        request,
        "Logged out successfully."
    )

    return redirect("home")


# ======================================
# ADDRESS LIST
# ======================================

@login_required(login_url='login')
def address(request):

    addresses = Address.objects.filter(
        user=request.user
    )

    return render(request, "address.html", {
        "addresses": addresses,
    })


# ======================================
# ADD ADDRESS
# ======================================

@login_required(login_url='login')
def add_address(request):

    if request.method == "POST":

        Address.objects.create(

            user=request.user,

            full_name=request.POST["full_name"],

            phone=request.POST["phone"],

            address=request.POST["address"],

            city=request.POST["city"],

            state=request.POST["state"],

            pincode=request.POST["pincode"]

        )

        messages.success(
            request,
            "Address Added Successfully."
        )

        return redirect("address")

    return render(request, "add_address.html")


# ======================================
# DELETE ADDRESS
# ======================================

@login_required(login_url='login')
def delete_address(request, id):

    address = get_object_or_404(
        Address,
        id=id,
        user=request.user
    )

    address.delete()

    messages.success(
        request,
        "Address deleted successfully."
    )

    return redirect("address")


# ======================================
# ABOUT PAGE
# ======================================

def about(request):
    categories = Category.objects.all()

    return render(request, "about.html", {
        "categories": categories,
    })


# ======================================
# CONTACT PAGE
# ======================================
def contact(request):
    categories = Category.objects.all()

    return render(request, "contact.html", {
        "categories": categories,
    })
# ======================================
# WISHLIST
# ======================================
# ======================================
# WISHLIST
# ======================================

@login_required(login_url="login")
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related("plant", "plant__category")

    return render(request, "wishlist.html", {
        "wishlist_items": wishlist_items
    })


@login_required(login_url="login")
def add_wishlist(request, id):

    plant = get_object_or_404(Plant, id=id)

    Wishlist.objects.get_or_create(
        user=request.user,
        plant=plant
    )

    messages.success(
        request,
        f"{plant.name} added to your wishlist."
    )

    return redirect("wishlist")

# ======================================
# REMOVE FROM WISHLIST
# ======================================

@login_required(login_url="login")
def remove_wishlist(request, id):

    wishlist_item = get_object_or_404(
        Wishlist,
        user=request.user,
        plant_id=id
    )

    wishlist_item.delete()

    messages.success(
        request,
        "Plant removed from your wishlist."
    )

    return redirect("wishlist")

def feedback(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        rating = request.POST.get("rating")
        message = request.POST.get("message")

        Feedback.objects.create(
            name=name,
            email=email,
            rating=rating,
            message=message
        )

        messages.success(
            request,
            "Thank you for your feedback!"
        )

        return redirect("feedback")

    return render(request, "feedback.html")