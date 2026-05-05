# Frontend Template Documentation

Welcome to the template documentation for the Ecommerce project. This guide explains how to use the highly modular, reusable template system implemented in this project. The layout takes inspiration from modern, premium e-commerce themes (like Coza Store) and uses Bootstrap 5.

## 1. Global Architecture

The frontend relies on a master layout file, `templates/base.html`. All other pages extend this file.

### How to Create a New Page
To create a new page, extend `base.html` and override the `content` block:

```django
{% extends 'base.html' %}
{% block title %}My New Page{% endblock %}

{% block content %}
<div class="container py-5">
    <h1>Hello World</h1>
</div>
{% endblock %}
```

### Available Template Blocks
*   `{% block title %}`: Sets the `<title>` tag.
*   `{% block extra_head %}`: Add custom `<link>` tags or CSS for a specific page.
*   `{% block banner_carousel %}`: Used specifically on the homepage to insert full-width banners directly below the navbar.
*   `{% block content %}`: The main body of your page.
*   `{% block extra_js %}`: Add `<script>` tags specific to your page.

## 2. Reusable Components (Partials)

To keep code DRY (Don't Repeat Yourself), UI elements are broken down into partials. You can include them anywhere using Django's `{% include %}` tag.

### The Product Card (`product_card.html`)
The product card is the most reused component. It handles displaying the image, title, price, badges (Sale/Sold Out), and Add to Cart logic.

**Usage:**
```django
{% include 'products/partials/product_card.html' with product=product_instance %}
```
*Note: The `product` variable must be passed to the include.*

### Global Partials
The Navbar, Header, and Footer are automatically included in `base.html`. If you need to edit the navigation links, modify `templates/core/partials/navbar.html`.

## 3. Modularity & JavaScript (Sliders)

We use Swiper.js for all carousels. To make this 100% reusable, the logic is extracted into `static/js/sliders.js`.

### How to Create a Product Slider
You do **not** need to write custom Javascript. Simply use the standard HTML structure and assign one of the globally recognized classes to the container:

```html
<div class="swiper featured-swiper">
  <div class="swiper-wrapper">
    <!-- Loop through your products -->
    <div class="swiper-slide">
      {% include 'products/partials/product_card.html' with product=p %}
    </div>
  </div>
  <!-- Navigation Arrows -->
  <div class="swiper-button-next"></div>
  <div class="swiper-button-prev"></div>
</div>
```

**Available Slider Classes:**
*   `.featured-swiper`
*   `.popular-swiper`
*   `.new-swiper`
*   `.brand-swiper`
*   `.category-swiper`

## 4. Theming System (CSS Variables)

The design system is purely driven by CSS variables located in `static/css/main.css`. It natively supports Light and Dark modes.

### Using Theme Colors
When writing custom CSS or inline styles (which should be avoided), always use the variables instead of hardcoded hex codes.

**Correct:** `background-color: var(--surface-color);`
**Incorrect:** `background-color: #ffffff;`

### Available Variables
*   `var(--bg-color)`: Main background of the site.
*   `var(--surface-color)`: Background of cards, navbars, and elevated containers.
*   `var(--text-primary)`: Main heading text color.
*   `var(--text-secondary)`: Subtitles and muted text.
*   `var(--border-color)`: Color for dividers and borders.
*   `var(--accent-color)`: Your primary brand color (electric blue).
*   `var(--accent-light)`: A subtle, semi-transparent version of the brand color.

## 5. Adding New Features

If you want to add a completely new feature (like a "Deal of the Day" countdown block):
1.  Create the HTML component inside a new partial file: `templates/core/partials/deal_of_day.html`.
2.  Include it in `home.html` using `{% include 'core/partials/deal_of_day.html' %}`.
3.  Ensure you use `var(--surface-color)` for its background so it instantly respects dark mode.
