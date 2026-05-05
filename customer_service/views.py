from django.shortcuts import render, redirect, get_object_or_404
from .models import FAQ, ReturnRequest
from checkout.models import Order
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

# Create your views here.
# Update render calls to use 'customer_service/<template>.html' as needed.

def faq_view(request):
    faqs = FAQ.objects.filter(is_active=True)
    return render(request, 'customer_service/faq.html', {'faqs': faqs})

@login_required
def request_return(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        image = request.FILES.get('image')
        if reason:
            ret_req = ReturnRequest.objects.create(order=order, user=request.user, reason=reason, image=image)
            # Send admin notification
            send_mail(
                subject=f"Return Request for Order #{order.id}",
                message=f"User: {request.user.username} ({request.user.email})\nOrder ID: {order.id}\nReason: {reason}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=True,
            )
            messages.success(request, 'Your return request has been submitted.')
            return redirect('accounts:order_history')
        else:
            messages.error(request, 'Please provide a reason for your return request.')
    return render(request, 'customer_service/request_return.html', {'order': order})
