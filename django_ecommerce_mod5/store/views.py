from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import datetime
from .models import Product, Order, OrderItem, ShippingAddress, Customer, Vendor
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import get_object_or_404,redirect
from .forms import MessageForm
from django.db.models import Q

# -------------------- Store page with vendor filtering --------------------


def store(request):
    vendor_id = request.GET.get('vendor')
    search_query = request.GET.get('search', '').strip()

    # Only Meraj and Durani vendors in dropdown
    vendors = Vendor.objects.filter(
        shop_name__in=['Meraj Accessories', 'Durani Textbooks'], 
        is_active=True
    ).order_by('shop_name')

    if vendor_id:
        base_products = Product.objects.filter(vendor__id=vendor_id)
        selected_vendor = Vendor.objects.get(id=vendor_id)
    else:
        base_products = Product.objects.all()
        selected_vendor = None

    highlighted_ids = []

    if search_query:
        searched_products = base_products.filter(name__icontains=search_query)
        highlighted_ids = list(searched_products.values_list('id', flat=True))
        base_products = list(searched_products) + list(base_products.exclude(id__in=highlighted_ids))
    else:
        base_products = list(base_products)

    products = base_products

    cartItems = 0

    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
            cartItems = order.get_cart_items
        except Customer.DoesNotExist:
            cartItems = 0
    else:
        cartItems = 0

    context = {
        'products': products,
        'cartItems': cartItems,
        'vendors': vendors,
        'selected_vendor': selected_vendor,
        'highlighted_ids': highlighted_ids,
    }
    return render(request, 'store/store.html', context)

# -------------------- Vendor specific store page --------------------
def vendor_store(request, vendor_id):
    try:
        vendor = Vendor.objects.get(id=vendor_id, is_active=True)
        products = Product.objects.filter(vendor=vendor)
        # Only show Meraj and Durani in dropdown
        vendors = Vendor.objects.filter(
            shop_name__in=['Meraj Accessories', 'Durani Textbooks'], 
            is_active=True
        ).order_by('shop_name')
    except Vendor.DoesNotExist:
        return redirect('store')
    
    cartItems = 0

    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
            cartItems = order.get_cart_items
        except Customer.DoesNotExist:
            order = {'get_cart_total': 0, 'get_cart_items': 0}
            cartItems = 0
    else:
        order = {'get_cart_total': 0, 'get_cart_items': 0}
        cartItems = 0

    context = {
        'products': products, 
        'cartItems': cartItems,
        'vendors': vendors,
        'selected_vendor': vendor,
    }
    return render(request, 'store/store.html', context)


# -------------------- Cart page --------------------
def cart(request):
    # Only show Meraj and Durani in dropdown
    vendors = Vendor.objects.filter(
        shop_name__in=['Meraj Accessories', 'Durani Textbooks'], 
        is_active=True
    ).order_by('shop_name')
    
    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
            items = order.orderitem_set.all()
            cartItems = order.get_cart_items
        except Customer.DoesNotExist:
            items = []
            order = {'get_cart_total': 0, 'get_cart_items': 0}
            cartItems = 0
    else:
        items = []
        order = {'get_cart_total': 0, 'get_cart_items': 0}
        cartItems = 0

    context = {
        'items': items, 
        'order': order, 
        'cartItems': cartItems,
        'vendors': vendors,
        'selected_vendor': None,
    }
    return render(request, 'store/cart.html', context)


# -------------------- Checkout page --------------------
def checkout(request):
    # Only show Meraj and Durani in dropdown
    vendors = Vendor.objects.filter(
        shop_name__in=['Meraj Accessories', 'Durani Textbooks'], 
        is_active=True
    ).order_by('shop_name')
    
    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
            items = order.orderitem_set.all()
            cartItems = order.get_cart_items
        except Customer.DoesNotExist:
            items = []
            order = {'get_cart_total': 0, 'get_cart_items': 0}
            cartItems = 0
    else:
        items = []
        order = {'get_cart_total': 0, 'get_cart_items': 0}
        cartItems = 0

    context = {
        'items': items, 
        'order': order, 
        'cartItems': cartItems,
        'vendors': vendors,
        'selected_vendor': None,
    }
    return render(request, 'store/checkout.html', context)


def updateItem(request):
    data = json.loads(request.body)
    productId = data['productId']
    action = data['action']

    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            product = Product.objects.get(id=productId)
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)

            orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

            if action == 'add':
                orderItem.quantity += 1
            elif action == 'remove':
                orderItem.quantity -= 1

            orderItem.save()

            if orderItem.quantity <= 0:
                orderItem.delete()

            cartItems = order.get_cart_items
            cartTotal = order.get_cart_total
            itemQuantity = orderItem.quantity if orderItem.id else 0
            itemTotal = orderItem.get_total if orderItem.id else 0

        except Customer.DoesNotExist:
            cartItems = 0
            cartTotal = 0
            itemQuantity = 0
            itemTotal = 0

    else:
        # Guest users
        try:
            cart = json.loads(request.COOKIES.get('cart', '{}'))
        except:
            cart = {}

        if action == 'add':
            if productId not in cart:
                cart[productId] = {'quantity': 1}
            else:
                cart[productId]['quantity'] += 1
        elif action == 'remove':
            if productId in cart:
                cart[productId]['quantity'] -= 1
                if cart[productId]['quantity'] <= 0:
                    del cart[productId]

        cartItems = sum(item['quantity'] for item in cart.values())
        cartTotal = 0
        itemQuantity = cart.get(productId, {}).get("quantity", 0)
        itemTotal = 0

    return JsonResponse({
        'message': 'Item was updated',
        'cartItems': cartItems,
        'cartTotal': cartTotal,
        'itemQuantity': itemQuantity,
        'itemTotal': itemTotal,
    }, safe=False)


@csrf_exempt
def processOrder(request):
    transaction_id = datetime.datetime.now().timestamp()
    data = json.loads(request.body)
    print('Received data in processOrder:', data)
    
    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
        except Customer.DoesNotExist:
            return JsonResponse({'error': 'No customer profile found'}, safe=False)
    else:
        return JsonResponse({'error': 'User not authenticated'}, safe=False)

    total = float(data['form']['total'])
    order.transaction_id = transaction_id

    if total == float(order.get_cart_total):
        order.complete = True
    order.save()

    if getattr(order, 'shipping', False):
        ShippingAddress.objects.create(
            customer=customer,
            order=order,
            name=data['form']['name'],
            email=data['form']['email'],
            address=data['shipping']['address'],
            city=data['shipping']['city'],
            state=data['shipping']['state'],
            zipcode=data['shipping']['zipcode'],
        )

    return JsonResponse('Payment submitted..', safe=False)


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Customer.objects.create(user=user, name=user.username, email=user.email)
            login(request, user)
            return redirect('store')
    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {'form': form})


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_images = product.related_images.all()
    messages = product.messages.all().order_by('-created_at')
    
    vendors = Vendor.objects.filter(
        shop_name__in=['Meraj Accessories', 'Durani Textbooks'], 
        is_active=True
    ).order_by('shop_name')
    selected_vendor = product.vendor if hasattr(product, 'vendor') else None
    
    cartItems = 0
    if request.user.is_authenticated:
        try:
            customer = request.user.customer
            order = Order.objects.filter(customer=customer, complete=False).first()
            if not order:
                order = Order.objects.create(customer=customer, complete=False)
            cartItems = order.get_cart_items
        except Customer.DoesNotExist:
            cartItems = 0
    else:
        cartItems = 0

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.product = product
            if request.user.is_authenticated:
                msg.user = request.user
            msg.save()
            return redirect('product_detail', product_id=product.id)
    else:
        form = MessageForm()

    context = {
        'product': product,
        'related_images': related_images,
        'messages': messages,
        'form': form,
        'vendors': vendors,
        'selected_vendor': selected_vendor,
        'cartItems': cartItems,
    }
    return render(request, 'store/product_detail.html', context)
