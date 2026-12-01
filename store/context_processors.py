from .models import Category


def cart_count(request):

    cart = request.session.get("cart", {})

    # Total quantity of all products in cart
    count = sum(cart.values())

    return {
        "cart_count": count
    }


def plant_categories(request):

    return {
        "categories": Category.objects.all()
    }