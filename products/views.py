from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, ProductReview, ProductVariant
from django.core.paginator import Paginator
from accounts.models import Wishlist
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.http import HttpResponseForbidden
from checkout.models import OrderItem, Order

# Create your views here.

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    # --- Recently Viewed Products Logic ---
    recently_viewed = request.session.get('recently_viewed', [])
    if product.id in recently_viewed:
        recently_viewed.remove(product.id)
    recently_viewed.insert(0, product.id)
    recently_viewed = recently_viewed[:6]
    request.session['recently_viewed'] = recently_viewed
    # --- End Recently Viewed Products Logic ---
    all_reviews = product.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')
    paginator = Paginator(all_reviews, 5)
    page_number = request.GET.get('page')
    reviews_page = paginator.get_page(page_number)
    avg_rating = all_reviews.aggregate(models.Avg('rating'))['rating__avg']
    user_review = None
    if request.user.is_authenticated:
        user_review = product.reviews.filter(user=request.user).first()
        if request.method == 'POST' and not user_review:
            rating = int(request.POST.get('rating', 0))
            comment = request.POST.get('comment', '').strip()
            if 1 <= rating <= 5:
                ProductReview.objects.create(product=product, user=request.user, rating=rating, comment=comment, is_approved=False)
                messages.success(request, 'Your review has been submitted and is pending approval.')
                return redirect('products:product_detail', slug=product.slug)
            else:
                messages.error(request, 'Please select a valid rating.')

    # Product recommendations (best practice)
    recommendations = product.get_recommendations()

    # --- VARIANT LOGIC ---
    variant_dicts, variant_images, available_colors, available_sizes = product.get_variant_data()

    # --- DISCOUNT PERCENT ---
    discount_percent = None
    if product.discount_price and product.price:
        try:
            discount_percent = round(100 * (product.price - product.discount_price) / product.price)
        except Exception:
            discount_percent = None

    # --- Wishlist IDs for template ---
    wishlist_product_ids = set()
    if request.user.is_authenticated:
        wishlist_product_ids = set(Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True))

    can_review = False
    if request.user.is_authenticated:
        # User must have a delivered order for this product
        can_review = OrderItem.objects.filter(
            order__user=request.user,
            order__status='delivered',
            product=product
        ).exists()

    import json
    return render(request, 'products/product_detail.html', {
        'product': product,
        'reviews': all_reviews,
        'reviews_page': reviews_page,
        'avg_rating': avg_rating,
        'user_review': user_review,
        'recommendations': recommendations,
        'variants': json.dumps(variant_dicts),
        'variant_images': variant_images,
        'available_colors': available_colors,
        'available_sizes': available_sizes,
        'discount_percent': discount_percent,
        'wishlist_product_ids': wishlist_product_ids,
        'can_review': can_review,
    })

@login_required
def edit_review(request, review_id):
    review = get_object_or_404(ProductReview, id=review_id, user=request.user)
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 0))
        comment = request.POST.get('comment', '').strip()
        if 1 <= rating <= 5:
            review.rating = rating
            review.comment = comment
            review.is_approved = False  # Re-approve after edit
            review.save()
            messages.success(request, 'Your review has been updated and is pending approval.')
            return redirect('products:product_detail', slug=review.product.slug)
        else:
            messages.error(request, 'Please select a valid rating.')
    return render(request, 'products/edit_review.html', {'review': review})

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(ProductReview, id=review_id, user=request.user)
    product_slug = review.product.slug
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Your review has been deleted.')
        return redirect('products:product_detail', slug=product_slug)
    return render(request, 'products/delete_review_confirm.html', {'review': review})

def shop(request, category_slug=None):
    from .models import Category, Brand
    
    # N+1 Query Fix using annotate and Prefetch
    products = Product.objects.filter(is_active=True).annotate(
        avg_rating_calc=models.Avg('reviews__rating', filter=models.Q(reviews__is_approved=True)),
        has_variants_calc=models.Exists(ProductVariant.objects.filter(product=models.OuterRef('pk')))
    ).prefetch_related(
        models.Prefetch('reviews', queryset=ProductReview.objects.filter(is_approved=True), to_attr='approved_reviews')
    ).order_by('-created_at')

    category = None
    categories = Category.objects.filter(parent__isnull=True)
    brands = Brand.objects.all()

    # Filters
    brand_id = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    category_id = request.GET.get('category')  # Support ?category=ID
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    if category_id:
        category = get_object_or_404(Category, id=category_id)
        products = products.filter(category=category)
    if brand_id:
        products = products.filter(brand_id=brand_id)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get available colors and sizes for filtering
    from .models import COLOR_CHOICES, SIZE_CHOICES
    all_colors = [c[0] for c in COLOR_CHOICES]
    all_sizes = [s[0] for s in SIZE_CHOICES]

    # Annotate each product with approved_reviews and avg_rating (using pre-calculated values)
    for product in page_obj.object_list:
        product.avg_rating = product.avg_rating_calc or 0
        # Add discount_percent for template
        if product.discount_price and product.price and product.price > product.discount_price:
            product.discount_percent = round(100 * (product.price - product.discount_price) / product.price)
        else:
            product.discount_percent = None
        # Add has_variants for template
        product.has_variants = product.has_variants_calc

    wishlist_product_ids = set()
    if request.user.is_authenticated:
        wishlist_product_ids = set(Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True))

    return render(request, 'products/product_list.html', {
        'products': page_obj.object_list,
        'categories': categories,
        'category': category,
        'brands': brands,
        'page_obj': page_obj,
        'brand_id': brand_id,
        'min_price': min_price,
        'max_price': max_price,
        'wishlist_product_ids': wishlist_product_ids,
        'all_colors': all_colors,
        'all_sizes': all_sizes,
    })

def sales(request):
    from django.db.models import F
    from .models import Category, Brand
    sales_products = Product.objects.filter(
        is_active=True,
        discount_price__isnull=False,
        discount_price__lt=F('price')
    )
    # Filters
    brand_id = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    category_id = request.GET.get('category')
    if category_id:
        sales_products = sales_products.filter(category_id=category_id)
    if brand_id:
        sales_products = sales_products.filter(brand_id=brand_id)
    if min_price:
        sales_products = sales_products.filter(discount_price__gte=min_price)
    if max_price:
        sales_products = sales_products.filter(discount_price__lte=max_price)
    sales_products = sales_products.order_by('-updated_at')
    categories = Category.objects.filter(parent__isnull=True)
    brands = Brand.objects.all()
    wishlist_product_ids = set()
    if request.user.is_authenticated:
        from accounts.models import Wishlist
        wishlist_product_ids = set(Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True))
    return render(request, 'products/sales.html', {
        'sales_products': sales_products,
        'categories': categories,
        'brands': brands,
        'brand_id': brand_id,
        'min_price': min_price,
        'max_price': max_price,
        'category_id': category_id,
        'wishlist_product_ids': wishlist_product_ids,
    })
