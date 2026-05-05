function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

document.addEventListener('DOMContentLoaded', function() {
  // AJAX add-to-cart handler
  document.querySelectorAll('.ajax-add-to-cart').forEach(function(form) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();
      const url = form.action;
      const formData = new FormData(form);
      fetch(url, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': formData.get('csrfmiddlewaretoken'),
        },
        body: formData,
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          document.querySelectorAll('.cart-count').forEach(el => {
            el.textContent = data.cart_count;
          });
          // Optionally show a notification
          if (window.toastr) {
            toastr.success('Added to cart!', 'Success', {
              timeOut: 2000,
              closeButton: true,
              progressBar: true,
              positionClass: 'toast-top-right'
            });
          }
        } else {
          if (window.toastr) {
            toastr.error(data.error || 'Could not add to cart.');
          } else {
            alert(data.error || 'Could not add to cart.');
          }
        }
      })
      .catch(() => {
        if (window.toastr) {
          toastr.error('Could not add to cart.');
        } else {
          alert('Could not add to cart.');
        }
      });
      return false;
    });
  });

  function ajaxUpdateCart(form) {
    const url = form.action;
    const formData = new FormData(form);
    fetch(url, {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': formData.get('csrfmiddlewaretoken'),
      },
      body: formData,
    })
    .then(response => response.json())
    .then(data => {
      if (data.success) {
        document.querySelectorAll('.cart-count').forEach(el => {
          el.textContent = data.cart_count;
        });
        if (data.item_subtotal !== undefined) {
          const row = form.closest('.cart-item');
          if (row) {
            const subtotalEl = row.querySelector('.fw-bold.fs-5.text-gradient-primary');
            if (subtotalEl) subtotalEl.textContent = '$' + data.item_subtotal.toFixed(2);
          }
        }
        if (data.order_summary_html) {
          const orderSummary = document.getElementById('order-summary-container');
          if (orderSummary) {
            orderSummary.innerHTML = data.order_summary_html;
            orderSummary.offsetHeight;
            attachAjaxShippingHandler();
          }
        }
        if (window.toastr) {
          toastr.success('Cart updated!');
        }
      } else {
        if (window.toastr) {
          toastr.error('Could not update cart.');
        }
      }
    })
    .catch(() => {
      if (window.toastr) {
        toastr.error('Could not update cart.');
      }
    });
  }

  document.addEventListener('submit', function(e) {
    if (e.target && e.target.classList.contains('ajax-update-cart')) {
      e.preventDefault();
      ajaxUpdateCart(e.target);
      return false;
    }
  });

  // AJAX remove cart item
  document.querySelectorAll('.ajax-remove-cart').forEach(function(form) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();
      if (!confirm('Remove this item from cart?')) return false;
      const url = form.action;
      const formData = new FormData(form);
      fetch(url, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': formData.get('csrfmiddlewaretoken'),
        },
        body: formData,
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          document.querySelectorAll('.cart-count').forEach(el => {
            el.textContent = data.cart_count;
          });
          // Remove the cart item row from the DOM
          const row = form.closest('.cart-item');
          if (row) row.remove();
          // Update cart total in UI
          if (data.total !== undefined) {
            var orderTotal = document.getElementById('orderTotal');
            if (orderTotal) orderTotal.textContent = data.total.toFixed(2);
          }
          // Replace order summary HTML
          if (data.order_summary_html) {
            const orderSummary = document.getElementById('order-summary-container');
            if (orderSummary) orderSummary.innerHTML = data.order_summary_html;
          }
          if (window.toastr) {
            toastr.success('Item removed from cart!');
          }
          if (data.order_summary_html) {
            const orderSummary = document.getElementById('order-summary-container');
            if (orderSummary) {
              orderSummary.innerHTML = data.order_summary_html;
              attachAjaxShippingHandler();
            }
          }
        } else {
          if (window.toastr) {
            toastr.error('Could not remove item.');
          }
        }
      })
      .catch(() => {
        if (window.toastr) {
          toastr.error('Could not remove item.');
        }
      });
      return false;
    });
  });

  function attachAjaxShippingHandler() {
    document.querySelectorAll('.ajax-shipping-form input[type=radio][name=shipping]').forEach(function(radio) {
      radio.addEventListener('change', function(e) {
        const form = radio.form;
        if (!form) return;
        Array.from(form.elements).forEach(el => el.disabled = true);
        const url = window.location.pathname;
        const formData = new FormData(form);
        formData.set('shipping', radio.value); // Ensure correct value is sent
        const csrfToken = form.querySelector('input[name=csrfmiddlewaretoken]')?.value;
        fetch(url, {
          method: 'POST',
          headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': csrfToken,
          },
          body: formData,
        })
        .then(response => response.json())
        .then(data => {
          Array.from(form.elements).forEach(el => el.disabled = false);
          if (data.success) {
            const orderSummary = document.getElementById('order-summary-container');
            if (orderSummary) {
              orderSummary.innerHTML = data.order_summary_html;
              orderSummary.offsetHeight;
              attachAjaxShippingHandler();
            }
            if (window.toastr) toastr.success('Shipping updated!');
          } else {
            if (window.toastr) toastr.error('Could not update shipping.');
          }
        })
        .catch(() => {
          Array.from(form.elements).forEach(el => el.disabled = false);
          if (window.toastr) toastr.error('Could not update shipping.');
        });
      });
    });
  }

  attachAjaxShippingHandler();

  // Live search suggestions
  const searchInput = document.querySelector('input[type="search"][name="q"]');
  if (searchInput) {
    // Create suggestion dropdown
    const suggestionBox = document.createElement('div');
    suggestionBox.className = 'search-suggestion-box card shadow-sm';
    suggestionBox.style.position = 'absolute';
    suggestionBox.style.zIndex = '9999';
    suggestionBox.style.display = 'none';
    suggestionBox.style.minWidth = searchInput.offsetWidth + 'px';
    searchInput.parentNode.appendChild(suggestionBox);
    let activeIndex = -1;
    let suggestions = [];

    function closeSuggestions() {
      suggestionBox.style.display = 'none';
      suggestionBox.innerHTML = '';
      activeIndex = -1;
      suggestions = [];
    }

    searchInput.addEventListener('input', function() {
      const q = this.value.trim();
      if (q.length < 2) {
        closeSuggestions();
        return;
      }
      fetch(`/search/suggest/?q=${encodeURIComponent(q)}`)
        .then(res => res.json())
        .then(data => {
          suggestions = data.results || [];
          if (!suggestions.length) {
            closeSuggestions();
            return;
          }
          suggestionBox.innerHTML = suggestions.map((item, idx) => `
            <a href="${item.url}" class="suggestion-item d-flex align-items-center gap-2 p-2 text-decoration-none${idx === activeIndex ? ' active' : ''}" style="cursor:pointer;" data-query="${item.name}">
              <img src="${item.image}" alt="${item.name}" style="width:38px;height:38px;object-fit:cover;border-radius:8px;background:#f8f9fa;">
              <span class="fw-semibold text-dark">${item.name}</span>
            </a>
          `).join('');
          suggestionBox.style.display = 'block';
          suggestionBox.style.minWidth = searchInput.offsetWidth + 'px';

          // Add click handler for suggestion tracking
          suggestionBox.querySelectorAll('.suggestion-item').forEach(function(item) {
            item.addEventListener('click', function(e) {
              const query = item.getAttribute('data-query');
              // Use sendBeacon for reliable tracking before navigation
              const formData = new FormData();
              formData.append('query', query);
              formData.append('is_suggestion', 'true');
              formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
              navigator.sendBeacon('/search/track/', new URLSearchParams(formData).toString());
              // Now navigate
              window.location = item.href;
              // Prevent default navigation to ensure tracking
              e.preventDefault();
            });
          });
        })
        .catch(err => { console.error('suggestion fetch error:', err); });
    });

    searchInput.addEventListener('keydown', function(e) {
      if (!suggestions.length || suggestionBox.style.display === 'none') return;
      if (e.key === 'ArrowDown') {
        activeIndex = (activeIndex + 1) % suggestions.length;
        updateActive();
        e.preventDefault();
      } else if (e.key === 'ArrowUp') {
        activeIndex = (activeIndex - 1 + suggestions.length) % suggestions.length;
        updateActive();
        e.preventDefault();
      } else if (e.key === 'Enter') {
        if (activeIndex >= 0 && suggestions[activeIndex]) {
          window.location.href = suggestions[activeIndex].url;
          closeSuggestions();
          e.preventDefault();
        }
      } else if (e.key === 'Escape') {
        closeSuggestions();
      }
    });

    function updateActive() {
      const items = suggestionBox.querySelectorAll('.suggestion-item');
      items.forEach((item, idx) => {
        if (idx === activeIndex) {
          item.classList.add('active');
          item.style.background = 'var(--gradient-primary, #f3e6f5)';
        } else {
          item.classList.remove('active');
          item.style.background = '';
        }
      });
    }

    document.addEventListener('click', function(e) {
      if (!suggestionBox.contains(e.target) && e.target !== searchInput) {
        closeSuggestions();
      }
    });
  }

  // Review plus/minus button logic:
  // Remove direct event listeners for plus/minus buttons
  // Use event delegation instead

  document.addEventListener('click', function(e) {
    let target = e.target;
    // If the icon is clicked, get the parent button
    if (target.classList.contains('bi-dash') || target.classList.contains('bi-plus')) {
      target = target.closest('button');
    }
    if (target && target.classList.contains('btn-qty-minus')) {
      e.preventDefault();
      const form = target.closest('.cart-qty-form');
      const qtyInput = form.querySelector('.cart-qty-input');
      let val = parseInt(qtyInput.value) || 1;
      if (val > 1) {
        qtyInput.value = val - 1;
        ajaxUpdateCart(form);
      }
    }
    if (target && target.classList.contains('btn-qty-plus')) {
      e.preventDefault();
      const form = target.closest('.cart-qty-form');
      const qtyInput = form.querySelector('.cart-qty-input');
      let val = parseInt(qtyInput.value) || 1;
      qtyInput.value = val + 1;
      ajaxUpdateCart(form);
    }
  });

  // Add change event listener for quantity input
  document.querySelectorAll('.cart-qty-input').forEach(function(input) {
    input.addEventListener('keydown', function(e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        ajaxUpdateCart(input.closest('.cart-qty-form'));
      }
    });
    input.addEventListener('change', function() {
      let val = parseInt(input.value) || 1;
      if (val < 1) val = 1;
      input.value = val;
      ajaxUpdateCart(input.closest('.cart-qty-form'));
    });
  });
});

document.addEventListener('DOMContentLoaded', function () {
  // CSRF helper
  // Event delegation for wishlist forms
  document.body.addEventListener('submit', function (e) {
    const form = e.target.closest('.js-wishlist-form');
    if (!form) return;
    e.preventDefault();

    const productId = form.dataset.productId;
    const inWishlist = form.dataset.inWishlist === '1';
    const url = form.action;
    const csrftoken = getCookie('csrftoken');

    fetch(url, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrftoken,
        'X-Requested-With': 'XMLHttpRequest',
        'Accept': 'application/json',
      },
      body: new FormData(form)
    })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          // Toggle icon and state
          const btn = form.querySelector('.js-wishlist-btn');
          if (data.in_wishlist) {
            btn.innerHTML = '<i class="bi bi-heart-fill text-danger"></i>';
            btn.title = 'Remove from Wishlist';
            form.dataset.inWishlist = '1';
            form.action = `/accounts/wishlist/remove/${productId}/`;
          } else {
            btn.innerHTML = '<i class="bi bi-heart"></i>';
            btn.title = 'Add to Wishlist';
            form.dataset.inWishlist = '0';
            form.action = `/accounts/wishlist/add/${productId}/`;
          }
        } else {
          alert(data.error || 'Could not update wishlist.');
        }
      })
      .catch(() => {
        alert('Could not update wishlist.');
    });
  });
}); 