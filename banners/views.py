from .forms import BannerForm
from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.urls import reverse

@staff_member_required
def banner_create(request):
    if request.method == 'POST':
        form = BannerForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect(reverse('admin:banners_banner_changelist'))
    else:
        form = BannerForm()
    return render(request, 'banners/banner_form.html', {'form': form}) 