from django.shortcuts import render
from django.http import HttpResponse
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.hashers import make_password
from django.views import View
from django.conf import settings
import razorpay




def landing_page(request):
    return render(request, 'index.html')



from .models.customer import Customer
from .models.product import Product
from .models.category import Category
from .models.cart import Cart
from .models.order import OrderDetail
from .models.wishlist import Wishlist
from .models.review import Review



from django.db.models import Q
from django.http import JsonResponse
from django.db.models import F, Sum
from decimal import Decimal
from django.shortcuts import get_object_or_404
from django.db.models import Avg

#=====================cart total =====================#
# helper for determining whether GST should be charged on a product.
# we consider an item taxable when its category name contains one of a set of
# electronics-related keywords. the list can be extended as you add new
# categories (e.g. "laptops", "mobiles", "electronics", etc.).
ELECTRONICS_KEYWORDS = [
    "electronic",
    "laptop",
    "mobile",
    "phone",
    "computer",
    "tv",
    "camera",
]

def _is_taxable(product):
    if not product or not product.category:
        return False
    name = product.category.name.strip().lower()
    return any(kw in name for kw in ELECTRONICS_KEYWORDS)


def cart_totals(email):
    cart = Cart.objects.filter(email=email)
    subtotal = 0
    gst = 0
    for item in cart:
        line = item.product.price * item.quantity
        subtotal += line
        if _is_taxable(item.product):
            try:
                gst += line * item.product.gst_rate
            except Exception:
                # fallback to default rate if column missing or None
                gst += line * 0.18
    gst = round(gst, 2)

    # free delivery for orders ₹100 or more
    delivery = 0 if subtotal >= 100 else (50 if subtotal > 0 else 0)
    total = subtotal + gst + delivery
    items = sum(item.quantity for item in cart)

    return {
        "items": items,
        "subtotal": subtotal,
        "gst": gst,
        "delivery": delivery,
        "total": total
    }




#==================Home========================#


from django.db.models import Avg


def home(request):
    category = Category.objects.all()
    category_id = request.GET.get('category')
    email = request.session.get('email')

    # FILTER BY CATEGORY
    if category_id:
        products = Product.objects.filter(category_id=category_id)
    else:
        products = Product.objects.all()

    # ADD wishlist + rating info
    for product in products:
        # ⭐ Average rating
        product.avg_rating = Review.objects.filter(
            product=product
        ).aggregate(Avg('rating'))['rating__avg'] or 0

        # ❤️ Wishlist check
        if email:
            product.in_wishlist = Wishlist.objects.filter(
                product=product,
                email=email
            ).exists()
        else:
            product.in_wishlist = False

    return render(request, 'home.html', {
        'products': products,
        'category': category
    })


#===========================SignUp===========================#


class Signup(View):
    def get(self, request):
        return render(request, 'signup.html')

    def post(self, request):
        postData = request.POST
        first_name = postData.get('first_name')
        last_name = postData.get('last_name')
        email = postData.get('email')
        mobile = postData.get('mobile')
        password = postData.get('password')

        # validation
        value = {
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'mobile': mobile
        }
        error_message = None

        customer = Customer(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=mobile,
            password=make_password(password)
        )

        if not first_name:
            error_message = "First Name Required !!"
        elif len(first_name) < 2:
            error_message = "First Name must be 2 char long or more"
        elif not last_name:
            error_message = "Last Name Required !!"
        elif len(last_name) < 2:
            error_message = "Last Name must be 2 char long or more"
        elif not email:
            error_message = "Email Required !!"
        elif not mobile:
            error_message = "Phone Number Required !!"
        elif len(mobile) < 10:
            error_message = "Phone Number must be 10 char Long"
        elif not password:
            error_message = "Password Required !!"
        elif len(password) < 6:
            error_message = "Password must be at least 6 characters long"
        elif customer.isExists():
            error_message = 'Email Address Already Registered..'
        elif customer.isPhoneExists():
            error_message = 'Mobile Number Already Registered..'

        # saving
        if not error_message:
            customer.register()
            messages.success(request, 'Congratulations! Registered successfully.')
            return redirect('login')
        else:
            messages.error(request, error_message)
            return render(request, 'signup.html', {'values': value})


#=========================Login============================#


class Login(View):
    def get(self, request):
        return render(request, 'login.html')

    def post(self, request):
        postData = request.POST
        email = postData.get('email')
        password = postData.get('password')

        value = {
            'email': email,
        }
        error_message = None

        customer = Customer(
            email=email,
            password=password
        )

        if not email:
            error_message = "Email Required !!"
        elif not password:
            error_message = "Password Required !!"

        if not error_message:
            messages.success(request, 'Login successful!')
            request.session['email'] = email
            request.session['password'] = password
            return redirect('home')
        else:
            messages.error(request, error_message)
            return render(request, 'login.html', {'values': value})
        

#=============================Forgot Password==============================#


class Forgot_password(View):
    def get(self, request):
        return render(request, 'forgot_password.html')

    def post(self, request):
        postData = request.POST
        email = postData.get('email')
        mobile = postData.get('mobile')
        new_password = postData.get('new_password')
        confirm_password = postData.get('confirm_password')

        try:
            customer = Customer.objects.get(email=email, phone=mobile)
            if new_password != confirm_password:
                messages.error(request, "Passwords don't match!")
            elif len(new_password) < 5:
                messages.error(request, "Password must be 5 char long")
            else:
                customer.password = make_password(new_password)
                customer.save()
                messages.success(request, 'Your password has been reset successfully!')
                return redirect('login')
        except Customer.DoesNotExist:
            messages.error(request, "No account found with this email and mobile number!")

        return render(request, 'forgot_password.html')


#===================Product Detail===========================#

def productdetail(request, pk):
    product = get_object_or_404(Product, pk=pk)

    totalitem = 0
    item_already_in_cart = False
    first_name = ""

    # ⭐ Average rating
    avg_rating = Review.objects.filter(
        product=product
    ).aggregate(Avg('rating'))['rating__avg'] or 0

    if request.session.get('email'):
        email = request.session['email']

        # ✅ SAFE customer fetch (NO crash)
        customer = Customer.objects.filter(email=email).first()
        if customer:
            first_name = customer.first_name

        totalitem = Cart.objects.filter(email=email).count()
        item_already_in_cart = Cart.objects.filter(
            email=email,
            product=product
        ).exists()

    data = {
        'product': product,
        'avg_rating': round(avg_rating, 1),
        'item_already_in_cart': item_already_in_cart,
        'first_name': first_name,
        'totalitem': totalitem,
        'reviews': Review.objects.filter(product=product)
    }

    return render(request, 'productdetail.html', data)


    #=======================wishlist================#
    

def add_to_wishlist(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    product_id = request.GET.get('prod_id')
    product = Product.objects.get(id=product_id)

    # prevent duplicate wishlist
    exists = Wishlist.objects.filter(email=email, product=product).exists()
    if not exists:
        Wishlist.objects.create(email=email, product=product)
        messages.success(request, "Added to wishlist")

    return redirect(f"/product-detail/{product_id}")


def wishlist(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    items = Wishlist.objects.filter(email=email)

    return render(request, 'wishlist.html', {
        'wishlist_items': items
    })
#======================remove from wishlist=================#
def remove_from_wishlist(request, id):
    Wishlist.objects.filter(id=id).delete()
    return redirect('wishlist')


#=========================Customer Profile========================#

def customer_profile(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    customer = Customer.objects.get(email=email)
    orders = OrderDetail.objects.filter(user=email).order_by('-order_date')[:5]  # Last 5 orders

    return render(request, 'customer_profile.html', {
        'customer': customer,
        'order': orders
    })



#==================customer details edit===============================#
def edit_customer_profile(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    customer = Customer.objects.get(email=email)

    if request.method == 'POST':
        customer.first_name = request.POST.get('first_name')
        customer.last_name = request.POST.get('last_name')
        customer.phone = request.POST.get('phone')
        customer.address = request.POST.get('address')

        customer.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('customer-profile')

    return render(request, 'edit_customer_detail.html', {
        'customer': customer
    })




#===================Reviews=====================#


def add_review(request):
    if not request.session.get('email'):
        return redirect('login')

    if request.method == "POST":
        product_id = request.POST.get('product_id')
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        email = request.session['email']

        # prevent duplicate review
        if Review.objects.filter(product_id=product_id, email=email).exists():
            messages.error(request, "You already reviewed this product.")
            return redirect(f"/product-detail/{product_id}")

        Review.objects.create(
            product_id=product_id,
            email=email,
            rating=int(rating),
            comment=comment
        )

        messages.success(request, "Review submitted successfully!")
        return redirect(f"/product-detail/{product_id}")


#=======================change Username============================#
def change_username(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    customer = Customer.objects.get(email=email)

    if request.method == 'POST':
        new_first = request.POST.get('first_name')
        new_last = request.POST.get('last_name')

        customer.first_name = new_first
        customer.last_name = new_last
        customer.save()

        messages.success(request, "Username updated successfully!")
        return redirect('customer-profile')

    return render(request, 'change_username.html', {
        'customer': customer
    })



#=========================change Password===========================#
from django.contrib.auth.hashers import check_password, make_password

def change_password(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    customer = Customer.objects.get(email=email)

    if request.method == 'POST':
        old = request.POST.get('old_password')
        new = request.POST.get('new_password')
        confirm = request.POST.get('confirm_password')

        if not check_password(old, customer.password):
            messages.error(request, "Old password is incorrect")
        elif new != confirm:
            messages.error(request, "Passwords do not match")
        elif len(new) < 5:
            messages.error(request, "Password must be at least 5 characters")
        else:
            customer.password = make_password(new)
            customer.save()
            messages.success(request, "Password changed successfully")
            return redirect('customer-profile')

    return render(request, 'change_password.html')






#===================Logout===============================#

def logout(request):
    if request.session.has_key('email'):
        del request.session["email"]
        return redirect('login')
    else:
        return redirect('login')


#=================Add to Cart=====================#
def add_to_cart(request):
    email = request.session['email']
    product_id = request.GET.get('prod_id')
    product_name = Product.objects.get(id=product_id)
    product = Product.objects.filter(id=product_id)
    # If the same product is already in the user's cart, increment quantity
    existing = Cart.objects.filter(product=product_name, email=email).first()
    if existing:
        existing.quantity += 1
        existing.save()
    else:
        # create new cart item
        for p in product:
            image = p.image
            price = p.price
            Cart(email=email, product=product_name, image=image, price=price).save()
    return redirect(f"/product-detail/{product_id}")




# ================= SHOW CART ================= #
from django.db import OperationalError


def show_cart(request):
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    try:
        cart = Cart.objects.filter(email=email)
    except OperationalError as exc:
        # database schema is not up-to-date
        print('error querying cart:', exc)
        return render(request, 'show_cart.html', {
            'cart': [],
            'total_amount': 0,
            'gst_amount': 0,
            'delivery_charge': 0,
            'final_amount': 0,
            'total_items': 0,
            'db_error': 'Database column missing – please run migrations (makemigrations/migrate).',
        })

    total_amount = 0
    total_items = 0
    gst_amount = 0

    for item in cart:
        item.subtotal = item.product.price * item.quantity
        total_amount += item.subtotal
        total_items += item.quantity
        # accumulate GST using product-specific rate, but only for taxable categories
        if _is_taxable(item.product):
            try:
                rate = item.product.gst_rate
            except Exception as exc:
                print('warning: could not read gst_rate for product', item.product_id, exc)
                rate = 0.18
            gst_amount += item.subtotal * rate

    # round GST after summing individual amounts
    gst_amount = round(gst_amount, 2)

    # free delivery for orders ₹100 or more
    if total_amount >= 100:
        DELIVERY_CHARGE = 0
    else:
        DELIVERY_CHARGE = 50 if total_amount > 0 else 0

    final_amount = round(total_amount + gst_amount + DELIVERY_CHARGE, 2)

    return render(request, 'show_cart.html', {
        'cart': cart,
        'total_amount': total_amount,
        'gst_amount': gst_amount,
        'delivery_charge': DELIVERY_CHARGE,
        'final_amount': final_amount,
        'total_items': total_items
    })


#=================== cart response =================#
def cart_response(email, prod_id):
    cart = Cart.objects.filter(email=email)

    total_amount = 0
    total_items = 0
    gst = 0

    for item in cart:
        line = item.product.price * item.quantity
        total_amount += line
        total_items += item.quantity
        if _is_taxable(item.product):
            try:
                rate = item.product.gst_rate
            except Exception as exc:
                print('warning: could not read gst_rate for product', item.product_id, exc)
                rate = 0.18
            gst += line * rate

    gst = round(gst, 2)
    if total_amount >= 100:
        delivery = 0
    else:
        delivery = 50 if total_amount > 0 else 0
    final = round(total_amount + gst + delivery, 2)

    item = Cart.objects.get(product_id=prod_id, email=email)

    return JsonResponse({
        'id': prod_id,
        'quantity': item.quantity,
        'subtotal': item.product.price * item.quantity,
        'total_amount': total_amount,
        'gst': gst,
        'delivery': delivery,
        'final_amount': final,
        'total_items': total_items
    })


# ================= PLUS CART ================= #
def plus_cart(request):
    email = request.session.get('email')
    pid = request.GET.get('prod_id')

    cart = Cart.objects.get(email=email, product_id=pid)
    if cart.quantity < cart.product.stock:
        cart.quantity += 1
        cart.save()

    totals = cart_totals(email)

    return JsonResponse({
        "qty": cart.quantity,
        "item_subtotal": cart.quantity * cart.product.price,
        **totals
    })

# ================= MINUS CART ================= #
def minus_cart(request):
    email = request.session.get('email')
    pid = request.GET.get('prod_id')

    cart = Cart.objects.get(email=email, product_id=pid)
    if cart.quantity > 1:
        cart.quantity -= 1
        cart.save()

    totals = cart_totals(email)

    return JsonResponse({
        "qty": cart.quantity,
        "item_subtotal": cart.quantity * cart.product.price,
        **totals
    })


# ================= REMOVE CART ================= #
def remove_cart(request):
    email = request.session.get('email')
    pid = request.GET.get('prod_id')

    Cart.objects.filter(email=email, product_id=pid).delete()
    totals = cart_totals(email)

    return JsonResponse(totals)
    

# ---------- Social auth stubs (placeholders) ----------#
def auth_facebook(request):
    """Basic placeholder: redirect to Facebook login page.
    Replace with real OAuth flow (django-allauth or social-auth) when ready.
    """
    return redirect('https://www.facebook.com/login.php')


def auth_google(request):
    """Basic placeholder: redirect to Google sign-in page.
    Replace with real OAuth flow when ready.
    """
    return redirect('https://accounts.google.com/signin')

#================checkout===================#
def checkout(request):
    totalitem = 0
    if request.session.has_key('email'):
        email = request.session['email']
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        cart_products = Cart.objects.filter(email=email)
        for c in cart_products:
            quantity = c.quantity
            price = c.price
            product_name = c.product
            # prefer the product's image field if available, otherwise fallback to
            # whatever was stored in the cart row (might be blank).
            image = c.product.image or c.image

            OrderDetail(
                user=email,
                product_name=product_name,
                quantity=quantity,
                image=image,
                price=price,
                status='Packed',
            ).save()

        
        # Delete all cart items after saving orders
        cart_products.delete()
        totalitem = len(Cart.objects.filter(email=email))
        customer = Customer.objects.filter(email=email)
        for c in customer:
            first_name = c.first_name

        data ={
            'first_name': first_name,
            'totalitem': totalitem,
        }
        
        return render(request,'empty_cart.html',data)
    else:
        return redirect('login')
    
    


#====order=======#
def order(request):
    totalitem = 0
    if request.session.has_key('email'):
        email = request.session['email']
        

        totalitem = len(Cart.objects.filter(email=email))
        customer = Customer.objects.filter(email=email)
        for c in customer:
            first_name = c.first_name
            order = OrderDetail.objects.filter(user=email)

            data = {
            'order': order,
            'first_name': first_name,
            'totalitem': totalitem

            }

            
            if order:
                return render(request, 'order.html',data)
            else:
                return render(request, 'empty_order.html',data)

        
    else:
        return redirect('login')
    
#===========================razorpay==========================#
from django.views.decorators.csrf import csrf_exempt

client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)

# payment mode classifications
OFFLINE_METHODS = {"Cash on Delivery", "COD", "cash", "pay later", "EMI"}

def create_razorpay_order(request):
    if not request.session.get('email'):
        return JsonResponse({'error': 'Login required'})

    # debug log current credentials (will show placeholder if not set)
    print('create_razorpay_order: key=', settings.RAZORPAY_KEY_ID,
          'secret=', settings.RAZORPAY_KEY_SECRET,
          'dummy_mode=', settings.USE_RAZORPAY_DUMMY)

    cart_items = Cart.objects.filter(email=request.session['email'])
    if not cart_items.exists():
        return JsonResponse({'error': 'Cart is empty. Add products before paying.'})

    # Development dummy mode: return a fake order so the frontend can
    # exercise the checkout UI without needing real Razorpay credentials.
    if settings.USE_RAZORPAY_DUMMY:
        amount = sum(item.product.price * item.quantity for item in cart_items)
        amount = int(amount * 100)
        return JsonResponse({
            'order_id': 'dummy_order_12345',
            'amount': amount,
            'key': 'rzp_test_dummykey',
            'dummy_mode': True
        })

    # Ensure keys are present and not using dummy defaults
    if (not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET
            or settings.RAZORPAY_KEY_ID.startswith('rzp_test_xxxxxxxxx')
            or settings.RAZORPAY_KEY_SECRET == 'xxxxxxxxxxxxxx'):
        # If the project is running in dummy mode this check would already have
        # returned above; otherwise, report the misconfiguration.
        return JsonResponse({
            'error': 'Payment unavailable – Razorpay keys missing. Contact admin or set RAZORPAY_* environment variables.'
        })

    cart_items = Cart.objects.filter(email=request.session['email'])

    amount = 0
    for item in cart_items:
        amount += item.product.price * item.quantity

    amount = int(amount * 100)  # Razorpay uses paise

    try:
        order = client.order.create({
            'amount': amount,
            'currency': 'INR',
            'payment_capture': 1
        })
    except razorpay.errors.BadRequestError as e:
        # log or print for debugging
        print('Razorpay order creation failed:', e)
        return JsonResponse({'error': 'Razorpay API error, check credentials'})

    return JsonResponse({
        'order_id': order['id'],
        'amount': amount,
        'key': settings.RAZORPAY_KEY_ID
    })

#=======================payment options and offline/online handlers==================

def payment_options(request):
    """Show user a page where they can pick a payment method.

    The UI will present various logos; the behaviour is handled by client-side
    JavaScript which either posts to ``/place-offline-order/`` for offline
    methods (COD, Pay Later, etc.) or kicks off the Razorpay flow for online
    methods.
    """
    if not request.session.get('email'):
        return redirect('login')

    email = request.session['email']
    cart_items = Cart.objects.filter(email=email)
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty')
        return redirect('show_cart')

    totals = cart_totals(email)
    customer = Customer.objects.filter(email=email).first()
    return render(request, 'payment_options.html', {
        'cart': cart_items,
        'totals': totals,
        'customer': customer
    })


@csrf_exempt
def place_offline_order(request):
    # AJAX endpoint invoked when the user selects an offline mode.
    if not request.session.get('email'):
        return JsonResponse({'error': 'login required'}, status=403)

    method = request.POST.get('method', '').strip()
    if method.lower() not in {m.lower() for m in OFFLINE_METHODS}:
        return JsonResponse({'error': 'invalid method'}, status=400)

    email = request.session['email']
    cart_items = Cart.objects.filter(email=email)
    if not cart_items.exists():
        return JsonResponse({'error': 'empty cart'}, status=400)

    # Get EMI details if payment method is EMI
    emi_details = None
    if method.lower() == 'emi':
        emi_details = request.POST.get('emi_bank', '').strip()
        if not emi_details:
            return JsonResponse({'error': 'emi_bank required for EMI'}, status=400)

    for item in cart_items:
        order = OrderDetail.objects.create(
            user=email,
            product_name=item.product.name,
            image=item.product.image,
            quantity=item.quantity,
            price=item.product.price,
            status='Pending',  # payment to be collected later
            payment_method=method,
            emi_details=emi_details
        )
    cart_items.delete()
    return JsonResponse({'status': 'success'})


#=======================verify Payment==================#
@csrf_exempt
def verify_payment(request):
    data = request.POST

    # in dummy mode the client will send a 'dummy' field; skip
    # signature verification entirely and just mark the order paid.
    if settings.USE_RAZORPAY_DUMMY and data.get('dummy'):
        verified = True
    else:
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': data['razorpay_order_id'],
                'razorpay_payment_id': data['razorpay_payment_id'],
                'razorpay_signature': data['razorpay_signature']
            })
            verified = True
        except Exception as e:
            print('payment signature verification failed:', e)
            verified = False

    if not verified:
        return JsonResponse({'status': 'failure'})

    # ✅ PAYMENT SUCCESS → PLACE ORDER
    email = request.session['email']
    cart_items = Cart.objects.filter(email=email)

    for item in cart_items:
        OrderDetail.objects.create(
            user=email,
            product_name=item.product.name,
            image=item.product.image,  # copy image reference so template can show it
            quantity=item.quantity,
            price=item.product.price,
            status='Paid',
            payment_method='Card'  # Razorpay is Card payment
        )

    cart_items.delete()
    return JsonResponse({'status': 'success'})


#==================Search=========================#
def search(request):
    totalitem = 0
    if request.session.has_key('email'):
        email = request.session['email']
        query = request.GET.get('query')
        #print(query)
        search = Product.objects.filter(name__contains=query)
        category = Category.get_all_categories()
        totalitem = len(Cart.objects.filter(email=email))
        customer = Customer.objects.filter(email=email)
        for c in customer:
            first_name = c.first_name

            data={
                'first_name': first_name,
                'totalitem': totalitem,
                'search': search,
                'category': category,
                'query': query
            }



            return render(request,'search.html',data)
    else:
        return redirect('login')  
        


   