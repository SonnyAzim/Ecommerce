from django.shortcuts import render
from products.models import Product, Category, Brand
from django.db.models import Q
from django.http import JsonResponse
from products.models import Product
from django.urls import reverse
from .models import SearchHistory
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json


def product_search(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category')
    brand_id = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    sort = request.GET.get('sort', 'relevance')

    # Save search history for all users
    if query:
        ip = request.META.get('REMOTE_ADDR')
        SearchHistory.objects.create(query=query, ip_address=ip)

    products = Product.objects.filter(is_active=True)

    # Full-text search
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    # Filters
    if category_id:
        products = products.filter(category_id=category_id)
    if brand_id:
        products = products.filter(brand_id=brand_id)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Sorting
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    else:  # relevance or default
        products = products.order_by('-updated_at')

    categories = Category.objects.all()
    brands = Brand.objects.all()

    context = {
        'products': products,
        'query': query,
        'categories': categories,
        'brands': brands,
        'selected_category': category_id,
        'selected_brand': brand_id,
        'min_price': min_price,
        'max_price': max_price,
        'sort': sort,
    }
    return render(request, 'search/results.html', context)


def search_suggest(request):
    q = request.GET.get('q', '').strip()
    results = []
    if q:
        products = Product.objects.filter(name__icontains=q, is_active=True)[:8]
        for product in products:
            image_url = product.images.first().image.url if product.images.exists() else '/static/images/placeholder.png'
            results.append({
                'name': product.name,
                'image': image_url,
                'url': reverse('products:product_detail', args=[product.slug]),
            })
    return JsonResponse({'results': results})


@csrf_exempt
@require_POST
def track_suggestion(request):
    try:
        # Try JSON first
        query = None
        is_suggestion = True
        try:
            data = json.loads(request.body)
            query = data.get('query')
            is_suggestion = data.get('is_suggestion', True)
        except Exception:
            # Fallback: handle form-encoded (sendBeacon) data
            from urllib.parse import parse_qs
            body = request.body.decode('utf-8')
            data = parse_qs(body)
            query = data.get('query', [None])[0]
            is_suggestion = data.get('is_suggestion', ['true'])[0] == 'true'
        ip = request.META.get('REMOTE_ADDR')
        if query:
            SearchHistory.objects.create(query=query, ip_address=ip, is_suggestion=is_suggestion)
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
