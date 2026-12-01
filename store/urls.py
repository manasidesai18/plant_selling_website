from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path(
        '',
        views.home,
        name='home'
    ),

    # SHOP
    path(
        'shop/',
        views.shop,
        name='shop'
    ),

    path(
        'category/<int:id>/',
        views.category_plants,
        name='category'
    ),

    path(
        'plant/<int:id>/',
        views.plant_details,
        name='plant_details'
    ),

    # CART
    path(
        'cart/',
        views.cart,
        name='cart'
    ),

    path(
        'add-cart/<int:id>/',
        views.add_to_cart,
        name='add_cart'
    ),

    path(
        'increase/<int:id>/',
        views.increase_quantity,
        name='increase_quantity'
    ),

    path(
        'decrease/<int:id>/',
        views.decrease_quantity,
        name='decrease_quantity'
    ),

    path(
        'remove/<int:id>/',
        views.remove_cart,
        name='remove_cart'
    ),

    # CHECKOUT
    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    path(
        'order-success/',
        views.order_success,
        name='order_success'
    ),

    path(
        'my-orders/',
        views.my_orders,
        name='my_orders'
    ),

    # ADDRESS
    path(
        'address/',
        views.address,
        name='address'
    ),

    path(
        'add-address/',
        views.add_address,
        name='add_address'
    ),

    path(
        'delete-address/<int:id>/',
        views.delete_address,
        name='delete_address'
    ),

    # AUTHENTICATION
    path(
        'register/',
        views.register,
        name='register'
    ),

    path(
        'login/',
        views.login_user,
        name='login'
    ),

    path(
        'logout/',
        views.logout_user,
        name='logout'
    ),

    # OTHER PAGES
    path(
        'categories/',
        views.categories,
        name='categories'
    ),

    path(
        'about/',
        views.about,
        name='about'
    ),

    path(
        'contact/',
        views.contact,
        name='contact'
    ),

    path(
        'wishlist/',
        views.wishlist,
        name='wishlist'
    ),

    path(
    'add-wishlist/<int:id>/',
    views.add_wishlist,
    name='add_wishlist'
   ),

    path(
    'remove-wishlist/<int:id>/',
    views.remove_wishlist,
    name='remove_wishlist'
),
    # SEARCH
    path(
        'search/',
        views.search,
        name='search'
    ),

    path('feedback/', views.feedback, name='feedback'),

    
]