from django.shortcuts import render

def home(request):
    return render(request, 'modern/index.html')

def category(request):
    return render(request, 'modern/category.html')

def product_detail(request):
    return render(request, 'modern/product-detail.html')

def about(request):
    return render(request, 'modern/about.html')

def contact(request):
    return render(request, 'modern/contact.html')

def blog(request):
    return render(request, 'modern/blog.html')

def blog_post(request):
    return render(request, 'modern/blog-post.html')

def sale(request):
    return render(request, 'modern/sale.html')

def faq(request):
    return render(request, 'modern/faq.html')

def orders(request):
    return render(request, 'modern/orders.html')

def wishlist(request):
    return render(request, 'modern/wishlist.html')

def profile(request):
    return render(request, 'modern/profile.html')

def track_order(request):
    return render(request, 'modern/track-order.html')

def checkout(request):
    return render(request, 'modern/checkout.html')

def cart(request):
    return render(request, 'modern/cart.html')

def login_view(request):
    return render(request, 'modern/login.html')

def register_view(request):
    return render(request, 'modern/register.html')

def success(request):
    return render(request, 'modern/success.html')

def new_arrivals(request):
    return render(request, 'modern/new-arrivals.html')

def error_404(request):
    return render(request, 'modern/404.html')
