import './style.css'
import { eliteProducts, secretProducts } from './products.js'

// --- STATE MANAGEMENT ---
let cart = JSON.parse(localStorage.getItem('exclusive_cart') || '[]');

// --- AUTH CHECK & REVEAL ---
const userData = JSON.parse(localStorage.getItem('exclusive_user'));
const authLink = document.getElementById('nav-auth-link');
const secretVault = document.getElementById('secret-vault');
const secretGrid = document.getElementById('secret-grid');

if (userData && authLink) {
    authLink.innerText = 'Profile';
    authLink.href = 'profile.html';
    
    if (secretVault && secretGrid) {
        secretVault.style.display = 'block';
        secretGrid.innerHTML = secretProducts.map(product => `
            <div class="exclusive-card reveal" data-id="${product.id}" style="border-color: var(--accent);">
                <div style="position: absolute; top: 1rem; left: 1rem; background: var(--accent); color: var(--primary); font-size: 0.6rem; padding: 0.2rem 0.5rem; letter-spacing: 1px; z-index: 5;">SECRET</div>
                <img src="${product.image}" class="card-img" alt="${product.name}">
                <p class="card-category">${product.category}</p>
                <h3 class="card-title">${product.name}</h3>
                <p style="color: var(--accent); font-size: 1.1rem; margin-bottom: 1rem;">$${product.price.toLocaleString()}</p>
                <div style="display: flex; gap: 0.5rem;">
                    <button class="view-btn" style="background: white; border: none; color: black; padding: 0.5rem 1rem; font-size: 0.7rem; letter-spacing: 1px; cursor: pointer; text-transform: uppercase;">View</button>
                    <button class="add-to-cart-btn" style="background: none; border: 1px solid var(--accent); color: var(--accent); padding: 0.5rem 1rem; font-size: 0.7rem; letter-spacing: 1px; cursor: pointer; text-transform: uppercase;">Add to Vault</button>
                </div>
            </div>
        `).join('');
    }
}

// --- UI ELEMENTS ---
const cursor = document.querySelector('.cursor');
const cartDrawer = document.getElementById('cart-drawer');
const cartTrigger = document.getElementById('cart-trigger');
const closeCart = document.getElementById('close-cart');
const cartItemsContainer = document.getElementById('cart-items');
const cartCount = document.getElementById('cart-count');
const cartTotal = document.getElementById('cart-total-price');
const notification = document.getElementById('notification');
const checkoutBtn = document.querySelector('.cart-footer .btn-exclusive');
const productGrid = document.querySelector('.exclusive-grid');
const productModal = document.getElementById('product-modal');
const closeModal = document.getElementById('close-modal');
const modalImg = document.getElementById('modal-img');
const modalTitle = document.getElementById('modal-title');
const modalCategory = document.getElementById('modal-category');
const modalPrice = document.getElementById('modal-price');
const modalDesc = document.getElementById('modal-desc');
const modalAddBtn = document.getElementById('modal-add-btn');

// Search & Filter & Mobile Nav Elements
const searchOverlay = document.getElementById('search-overlay');
const searchTrigger = document.getElementById('search-trigger');
const searchClose = document.getElementById('search-close');
const searchInput = document.getElementById('search-input');
const searchResults = document.getElementById('search-results');
const mobileMenu = document.getElementById('mobile-menu');
const mobileOpen = document.getElementById('mobile-menu-open');
const mobileClose = document.getElementById('mobile-menu-close');
const filterItems = document.querySelectorAll('.filter-item');

let currentModalProductId = null;
let currentFilter = 'all';

// --- RENDER PRODUCTS ---
const renderProducts = (filter = 'all', query = '') => {
    if (!productGrid) return;
    
    let filtered = eliteProducts;
    if (filter !== 'all') {
        filtered = eliteProducts.filter(p => p.category === filter);
    }
    if (query) {
        filtered = filtered.filter(p => p.name.toLowerCase().includes(query.toLowerCase()));
    }

    productGrid.innerHTML = filtered.map(product => `
        <div class="exclusive-card reveal" data-id="${product.id}">
            <img src="${product.image}" class="card-img" alt="${product.name}">
            <p class="card-category">${product.category}</p>
            <h3 class="card-title">${product.name}</h3>
            <p style="color: var(--text-dim); font-size: 0.8rem; margin-bottom: 1rem;">$${product.price.toLocaleString()}</p>
            <div style="display: flex; gap: 0.5rem;">
                <button class="view-btn" style="background: white; border: none; color: black; padding: 0.5rem 1rem; font-size: 0.7rem; letter-spacing: 1px; cursor: pointer; text-transform: uppercase;">View</button>
                <button class="add-to-cart-btn" style="background: none; border: 1px solid var(--accent); color: var(--accent); padding: 0.5rem 1rem; font-size: 0.7rem; letter-spacing: 1px; cursor: pointer; text-transform: uppercase;">Add to Vault</button>
            </div>
        </div>
    `).join('');
    
    setTimeout(revealOnScroll, 100);
};

// --- SEARCH LOGIC ---
const toggleSearch = () => {
    searchOverlay.classList.toggle('active');
    if (searchOverlay.classList.contains('active')) {
        searchInput.focus();
    }
};

searchInput.addEventListener('input', (e) => {
    const query = e.target.value;
    if (query.length > 1) {
        const matches = eliteProducts.filter(p => p.name.toLowerCase().includes(query.toLowerCase()));
        searchResults.innerHTML = matches.map(p => `
            <div class="exclusive-card" data-id="${p.id}" style="aspect-ratio: 16/9; opacity: 1; transform: none;">
                <img src="${p.image}" class="card-img" style="opacity: 0.5">
                <h4 style="font-size: 1rem; font-weight: 300;">${p.name}</h4>
                <p style="color: var(--accent); font-size: 0.7rem;">VIEW PRODUCT</p>
            </div>
        `).join('');
    } else {
        searchResults.innerHTML = '';
    }
});

// --- FILTER LOGIC ---
filterItems.forEach(item => {
    item.addEventListener('click', () => {
        filterItems.forEach(i => i.classList.remove('active'));
        item.classList.add('active');
        currentFilter = item.dataset.filter;
        renderProducts(currentFilter);
    });
});

// --- MOBILE NAV LOGIC ---
const toggleMobileMenu = () => {
    mobileMenu.classList.toggle('active');
};

const allProducts = [...eliteProducts, ...secretProducts];

// --- MODAL LOGIC ---
const openModal = (productId) => {
    const product = allProducts.find(p => p.id === parseInt(productId));
    if (product) {
        currentModalProductId = product.id;
        modalImg.src = product.image;
        modalTitle.innerText = product.name;
        modalCategory.innerText = product.category;
        modalPrice.innerText = `$${product.price.toLocaleString()}`;
        modalDesc.innerText = product.description;
        productModal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
};

const closeProductModal = () => {
    productModal.classList.remove('active');
    document.body.style.overflow = 'auto';
};

// --- CART LOGIC ---
const toggleCart = () => {
    cartDrawer.classList.toggle('active');
};

const addToCart = (productId) => {
    const product = allProducts.find(p => p.id === parseInt(productId));
    if (product) {
        cart.push(product);
        updateCartUI();
        showNotification(`${product.name} Added to Vault`);
    }
};

const removeFromCart = (index) => {
    cart.splice(index, 1);
    updateCartUI();
};

const updateCartUI = () => {
    localStorage.setItem('exclusive_cart', JSON.stringify(cart));
    cartCount.innerText = cart.length;
    cartItemsContainer.innerHTML = cart.map((item, index) => `
        <div class="cart-item">
            <img src="${item.image}" class="cart-item-img">
            <div class="cart-item-info">
                <h4>${item.name}</h4>
                <p>$${item.price.toLocaleString()}</p>
                <span style="font-size: 0.7rem; color: #ff4757; cursor: pointer;" onclick="window.removeCartItem(${index})">Remove</span>
            </div>
        </div>
    `).join('');
    
    const total = cart.reduce((sum, item) => sum + item.price, 0);
    cartTotal.innerText = `$${total.toLocaleString()}`;
};

const showNotification = (message) => {
    notification.innerText = message;
    notification.classList.add('active');
    setTimeout(() => notification.classList.remove('active'), 3000);
};

// Expose removal to window for onclick
window.removeCartItem = removeFromCart;

// --- INTERACTIVITY ---

// Custom Cursor
document.addEventListener('mousemove', (e) => {
    cursor.style.left = e.clientX + 'px';
    cursor.style.top = e.clientY + 'px';
});

// Reveal Animation
const revealOnScroll = () => {
    const reveals = document.querySelectorAll('.reveal');
    reveals.forEach(el => {
        const windowHeight = window.innerHeight;
        const elementTop = el.getBoundingClientRect().top;
        if (elementTop < windowHeight - 100) {
            el.classList.add('active');
        }
    });
};

// Event Listeners
cartTrigger.addEventListener('click', toggleCart);
closeCart.addEventListener('click', toggleCart);
closeModal.addEventListener('click', closeProductModal);

searchTrigger.addEventListener('click', toggleSearch);
searchClose.addEventListener('click', toggleSearch);

mobileOpen.addEventListener('click', toggleMobileMenu);
mobileClose.addEventListener('click', toggleMobileMenu);

modalAddBtn.addEventListener('click', () => {
    if (currentModalProductId) {
        addToCart(currentModalProductId);
        closeProductModal();
    }
});

document.addEventListener('click', (e) => {
    if (e.target.classList.contains('add-to-cart-btn')) {
        const card = e.target.closest('.exclusive-card');
        addToCart(card.dataset.id);
    }
    if (e.target.classList.contains('view-btn')) {
        const card = e.target.closest('.exclusive-card');
        openModal(card.dataset.id);
    }
    if (e.target === productModal) {
        closeProductModal();
    }
});

checkoutBtn.addEventListener('click', () => {
    if (cart.length > 0) {
        window.location.href = 'checkout.html';
    } else {
        showNotification('Your Vault is Empty');
    }
});

// AMBIENT LIGHT TOGGLE
const lightToggle = document.getElementById('light-toggle');
if (lightToggle) {
    lightToggle.addEventListener('click', () => {
        document.body.classList.toggle('light-mode');
        showNotification(document.body.classList.contains('light-mode') ? 'Ambient Lighting: Active' : 'Ambient Lighting: Dimmed');
    });
}

// HERO PARALLAX
const heroBg = document.getElementById('hero-bg');
document.addEventListener('mousemove', (e) => {
    if (heroBg) {
        const x = (window.innerWidth - e.pageX * 2) / 100;
        const y = (window.innerHeight - e.pageY * 2) / 100;
        heroBg.style.transform = `translateX(${x}px) translateY(${y}px)`;
    }
});

// NEWSLETTER
const newsletterForm = document.getElementById('newsletter-form');
if (newsletterForm) {
    newsletterForm.addEventListener('submit', (e) => {
        e.preventDefault();
        showNotification('Briefing Requested. Access Granted.');
        newsletterForm.reset();
    });
}

// Initialize
window.addEventListener('scroll', revealOnScroll);
renderProducts();
revealOnScroll();

console.log('Exclusive Ecommerce initialized. 🌙');
