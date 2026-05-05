from django.db import models
from django.conf import settings
from products.models import Product, ProductVariant
from coupons.models import Coupon

class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)

    def get_total_price(self):
        return sum(item.get_total_item_price() for item in self.items.all())

    def get_coupon_discount(self):
        if self.coupon:
            total = self.get_total_price()
            if self.coupon.discount_type == 'percent':
                return total * (self.coupon.discount_value / 100)
            return min(self.coupon.discount_value, total)
        return 0

    def get_final_total(self):
        return self.get_total_price() - self.get_coupon_discount()

    def __str__(self):
        # 'id' is an auto field provided by Django
        return f"Cart {self.id}"  # type: ignore[attr-defined]

    def get_totals(self, shipping_option='shipping1'):
        from decimal import Decimal
        
        items = self.items.select_related('product', 'variant')
        items_with_subtotal = []
        total = Decimal('0.00')
        
        for item in items:
            price = None
            percent_saved = None
            if item.variant and item.variant.discount_price and item.variant.price > item.variant.discount_price:
                price = item.variant.discount_price
                percent_saved = round(100 * (item.variant.price - item.variant.discount_price) / item.variant.price)
            elif item.product.discount_price:
                if item.variant and item.variant.price and item.variant.price > item.product.discount_price:
                    price = item.product.discount_price
                    percent_saved = round(100 * (item.variant.price - item.product.discount_price) / item.variant.price)
                elif not item.variant and item.product.price > item.product.discount_price:
                    price = item.product.discount_price
                    percent_saved = round(100 * (item.product.price - item.product.discount_price) / item.product.price)
                else:
                    price = item.product.discount_price
            elif item.variant and item.variant.price:
                price = item.variant.price
            else:
                price = item.product.price
                
            subtotal = price * item.quantity
            items_with_subtotal.append({
                'item': item, 
                'subtotal': subtotal, 
                'price': price, 
                'percent_saved': percent_saved
            })
            total += subtotal
            
        discount = Decimal('0.00')
        if self.coupon:
            if self.coupon.discount_type == 'percent':
                discount = total * (self.coupon.discount_value / Decimal('100.0'))
            else:
                discount = self.coupon.discount_value
            discount = min(discount, total)
            total_after_discount = total - discount
        else:
            total_after_discount = total
            
        shipping_prices = {'shipping1': Decimal('4.99'), 'shipping2': Decimal('12.99'), 'shipping3': Decimal('0.00')}
        effective_subtotal = Decimal(str(total_after_discount))
        
        if effective_subtotal >= Decimal('300'):
            shipping_option = 'shipping3'
            shipping = Decimal('0.00')
        else:
            shipping = shipping_prices.get(shipping_option, Decimal('4.99'))
            
        tax_rate = Decimal('0.10')
        tax = (effective_subtotal * tax_rate).quantize(Decimal('0.01'))
        backend_total = (effective_subtotal + shipping + tax).quantize(Decimal('0.01'))
        
        return {
            'items_with_subtotal': items_with_subtotal,
            'total': total,
            'total_after_discount': total_after_discount,
            'discount': discount,
            'shipping': shipping,
            'shipping_option': shipping_option,
            'tax_rate': tax_rate,
            'tax': tax,
            'backend_total': backend_total,
            'items': items,
        }

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)

    def get_item_price(self):
        if self.variant:
            return self.variant.discount_price or self.variant.price
        return self.product.discount_price or self.product.price

    def get_total_item_price(self):
        return self.get_item_price() * self.quantity

    def __str__(self):
        color = ''
        size = ''
        if self.variant and isinstance(self.variant, ProductVariant):
            color = self.variant.color
            size = self.variant.size
        return f"{self.quantity} x {self.product.name} ({color}, {size})"

class DiscountCode(models.Model):
    PERCENT = 'percent'
    FIXED = 'fixed'
    DISCOUNT_TYPE_CHOICES = [
        (PERCENT, 'Percent'),
        (FIXED, 'Fixed Amount'),
    ]
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=255, blank=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES)
    value = models.DecimalField(max_digits=10, decimal_places=2)
    active = models.BooleanField(default=True)  # type: ignore[call-arg]
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.code
