from django.shortcuts import render, get_object_or_404
from products.models import Product, Category
from core.models import Banner
from accounts.models import Wishlist
from .models import PromoBanner, NewsletterSubscriber
from products.models import Product, Category, ProductReview, Brand, ProductVariant
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactForm
from search.models import SearchHistory
from django.db import models

# Create your views here.

def home(request):
    # Newsletter signup logic
    newsletter_success = False
    if request.method == 'POST' and 'newsletter_email' in request.POST:
        email = request.POST.get('newsletter_email', '').strip()
        if email:
            if not NewsletterSubscriber.objects.filter(email=email).exists():
                NewsletterSubscriber.objects.create(email=email)
                newsletter_success = True
    banners = Banner.objects.filter(is_active=True)
    featured_products = Product.objects.filter(is_active=True, is_featured=True).annotate(
        has_variants=models.Exists(ProductVariant.objects.filter(product=models.OuterRef('pk')))
    )[:8]
    categories = Category.objects.filter(parent__isnull=True)
    # Recently viewed products
    recently_viewed_ids = request.session.get('recently_viewed', [])
    recently_viewed_products = Product.objects.filter(id__in=recently_viewed_ids)
    recently_viewed_products = sorted(recently_viewed_products, key=lambda p: recently_viewed_ids.index(p.id)) if recently_viewed_ids else []
    wishlist_product_ids = set()
    if request.user.is_authenticated:
        wishlist_product_ids = set(Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True))
    # Promo banners
    promo_banners = PromoBanner.objects.filter(is_active=True).order_by('order')
    # Best sellers (mock: latest products for now)
    best_sellers = Product.objects.filter(is_active=True).order_by('-updated_at')[:8]
    # New arrivals
    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    # Testimonials (recent approved reviews)
    testimonials = ProductReview.objects.filter(is_approved=True).select_related('user', 'product').order_by('-created_at')[:5]
    brands = Brand.objects.all()
    # Most searched products logic
    # Get top 10 most common queries
    top_queries = (SearchHistory.objects
        .values('query')
        .annotate(count=models.Count('id'))
        .order_by('-count')[:20])
    # Try to match queries to product names (case-insensitive)
    matched_products = []
    seen_ids = set()
    for entry in top_queries:
        products = Product.objects.filter(is_active=True, name__icontains=entry['query'])
        for p in products:
            if p.id not in seen_ids:
                matched_products.append(p)
                seen_ids.add(p.id)
        if len(matched_products) >= 6:
            break
    most_searched_products = matched_products[:6]
    return render(request, 'core/home.html', {
        'banners': banners,
        'featured_products': featured_products,
        'categories': categories,
        'recently_viewed_products': recently_viewed_products,
        'wishlist_product_ids': wishlist_product_ids,
        'promo_banners': promo_banners,
        'best_sellers': best_sellers,
        'new_arrivals': new_arrivals,
        'testimonials': testimonials,
        'brands': brands,
        'newsletter_success': newsletter_success,
        'most_searched_products': most_searched_products,
    })

def about_view(request):
    return render(request, 'core/about.html')

def contact_view(request):
    success = False
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        contact_message = form.save()
        # Send email
        send_mail(
            subject=f"New Contact Message from {contact_message.name}",
            message=f"Name: {contact_message.name}\nEmail: {contact_message.email}\n\nMessage:\n{contact_message.message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.DEFAULT_FROM_EMAIL],
            fail_silently=True,
        )
        success = True
        form = ContactForm()  # Reset form
    return render(request, 'core/contact.html', {'form': form, 'success': success})

def page_detail(request, slug):
    from .models import Page
    page = get_object_or_404(Page, slug=slug, is_published=True)
    return render(request, 'core/page_detail.html', {'page': page})
