from django import forms
from .models import Banner

class BannerForm(forms.ModelForm):
    class Meta:
        model = Banner
        fields = ['title', 'message', 'image', 'link', 'active', 'start_date', 'end_date', 'order'] 