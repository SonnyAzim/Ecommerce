# Django Template Cheat Sheet for Ecommerce

This document is a quick reference guide for all the variables, template tags, and blocks you can use when editing the frontend HTML templates in this project.

## 1. Global Variables (Available on EVERY Page)

Because of "Context Processors" in `settings.py`, the following variables are always available to you in any `.html` file:

*   **User Information:**
    *   `{{ request.user }}` - The current logged-in user.
    *   `{{ request.user.is_authenticated }}` - Returns `True` if logged in, `False` if guest.
    *   `{{ request.user.username }}` - The user's name.

*   **Shopping Cart:**
    *   `{{ cart }}` - The current user's shopping cart object.
    *   `{{ cart.items.count }}` - The number of unique items in the cart.

*   **Site Navigation & Announcements:**
    *   `{{ announcement }}` - The current active announcement banner text (if any).
    *   `{{ nav_pages }}` - A list of dynamic pages to show in the navigation bar.

*   **Messages / Notifications:**
    *   Used to display toast notifications (success/error popups).
    ```django
    {% if messages %}
      {% for message in messages %}
         {{ message }}
      {% endfor %}
    {% endif %}
    ```

## 2. Homepage Specific Variables (`home.html`)

When editing `templates/core/home.html`, the following data is passed directly from `core/views.py`:

*   `{{ banners }}` - Top carousel banner images.
*   `{{ featured_products }}` - Products marked as "Featured" in the admin.
*   `{{ best_sellers }}` - Popular products.
*   `{{ new_arrivals }}` - The newest products added to the store.
*   `{{ categories }}` - All main categories.
*   `{{ brands }}` - All brands.
*   `{{ recently_viewed_products }}` - Products the user recently looked at.
*   `{{ wishlist_product_ids }}` - A list of IDs the user has wishlisted.
*   `{{ testimonials }}` - Approved customer reviews.
*   `{{ most_searched_products }}` - Products matching popular search queries.

## 3. Product Detail Variables (`product_detail.html`)

When editing a specific product page, you have access to:

*   `{{ product.name }}` - The product title.
*   `{{ product.price }}` - The base price.
*   `{{ product.discount_price }}` - The sale price (if applicable).
*   `{{ product.description }}` - The product description.
*   `{{ product.stock }}` - The amount left in inventory.
*   `{{ product.category.name }}` - The category it belongs to.
*   `{{ product.images.all }}` - A list of all image gallery photos.
*   `{{ reviews }}` - List of reviews for this specific product.
*   `{{ avg_rating }}` - The average star rating (e.g., 4.5).

## 4. Essential Django Template Tags

### Blocks (Extending Templates)
Use these to inject your specific page content into the global `base.html` layout.
```django
{% extends 'base.html' %}

{% block title %}My Page Title{% endblock %}

{% block content %}
  <h1>This goes in the middle of the page</h1>
{% endblock %}
```

### URLs (Linking pages safely)
Never hardcode URLs (like `href="/shop/"`). Always use the URL tag.
```django
<a href="{% url 'core:home' %}">Home</a>
<a href="{% url 'products:shop' %}">Shop</a>
<a href="{% url 'accounts:login' %}">Login</a>
<a href="{% url 'products:product_detail' product.slug %}">View Product</a>
```

### Static Files (Images, CSS, JS)
To load an image or CSS file from your `static/` folder:
```django
{% load static %}
<img src="{% static 'images/logo.png' %}">
<link rel="stylesheet" href="{% static 'css/main.css' %}">
```

### If / Else Logic
```django
{% if product.stock > 0 %}
  <span class="badge bg-success">In Stock</span>
{% else %}
  <span class="badge bg-danger">Out of Stock</span>
{% endif %}
```

### For Loops
```django
{% for product in featured_products %}
   <h2>{{ product.name }}</h2>
{% empty %}
   <p>No products found.</p>
{% endfor %}
```

### Partials (Including other files)
Inject reusable code snippets, like a product card, into your current page.
```django
{% include 'products/partials/product_card.html' with product=my_product_variable %}
```

### Text Formatting Filters
*   `{{ product.name|truncatechars:30 }}` - Cuts text off after 30 characters and adds "...".
*   `{{ product.description|truncatewords:15 }}` - Cuts text off after 15 words.
*   `{{ product.price|floatformat:2 }}` - Ensures the price always has 2 decimal places (e.g., `$19.00`).
*   `{{ category.name|title }}` - Capitalizes the first letter of every word.
