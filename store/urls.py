from django.contrib import admin
from django.urls import path
from store import views

urlpatterns = [

    # ================= Landing & Home =================
    path('', views.landing_page, name='landing'),
    path('home/', views.home, name='home'),

    # ================= Authentication =================
    path('signup/', views.Signup.as_view(), name='signup'),
    path('login/', views.Login.as_view(), name='login'),
    path('logout/', views.logout, name='logout'),
    path('customer_profile/', views.customer_profile, name='customer-profile'),
    path('edit-profile/', views.edit_customer_profile, name='edit-customer-profile'),
    path('edit-address/', views.edit_customer_profile, name='edit-address'),
    path('change-username/', views.change_username, name='change-username'),
    path('change-password/', views.change_password, name='change-password'),


    # ================= Password =================
    path('forgot-password/', views.Forgot_password.as_view(), name='forgot-password'),

    # ================= Product =================
    path('product-detail/<int:pk>/', views.productdetail, name='product-detail'),
    path('create-razorpay-order/', views.create_razorpay_order, name='create-razorpay-order'),
    path('verify-payment/', views.verify_payment, name='verify-payment'),
    path('payment-options/', views.payment_options, name='payment-options'),
    path('place-offline-order/', views.place_offline_order, name='place-offline-order'),
    path('search/', views.search, name='search'),


    # ================= Cart =================

    path('add_to_cart/', views.add_to_cart, name='add_to_cart'),
    path('show_cart/', views.show_cart, name='show_cart'),
    path('plus_cart/', views.plus_cart, name='plus_cart'),
    path('minus_cart/', views.minus_cart, name='minus_cart'),
    path('remove_cart/', views.remove_cart, name='remove_cart'),
    path('add-to-wishlist/', views.add_to_wishlist, name='add-to-wishlist'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('remove-from-wishlist/<int:id>/', views.remove_from_wishlist, name='remove-from-wishlist'),
    path('add-review/', views.add_review, name='add-review'),
    # legacy aliases (if still used elsewhere)
    path('create-order/', views.create_razorpay_order),





    


    # ================= Order =================
    path('checkout/', views.checkout, name='checkout'),
    path('order/', views.order, name='order'),

    # ================= Social Auth (Placeholder) =================
    path('auth/facebook/', views.auth_facebook, name='auth-facebook'),
    path('auth/google/', views.auth_google, name='auth-google'),

]
