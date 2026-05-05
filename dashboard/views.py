from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from checkout.models import Order, OrderItem
from products.models import Product
from django.contrib.auth import get_user_model
from django.db.models import Sum, Count, models
from django.utils import timezone
from datetime import timedelta
from django.utils.dateparse import parse_date

User = get_user_model()

@staff_member_required
def admin_dashboard(request):
    # Date range filter
    today = timezone.now().date()
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    if start_date_str and end_date_str:
        start_date = parse_date(start_date_str)
        end_date = parse_date(end_date_str)
    else:
        end_date = today
        start_date = end_date - timedelta(days=29)
    # Metrics filtered by date range
    total_sales = Order.objects.filter(
        status__in=['paid', 'shipped', 'delivered'],
        created_at__date__gte=start_date,
        created_at__date__lte=end_date
    ).aggregate(total=Sum('total'))['total'] or 0
    total_orders = Order.objects.filter(created_at__date__gte=start_date, created_at__date__lte=end_date).count()
    total_users = User.objects.filter(date_joined__date__gte=start_date, date_joined__date__lte=end_date).count()
    orders_by_status = Order.objects.filter(created_at__date__gte=start_date, created_at__date__lte=end_date).values('status').annotate(count=Count('id'))
    top_products = Product.objects.annotate(
        sold=Sum('orderitem__quantity', filter=models.Q(orderitem__order__created_at__date__gte=start_date, orderitem__order__created_at__date__lte=end_date))
    ).order_by('-sold')[:5]
    # Sales by month (last 12 months, but filtered by range)
    months = []
    sales_by_month = []
    for i in range(11, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        month_label = month_start.strftime('%b %Y')
        months.append(month_label)
        month_sales = Order.objects.filter(
            status__in=['paid', 'shipped', 'delivered'],
            created_at__gte=max(month_start, start_date),
            created_at__lte=min(month_end, end_date)
        ).aggregate(total=Sum('total'))['total'] or 0
        sales_by_month.append(float(month_sales))
    # Orders by status for chart
    status_labels = [s['status'].title() for s in orders_by_status]
    status_counts = [s['count'] for s in orders_by_status]
    # User signups by month (last 12 months, filtered)
    user_signups_by_month = []
    for i in range(11, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        count = User.objects.filter(date_joined__gte=max(month_start, start_date), date_joined__lte=min(month_end, end_date)).count()
        user_signups_by_month.append(count)
    # Top categories by sales (filtered)
    from products.models import Category
    top_categories = Category.objects.annotate(
        sales=Sum('products__orderitem__quantity', filter=models.Q(products__orderitem__order__created_at__date__gte=start_date, products__orderitem__order__created_at__date__lte=end_date))
    ).order_by('-sales')[:5]
    top_category_names = [cat.name for cat in top_categories]
    top_category_sales = [cat.sales or 0 for cat in top_categories]
    return render(request, 'dashboard/admin_dashboard.html', {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_users': total_users,
        'orders_by_status': orders_by_status,
        'top_products': top_products,
        'months': months,
        'sales_by_month': sales_by_month,
        'status_labels': status_labels,
        'status_counts': status_counts,
        'user_signups_by_month': user_signups_by_month,
        'top_category_names': top_category_names,
        'top_category_sales': top_category_sales,
        'start_date': start_date,
        'end_date': end_date,
    })
