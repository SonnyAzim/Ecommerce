import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Ecommerece.settings')
django.setup()

from products.models import Product, ProductVariant

def seed_variants():
    # Remove existing variants to avoid confusion during testing
    ProductVariant.objects.all().delete()
    
    products = Product.objects.all()[:10]
    colors = ['red', 'blue', 'black', 'white']
    sizes = ['S', 'M', 'L', 'XL']
    
    for product in products:
        print(f"Adding variants to {product.name}...")
        for color in colors[:3]: # red, blue, black
            for size in sizes: # S, M, L, XL
                # Give each variant a slightly different price for testing
                # Price increases for black color and XL size
                v_price = product.price + (10 if color == 'black' else 0) + (5 if size == 'XL' else 0)
                
                # Make XL out of stock for testing
                stock_count = 0 if size == 'XL' else 10
                
                ProductVariant.objects.get_or_create(
                    product=product,
                    color=color,
                    size=size,
                    defaults={
                        'price': v_price,
                        'stock': stock_count
                    }
                )
    print("Done seeding variants.")

if __name__ == '__main__':
    seed_variants()
