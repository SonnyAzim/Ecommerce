from django.shortcuts import render, redirect, get_object_or_404
from products.models import Product, ProductVariant
from .models import Cart, CartItem
from .forms import CouponApplyForm
from coupons.models import Coupon
from django.utils import timezone
from django.http import JsonResponse
from django.contrib import messages
from decimal import Decimal
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

# Create your views here.

def add_to_cart(request, product_id):
    variant_id = request.POST.get('variant_id')
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    quantity = int(request.POST.get('quantity', 1))
    # Check if product has variants
    has_variants = product.variants.exists()
    variant = None
    if has_variants:
        # Validate variant
        try:
            variant = ProductVariant.objects.get(id=variant_id, product=product)
        except (ProductVariant.DoesNotExist, ValueError, TypeError) as e:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Invalid product variant.'}, status=400)
            messages.error(request, 'Invalid product variant selected.')
            return redirect(request.META.get('HTTP_REFERER', 'products:product_detail'), slug=product.slug)
        # Validate stock
        if quantity < 1 or quantity > variant.stock:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Invalid quantity.'}, status=400)
            messages.error(request, 'Invalid quantity selected.')
            return redirect(request.META.get('HTTP_REFERER', 'products:product_detail'), slug=product.slug)
    else:
        # No variants: use product stock
        if quantity < 1 or quantity > product.stock:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Invalid quantity.'}, status=400)
            messages.error(request, 'Invalid quantity selected.')
            return redirect(request.META.get('HTTP_REFERER', 'products:product_detail'), slug=product.slug)
    # Add or update cart item
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product, variant=variant, defaults={'quantity': quantity})
    if not created:
        new_quantity = cart_item.quantity + quantity
        if has_variants and new_quantity > variant.stock:
            new_quantity = variant.stock
        elif not has_variants and new_quantity > product.stock:
            new_quantity = product.stock
        cart_item.quantity = new_quantity
        cart_item.save()
    # Count total items in cart
    cart_count = cart.items.count()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart_html = render_to_string('cart/_cart_slider_content.html', {'cart': cart}, request=request)
        return JsonResponse({'success': True, 'cart_count': cart_count, 'cart_html': cart_html})
    # Handle buy_now parameter
    if request.GET.get('buy_now') == '1':
        return redirect('cart:cart')
    next_url = request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('cart:cart')

def get_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart

def validate_coupon(cart, user, items, code, total):
    from coupons.models import Coupon, CouponUsage
    from django.utils import timezone
    now = timezone.now()
    try:
        coupon = Coupon.objects.get(
            code__iexact=code,
            active=True,
            valid_from__lte=now,
            valid_to__gte=now
        )
    except Coupon.DoesNotExist:
        return None, 'Invalid or expired coupon code.'
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return None, 'This coupon has reached its usage limit.'
    if cart.coupon and cart.coupon.code.lower() == code.lower():
        return None, 'This coupon is already applied.'
    if coupon.minimum_order_amount and total < coupon.minimum_order_amount:
        return None, f'Minimum order amount for this coupon is ${coupon.minimum_order_amount}.'
    if coupon.allowed_users.exists() and (not user.is_authenticated or user not in coupon.allowed_users.all()):
        return None, 'You are not eligible to use this coupon.'
    if coupon.allowed_groups.exists() and (not user.is_authenticated or not user.groups.filter(id__in=coupon.allowed_groups.values_list('id', flat=True)).exists()):
        return None, 'You are not eligible to use this coupon.'
    if coupon.allowed_products.exists() or coupon.allowed_categories.exists():
        eligible = False
        cart_products = [item.product for item in items]
        if coupon.allowed_products.exists() and any(p in coupon.allowed_products.all() for p in cart_products):
            eligible = True
        if coupon.allowed_categories.exists() and any(p.category in coupon.allowed_categories.all() for p in cart_products):
            eligible = True
        if not eligible:
            return None, 'This coupon is not valid for the products in your cart.'
    # One-time use per user
    if user.is_authenticated and CouponUsage.objects.filter(coupon=coupon, user=user).exists():
        return None, 'You have already used this coupon.'
    return coupon, None

def cart_view(request):
    cart = get_cart(request)
    
    coupon_form = CouponApplyForm(request.POST or None)
    coupon_message = None
    coupon_applied = False
    if request.method == 'POST' and 'code' in request.POST:
        if coupon_form.is_valid():
            code = coupon_form.cleaned_data['code'].strip()
            items = cart.items.select_related('product', 'variant')
            total = sum((item.product.discount_price or item.product.price) * item.quantity for item in items)
            coupon, coupon_message = validate_coupon(cart, request.user, items, code, total)
            if coupon:
                cart.coupon = coupon
                cart.save()
                coupon_applied = True
                coupon_message = 'Coupon applied successfully!'

    # --- Shipping and Tax Logic (backend-driven) ---
    shipping_option = request.POST.get('shipping') or request.session.get('shipping_option', 'shipping1')
    if request.method == 'POST' and 'shipping' in request.POST:
        request.session['shipping_option'] = shipping_option
        
    totals = cart.get_totals(shipping_option)

    # AJAX: If this is an AJAX POST for shipping, return JSON with updated summary
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        context = {
            'cart': cart,
            'coupon_form': coupon_form,
            'coupon_message': coupon_message,
            'coupon_applied': coupon_applied,
            'show_shipping_form': True,
            **totals
        }
        order_summary_html = render_to_string('cart/_order_summary.html', context, request=request)
        return JsonResponse({
            'success': True,
            'order_summary_html': order_summary_html,
            'total': float(totals['total']),
            'backend_total': float(totals['backend_total']),
        })

    return render(request, 'cart/cart.html', {
        'cart': cart,
        'coupon_form': coupon_form,
        'coupon_message': coupon_message,
        'coupon_applied': coupon_applied,
        'show_shipping_form': True,
        **totals
    })

def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart=get_cart(request))
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
            if quantity > 0:
                # Check stock availability
                max_stock = item.variant.stock if item.variant else item.product.stock
                if quantity > max_stock:
                    quantity = max_stock
                    # Optional: Add a message if you want to notify the user
                item.quantity = quantity
                item.save()
        except (ValueError, TypeError):
            pass
    # AJAX support
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart = get_cart(request)
        cart_count = cart.items.count()
        shipping_option = request.POST.get('shipping') or request.session.get('shipping_option', 'shipping1')
        totals = cart.get_totals(shipping_option)
        
        item_subtotal = next((float(i['subtotal']) for i in totals['items_with_subtotal'] if i['item'].id == item.id), 0.0)
        
        coupon_form = CouponApplyForm()
        context = {
            'cart': cart,
            'coupon_form': coupon_form,
            'coupon_message': None,
            'coupon_applied': False,
            'show_shipping_form': True,
            **totals
        }
        order_summary_html = render_to_string('cart/_order_summary.html', context, request=request)
        return JsonResponse({'success': True, 'cart_count': cart_count, 'item_id': item_id, 'quantity': item.quantity, 'total': float(totals['total']), 'item_subtotal': item_subtotal, 'order_summary_html': order_summary_html})
    return redirect('cart:cart')

def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart=get_cart(request))
    item.delete()
    # AJAX support
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart = get_cart(request)
        cart_count = cart.items.count()
        shipping_option = request.POST.get('shipping') or request.session.get('shipping_option', 'shipping1')
        totals = cart.get_totals(shipping_option)
        
        coupon_form = CouponApplyForm()
        context = {
            'cart': cart,
            'coupon_form': coupon_form,
            'coupon_message': None,
            'coupon_applied': False,
            'show_shipping_form': True,
            **totals
        }
        from django.template.context_processors import csrf
        context.update(csrf(request))
        cart_html = render_to_string('cart/_cart_slider_content.html', {'cart': cart}, request=request)
        return JsonResponse({'success': True, 'cart_count': cart_count, 'item_id': item_id, 'total': float(totals['total']), 'cart_html': cart_html})
    return redirect('cart:cart')

def remove_coupon(request):
    cart = get_cart(request)
    if cart.coupon:
        cart.coupon = None
        cart.save()
    return redirect('cart:cart')

@require_POST
def clear_cart(request):
    cart = get_cart(request)
    cart.items.all().delete()
    if hasattr(cart, 'coupon'):
        cart.coupon = None
        cart.save()
    return redirect('cart:cart')
