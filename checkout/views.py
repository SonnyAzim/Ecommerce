from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from cart.views import get_cart
from checkout.models import Order, OrderItem, Address
from products.models import Product
from django.contrib.auth import get_user_model
from django import forms
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from decimal import Decimal
import json

User = get_user_model()

def checkout_view(request):
    cart = get_cart(request)
    shipping_option = request.session.get('shipping_option', 'shipping1')
    totals = cart.get_totals(shipping_option)
    error = None
    initial = {}
    addresses = []
    selected_address_id = None
    show_new_address = False
    if request.user.is_authenticated:
        addresses = list(Address.objects.filter(user=request.user))
        default_address = next((a for a in addresses if a.is_default_shipping), None)
        if default_address:
            initial = {
                'name': default_address.name,
                'email': request.user.email,
                'address_line1': default_address.address_line1,
                'address_line2': default_address.address_line2,
                'city': default_address.city,
                'state': default_address.state,
                'postal_code': default_address.postal_code,
                'country': default_address.country,
                'phone': default_address.phone,
            }
            selected_address_id = default_address.id
        else:
            initial = {'email': request.user.email}
    if request.method == 'POST':
        # Check if this is an AJAX request for payment processing
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_checkout(
                request, cart, totals['items'], totals['total'], 
                totals['total_after_discount'], totals['discount'], 
                cart.coupon, totals['shipping'], totals['tax'], 
                totals['backend_total'], addresses, selected_address_id, show_new_address
            )
        
        if request.user.is_authenticated and request.POST.get('address_choice') and request.POST.get('address_choice') != 'new':
            selected_address_id = int(request.POST.get('address_choice'))
            address = Address.objects.get(id=selected_address_id, user=request.user)
            form_data = {
                'address_choice': selected_address_id,
            }
        else:
            name = request.POST.get('name')
            email = request.POST.get('email')
            address_line1 = request.POST.get('address_line1')
            address_line2 = request.POST.get('address_line2')
            city = request.POST.get('city')
            state = request.POST.get('state')
            postal_code = request.POST.get('postal_code')
            country = request.POST.get('country')
            phone = request.POST.get('phone')
            if not all([name, email, address_line1, city, state, postal_code, country, phone]):
                error = 'Please fill in all required fields.'
                show_new_address = True
                return render(request, 'checkout/checkout.html', {
                    'cart': cart,
                    'coupon': cart.coupon,
                    'error': error,
                    'initial': request.POST,
                    'addresses': addresses,
                    'selected_address_id': 'new',
                    'show_new_address': True,
                    **totals
                })
            form_data = {
                'name': name,
                'email': email,
                'address_line1': address_line1,
                'address_line2': address_line2,
                'city': city,
                'state': state,
                'postal_code': postal_code,
                'country': country,
                'phone': phone,
            }
        # Store form data in session and redirect to review page
        request.session['checkout_form_data'] = form_data
        return redirect('checkout:review_order')
    
    return render(request, 'checkout/checkout.html', {
        'cart': cart,
        'coupon': cart.coupon,
        'error': error,
        'initial': initial,
        'addresses': addresses,
        'selected_address_id': selected_address_id,
        'show_new_address': show_new_address,
        **totals
    })


def handle_ajax_checkout(request, cart, items, total, total_after_discount, discount, coupon, shipping, tax, backend_total, addresses, selected_address_id, show_new_address):
    """Handle AJAX checkout requests for payment processing"""
    try:
        print("=== AJAX Checkout Started ===")
        print(f"Payment method: {request.POST.get('payment_method', 'stripe')}")
        print(f"User: {request.user}")
        print(f"Cart items count: {items.count()}")
        print(f"Total amount: {backend_total}")
        
        # Get payment method
        payment_method = request.POST.get('payment_method', 'stripe')
        
        # Validate form data
        if request.user.is_authenticated and request.POST.get('address_choice') and request.POST.get('address_choice') != 'new':
            try:
                selected_address_id = int(request.POST.get('address_choice'))
                shipping_address = Address.objects.get(id=selected_address_id, user=request.user)
                print(f"Using existing address: {shipping_address.id}")
            except (ValueError, Address.DoesNotExist) as e:
                print(f"Address error: {e}")
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid address selected.'
                })
        else:
            # Validate required fields for new address
            required_fields = ['name', 'email', 'address_line1', 'city', 'state', 'postal_code', 'country', 'phone']
            missing_fields = [field for field in required_fields if not request.POST.get(field)]
            
            if missing_fields:
                print(f"Missing fields: {missing_fields}")
                return JsonResponse({
                    'success': False,
                    'error': f'Please fill in all required fields: {", ".join(missing_fields)}'
                })
            
            # Create new address
            try:
                shipping_address = Address.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    name=request.POST.get('name'),
                    address_line1=request.POST.get('address_line1'),
                    address_line2=request.POST.get('address_line2', ''),
                    city=request.POST.get('city'),
                    state=request.POST.get('state'),
                    postal_code=request.POST.get('postal_code'),
                    country=request.POST.get('country'),
                    phone=request.POST.get('phone'),
                    is_default_shipping=False,
                    is_default_billing=False,
                )
                print(f"Created new address: {shipping_address.id}")
            except Exception as e:
                print(f"Address creation error: {e}")
                return JsonResponse({
                    'success': False,
                    'error': f'Error creating address: {str(e)}'
                })
        
        # Create order
        try:
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                shipping_address=shipping_address,
                billing_address=shipping_address,
                total=backend_total,
                discount_code=cart.coupon.code if cart.coupon else '',
                coupon=cart.coupon if cart.coupon else None,
                status='pending',
            )
            print(f"Order created successfully: {order.id}")
        except Exception as e:
            print(f"Order creation error: {e}")
            return JsonResponse({
                'success': False,
                'error': f'Error creating order: {str(e)}'
            })
        
        # Create order items
        try:
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.discount_price or item.product.price,
                )
            print(f"Order items created: {items.count()} items")
        except Exception as e:
            # If order items fail, delete the order and return error
            print(f"Order items creation error: {e}")
            order.delete()
            return JsonResponse({
                'success': False,
                'error': f'Error creating order items: {str(e)}'
            })
        
        # Handle payment method
        if payment_method == 'cash_on_delivery':
            try:
                order.status = 'pending'
                order.save()
                
                # Clear cart
                items.delete()
                if 'checkout_form_data' in request.session:
                    del request.session['checkout_form_data']
                cart.coupon = None
                cart.save()
                
                print("Cash on delivery order completed successfully")
                return JsonResponse({
                    'success': True,
                    'order_id': order.id,
                    'redirect_url': reverse('checkout:checkout_success', kwargs={'order_id': order.id})
                })
            except Exception as e:
                print(f"Cash on delivery error: {e}")
                return JsonResponse({
                    'success': False,
                    'error': f'Error processing cash on delivery: {str(e)}'
                })
        else:
            # For Stripe payments, just return the order ID
            print(f"Stripe payment - returning order ID: {order.id}")
            return JsonResponse({
                'success': True,
                'order_id': order.id
            })
            
    except Exception as e:
        print(f"Unexpected error in handle_ajax_checkout: {e}")
        return JsonResponse({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        })


@login_required
def checkout_success(request, order_id):
    """Display checkout success page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'checkout/checkout_success.html', {'order': order})

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['name', 'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country', 'phone', 'is_default_shipping', 'is_default_billing']

@login_required
def address_list(request):
    addresses = Address.objects.filter(user=request.user)
    return render(request, 'checkout/address_list.html', {'addresses': addresses})

@login_required
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            return redirect('address_list')
    else:
        form = AddressForm()
    return render(request, 'checkout/add_address.html', {'form': form})

@login_required
def edit_address(request, address_id):
    address = get_object_or_404(Address, id=address_id, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            return redirect('address_list')
    else:
        form = AddressForm(instance=address)
    return render(request, 'checkout/edit_address.html', {'form': form, 'address': address})

@login_required
def delete_address(request, address_id):
    address = get_object_or_404(Address, id=address_id, user=request.user)
    if request.method == 'POST':
        address.delete()
        return redirect('address_list')
    return render(request, 'checkout/delete_address_confirm.html', {'address': address})

@require_http_methods(["GET", "POST"])
def review_order(request):
    cart = get_cart(request)
    shipping_option = request.session.get('shipping_option', 'shipping1')
    totals = cart.get_totals(shipping_option)

    form_data = request.session.get('checkout_form_data')
    if not form_data:
        return redirect('checkout:checkout')
    # Get address info
    if request.user.is_authenticated and form_data.get('address_choice') and form_data['address_choice'] != 'new':
        address = Address.objects.get(id=form_data['address_choice'], user=request.user)
    else:
        address = form_data
    if request.method == 'POST':
        # Create address if needed
        if isinstance(address, Address):
            shipping_address = address
        else:
            shipping_address = Address.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=address['name'],
                address_line1=address['address_line1'],
                address_line2=address['address_line2'],
                city=address['city'],
                state=address['state'],
                postal_code=address['postal_code'],
                country=address['country'],
                phone=address['phone'],
                is_default_shipping=False,
                is_default_billing=False,
            )
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            shipping_address=shipping_address,
            billing_address=shipping_address,
            total=totals['backend_total'],
            discount_code=cart.coupon.code if cart.coupon else '',
            coupon=cart.coupon if cart.coupon else None,
            status='pending',
        )
        if cart.coupon:
            cart.coupon.used_count += 1
            cart.coupon.save()
        for item in totals['items']:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.discount_price or item.product.price,
            )
        totals['items'].delete()
        # Clean up session
        if 'checkout_form_data' in request.session:
            del request.session['checkout_form_data']
        # Remove coupon from cart after order
        cart.coupon = None
        cart.save()
        # Send order confirmation email
        subject = f"Order Confirmation - Order #{order.id}"
        to_email = request.user.email if request.user.is_authenticated else form_data.get('email')
        html_content = render_to_string('checkout/email_order_confirmation.html', {'order': order, 'user': request.user})
        msg = EmailMultiAlternatives(subject, html_content, settings.DEFAULT_FROM_EMAIL, [to_email])
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=True)
        return render(request, 'checkout/checkout_success.html', {'order': order})
    return render(request, 'checkout/review_order.html', {
        'cart': cart,
        'coupon': cart.coupon,
        'address': address,
        **totals
    })
