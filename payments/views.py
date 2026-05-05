import stripe
import json
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from checkout.models import Order
from .models import Payment

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def create_payment_intent(request, order_id):
    """Create a Stripe PaymentIntent for the order"""
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check if payment already exists and is successful
        if hasattr(order, 'payment') and order.payment.is_successful:
            return JsonResponse({
                'error': 'Payment already completed for this order.'
            }, status=400)
        
        # Check if payment already exists and is processing
        if hasattr(order, 'payment') and order.payment.stripe_payment_intent_id:
            # Check if the existing PaymentIntent is still valid
            try:
                existing_intent = stripe.PaymentIntent.retrieve(order.payment.stripe_payment_intent_id)
                if existing_intent.status in ['requires_payment_method', 'requires_confirmation']:
                    # Reuse the existing PaymentIntent
                    return JsonResponse({
                        'clientSecret': existing_intent.client_secret,
                        'payment_intent_id': existing_intent.id
                    })
                elif existing_intent.status == 'succeeded':
                    return JsonResponse({
                        'error': 'Payment already completed for this order.'
                    }, status=400)
            except stripe.error.StripeError:
                # PaymentIntent doesn't exist, create a new one
                pass
        
        # Create or get payment record
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'user': request.user,
                'amount': order.total,
                'status': 'pending'
            }
        )
        
        # Check if Stripe is properly configured
        if not hasattr(settings, 'STRIPE_SECRET_KEY') or not settings.STRIPE_SECRET_KEY.startswith('sk_test_'):
            return JsonResponse({
                'error': 'Stripe is not properly configured. Please check your settings.'
            }, status=400)
        
        try:
            # Create Stripe PaymentIntent
            intent = stripe.PaymentIntent.create(
                amount=int(order.total * 100),  # Convert to cents
                currency='usd',
                metadata={
                    'order_id': order.id,
                    'user_id': request.user.id,
                    'payment_id': payment.id
                },
                automatic_payment_methods={
                    'enabled': True,
                },
                # Add confirmation method
                confirmation_method='manual',
            )
            
            # Update payment record
            payment.stripe_payment_intent_id = intent.id
            payment.status = 'processing'
            payment.save()
            
            print(f"PaymentIntent created successfully: {intent.id}")
            print(f"PaymentIntent status: {intent.status}")
            print(f"Client secret: {intent.client_secret[:20]}...")
            
            return JsonResponse({
                'clientSecret': intent.client_secret,
                'payment_intent_id': intent.id
            })
            
        except stripe.error.StripeError as e:
            print(f"Stripe error: {str(e)}")
            return JsonResponse({
                'error': f'Stripe error: {str(e)}'
            }, status=400)
        
    except Exception as e:
        print(f"Server error in create_payment_intent: {str(e)}")
        return JsonResponse({
            'error': f'Server error: {str(e)}'
        }, status=500)


@login_required
def create_checkout_session(request, order_id):
    """Create a Stripe Checkout Session for the order"""
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check if payment already exists and is successful
        if hasattr(order, 'payment') and order.payment.is_successful:
            return JsonResponse({
                'error': 'Payment already completed for this order.'
            }, status=400)
        
        # Create or get payment record
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'user': request.user,
                'amount': order.total,
                'status': 'pending'
            }
        )
        
        # Get order items for line items
        order_items = order.items.all()
        line_items = []
        
        for item in order_items:
            line_items.append({
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': item.product.name,
                    },
                    'unit_amount': int((item.product.discount_price or item.product.price) * 100),
                },
                'quantity': item.quantity,
            })
        
        # Create Stripe Checkout Session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=f'{request.scheme}://{request.get_host()}/payments/success/{order.id}/',
            cancel_url=f'{request.scheme}://{request.get_host()}/payments/failed/{order.id}/',
            metadata={
                'order_id': order.id,
                'user_id': request.user.id,
                'payment_id': payment.id
            },
        )
        
        # Update payment record
        payment.stripe_payment_intent_id = session.payment_intent
        payment.status = 'processing'
        payment.save()
        
        print(f"Checkout session created: {session.id}")
        
        return JsonResponse({
            'url': session.url,
            'session_id': session.id
        })
        
    except Exception as e:
        print(f"Error creating checkout session: {str(e)}")
        return JsonResponse({
            'error': f'Error creating checkout session: {str(e)}'
        }, status=500)


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)
    
    # Handle the event
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        handle_payment_success(payment_intent)
    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']
        handle_payment_failure(payment_intent)
    
    return HttpResponse(status=200)


def handle_payment_success(payment_intent):
    """Handle successful payment"""
    try:
        order_id = payment_intent['metadata']['order_id']
        payment_id = payment_intent['metadata']['payment_id']
        
        payment = Payment.objects.get(id=payment_id)
        order = payment.order
        
        # Update payment status
        payment.status = 'completed'
        payment.stripe_charge_id = payment_intent.get('latest_charge')
        payment.transaction_id = payment_intent['id']
        payment.save()
        
        # Update order status
        order.status = 'paid'
        order.save()
        
        # Send confirmation email (you can implement this later)
        # send_order_confirmation_email(order)
        
    except Exception as e:
        print(f"Error handling payment success: {e}")


def handle_payment_failure(payment_intent):
    """Handle failed payment"""
    try:
        payment_id = payment_intent['metadata']['payment_id']
        payment = Payment.objects.get(id=payment_id)
        
        payment.status = 'failed'
        payment.save()
        
    except Exception as e:
        print(f"Error handling payment failure: {e}")


@login_required
def payment_success(request, order_id):
    """Payment success page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # For checkout sessions, we don't immediately have payment status
    # The payment will be updated via webhook or we can check Stripe directly
    payment = None
    if hasattr(order, 'payment'):
        payment = order.payment
    
    # If no payment record exists yet, create one
    if not payment:
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'user': request.user,
                'amount': order.total,
                'status': 'completed',  # Assume completed since user reached success page
                'payment_method': 'stripe'
            }
        )
        # Update order status
        order.status = 'paid'
        order.save()
    
    # Clear the cart after successful payment
    try:
        from cart.models import Cart, CartItem
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            # Clear all cart items
            CartItem.objects.filter(cart=cart).delete()
            # Clear coupon if any
            cart.coupon = None
            cart.save()
            print(f"Cart cleared for user {request.user.username}")
    except Exception as e:
        print(f"Error clearing cart: {e}")
    
    return render(request, 'payments/payment_success.html', {
        'order': order,
        'payment': payment
    })


@login_required
def payment_failed(request, order_id):
    """Payment failed page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    return render(request, 'payments/payment_failed.html', {
        'order': order
    })


@csrf_exempt
def test_stripe(request):
    """Test endpoint to verify Stripe configuration"""
    try:
        # Test Stripe configuration
        if not hasattr(settings, 'STRIPE_SECRET_KEY') or not settings.STRIPE_SECRET_KEY.startswith('sk_test_'):
            return JsonResponse({
                'status': 'error',
                'message': 'Stripe secret key not properly configured'
            })
        
        # Test Stripe API connection
        stripe.api_key = settings.STRIPE_SECRET_KEY
        account = stripe.Account.retrieve()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Stripe is properly configured',
            'account_id': account.id,
            'publishable_key': settings.STRIPE_PUBLISHABLE_KEY[:10] + '...'
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Stripe test failed: {str(e)}'
        })
