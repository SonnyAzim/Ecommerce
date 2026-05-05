/**
 * SIMPLE E-COMMERCE INTERACTIVITY
 * Minimal JS for a clean user experience.
 */

document.addEventListener('DOMContentLoaded', () => {
    const cartBtn = document.getElementById('cart-btn');
    const cartOverlay = document.getElementById('cart-overlay');

    // Toggle Cart
    if (cartBtn && cartOverlay) {
        cartBtn.addEventListener('click', () => {
            cartOverlay.classList.add('active');
            document.body.style.overflow = 'hidden';
        });
    }

    // Close Cart on click outside
    window.addEventListener('click', (e) => {
        if (e.target === cartOverlay) {
            cartOverlay.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    });

    // Slideshow Logic
    let slideIndex = 1;
    const slides = document.getElementsByClassName("slide");
    
    function showSlides(n) {
        if (slides.length === 0) return;
        if (n > slides.length) {slideIndex = 1}
        if (n < 1) {slideIndex = slides.length}
        for (let i = 0; i < slides.length; i++) {
            slides[i].style.display = "none";
        }
        slides[slideIndex-1].style.display = "block";
    }

    if (slides.length > 0) {
        showSlides(slideIndex);
        
        // Auto slide
        setInterval(() => {
            slideIndex++;
            showSlides(slideIndex);
        }, 5000);

        // Next/prev controls
        const prevBtn = document.querySelector('.prev');
        const nextBtn = document.querySelector('.next');
        if (prevBtn) prevBtn.onclick = () => showSlides(slideIndex -= 1);
        if (nextBtn) nextBtn.onclick = () => showSlides(slideIndex += 1);
    }

    // FAQ Accordion
    const faqItems = document.querySelectorAll('.faq-question');
    faqItems.forEach(item => {
        item.addEventListener('click', () => {
            const answer = item.nextElementSibling;
            if (answer.style.maxHeight) {
                answer.style.maxHeight = null;
            } else {
                answer.style.maxHeight = answer.scrollHeight + "px";
            }
        });
    });

    // --- AJAX Cart Logic ---

    function attachCartEvents() {
        const closeCart = document.getElementById('close-cart');
        if (closeCart && cartOverlay) {
            closeCart.addEventListener('click', () => {
                cartOverlay.classList.remove('active');
                document.body.style.overflow = 'auto';
            });
        }

        // AJAX Remove from Cart in Sidebar
        const removeForms = document.querySelectorAll('.ajax-remove-form');
        removeForms.forEach(form => {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                const url = form.action;
                const formData = new FormData(form);

                fetch(url, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': formData.get('csrfmiddlewaretoken')
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        const cartCounts = document.querySelectorAll('.cart-count');
                        cartCounts.forEach(c => c.textContent = data.cart_count);
                        if (data.cart_html) {
                            cartOverlay.innerHTML = data.cart_html;
                            attachCartEvents(); // Re-attach for new content
                        }
                    }
                });
            });
        });
    }

    // AJAX Add to Cart
    const addToCartForms = document.querySelectorAll('form[action*="add_to_cart"]');
    addToCartForms.forEach(form => {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const url = form.action;
            const formData = new FormData(form);

            fetch(url, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': formData.get('csrfmiddlewaretoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const cartCounts = document.querySelectorAll('.cart-count');
                    cartCounts.forEach(c => c.textContent = data.cart_count);
                    if (cartOverlay && data.cart_html) {
                        cartOverlay.innerHTML = data.cart_html;
                        cartOverlay.classList.add('active');
                        document.body.style.overflow = 'hidden';
                        attachCartEvents();
                    }
                } else {
                    alert(data.error || 'Something went wrong. Please try again.');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred. Please try again.');
            });
        });
    });

    // Initialize events on page load
    attachCartEvents();
    // Search Overlay Logic
    const searchBtn = document.getElementById('search-btn');
    const searchOverlay = document.getElementById('search-overlay');
    const searchClose = document.getElementById('search-close');
    const searchInput = document.getElementById('search-input');
    const searchSuggestions = document.getElementById('search-suggestions');

    if (searchBtn && searchOverlay) {
        console.log('Search elements found, attaching listeners...');
        searchBtn.addEventListener('click', (e) => {
            console.log('Search button clicked');
            e.preventDefault();
            searchOverlay.classList.add('active');
            setTimeout(() => {
                if (searchInput) searchInput.focus();
            }, 300);
            document.body.style.overflow = 'hidden';
        });

        if (searchClose) {
            searchClose.addEventListener('click', () => {
                searchOverlay.classList.remove('active');
                document.body.style.overflow = 'auto';
            });
        }

        // Close on Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && searchOverlay.classList.contains('active')) {
                searchOverlay.classList.remove('active');
                document.body.style.overflow = 'auto';
            }
        });

        // Search Suggestions AJAX
        let debounceTimer;
        searchInput.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            const query = e.target.value.trim();
            
            if (query.length < 2) {
                searchSuggestions.innerHTML = '';
                return;
            }

            debounceTimer = setTimeout(() => {
                fetch(`/search/suggest/?q=${encodeURIComponent(query)}`)
                    .then(response => response.json())
                    .then(data => {
                        if (data.results.length > 0) {
                            searchSuggestions.innerHTML = data.results.map(item => `
                                <a href="${item.url}" class="suggestion-item">
                                    <img src="${item.image}" class="suggestion-image">
                                    <div class="suggestion-info">
                                        <h4>${item.name}</h4>
                                        <p>View Product</p>
                                    </div>
                                </a>
                            `).join('');
                        } else {
                            searchSuggestions.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No products found.</p>';
                        }
                    });
            }, 300);
        });
    // Wishlist Toggle Logic
    const wishlistBtns = document.querySelectorAll('#wishlist-toggle, .wishlist-toggle-mini');
    wishlistBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            const productId = this.getAttribute('data-product-id');
            const isActive = this.classList.contains('active');
            const url = isActive ? `/accounts/wishlist/remove/${productId}/` : `/accounts/wishlist/add/${productId}/`;
            
            fetch(url, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.classList.toggle('active');
                } else if (data.status === 403 || data.error === 'login_required') {
                    window.location.href = '/accounts/login/';
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });
});
