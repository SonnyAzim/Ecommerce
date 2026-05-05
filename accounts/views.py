from django.shortcuts import render, redirect, get_object_or_404
from products.models import Product
from checkout.models import Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django import forms
from .models import Wishlist, UserProfile
from django.views.decorators.http import require_POST
from customer_service.models import ReturnRequest
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
import io
from django.http import JsonResponse

# Create your views here.

@require_POST
@login_required
def add_to_wishlist(request, product_id):
    from products.models import Product
    product = Product.objects.get(id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'in_wishlist': True})
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/accounts/wishlist/'
    return redirect(next_url)

@login_required
def order_history(request):
    from django.db.models import Prefetch
    
    return_requests_prefetch = Prefetch(
        'returnrequest_set',
        queryset=ReturnRequest.objects.filter(user=request.user).order_by('-created_at'),
        to_attr='prefetched_return_requests'
    )
    
    orders = Order.objects.filter(user=request.user).prefetch_related(return_requests_prefetch).order_by('-created_at')
    
    # Attach return request info to each order without hitting the DB again
    for order in orders:
        order.return_request = order.prefetched_return_requests[0] if order.prefetched_return_requests else None
        
    return render(request, 'accounts/order_history.html', {'orders': orders})

@login_required
def dashboard(request):
    # Order stats
    orders = Order.objects.filter(user=request.user)
    total_orders = orders.count()
    pending_orders = orders.filter(status__iexact='pending').count()
    delivered_orders = orders.filter(status__iexact='delivered').count()
    returned_orders = orders.filter(status__iexact='returned').count()
    # Recent orders
    recent_orders = orders.order_by('-created_at')[:3]
    # Wishlist preview
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')[:3]
    wishlist_products = [item.product for item in wishlist_items]
    wishlist_count = Wishlist.objects.filter(user=request.user).count()
    # Address preview
    addresses = request.user.address_set.all()[:2] if hasattr(request.user, 'address_set') else []
    # Last login
    last_login = request.user.last_login
    return render(request, 'accounts/dashboard.html', {
        'user': request.user,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'returned_orders': returned_orders,
        'recent_orders': recent_orders,
        'wishlist_products': wishlist_products,
        'wishlist_count': wishlist_count,
        'addresses': addresses,
        'last_login': last_login,
    })

@login_required
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    products = [item.product for item in wishlist_items]
    return render(request, 'accounts/wishlist.html', {'products': products})

@require_POST
@login_required
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'in_wishlist': False})
    return redirect('accounts:wishlist')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. You can now log in.')
            return redirect('accounts:login')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'profile_image', 'date_of_birth', 'bio']

@login_required
def edit_profile(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid() and profile_form.is_valid():
            form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:dashboard')
    else:
        form = ProfileEditForm(instance=request.user)
        profile_form = UserProfileForm(instance=user_profile)
    return render(request, 'accounts/edit_profile.html', {'form': form, 'profile_form': profile_form})

@login_required
def download_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Render the invoice template
    html = render_to_string('accounts/invoice.html', {'order': order})
    
    # Create PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('Error generating PDF')
    return response

@login_required
def profile(request):
    user = request.user
    user_profile = getattr(user, 'userprofile', None)
    
    # Member since
    member_since = user.date_joined
    
    # Last login
    last_login = user.last_login
    
    context = {
        'user': user,
        'user_profile': user_profile,
        'member_since': member_since,
        'last_login': last_login,
    }
    
    return render(request, 'accounts/profile.html', context)
