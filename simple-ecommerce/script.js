/**
 * SIMPLE E-COMMERCE INTERACTIVITY
 * Minimal JS for a clean user experience.
 */

document.addEventListener('DOMContentLoaded', () => {
    const cartBtn = document.getElementById('cart-btn');
    const closeCart = document.getElementById('close-cart');
    const cartOverlay = document.getElementById('cart-overlay');

    // Toggle Cart
    if (cartBtn && cartOverlay) {
        cartBtn.addEventListener('click', () => {
            cartOverlay.classList.add('active');
            document.body.style.overflow = 'hidden'; // Prevent scrolling when cart is open
        });
    }

    // Close Cart
    if (closeCart && cartOverlay) {
        closeCart.addEventListener('click', () => {
            cartOverlay.classList.remove('active');
            document.body.style.overflow = 'auto';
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

    // Simple "Add to Cart" simulation
    const productCards = document.querySelectorAll('.product-card');
    const cartCount = document.querySelector('.cart-count');
    let count = 0;

    productCards.forEach(card => {
        // Find the add to cart button or the card itself
        const target = card.querySelector('.btn') || card;
        target.style.cursor = 'pointer';
        target.addEventListener('click', (e) => {
            e.stopPropagation(); // Prevent link click if necessary
            count++;
            if (cartCount) {
                cartCount.textContent = count;
                
                // Visual feedback
                const feedbackTarget = card.querySelector('h3');
                if (feedbackTarget) {
                    const originalText = feedbackTarget.textContent;
                    feedbackTarget.textContent = 'Added!';
                    feedbackTarget.style.color = '#4CAF50';
                    setTimeout(() => {
                        feedbackTarget.textContent = originalText;
                        feedbackTarget.style.color = '';
                    }, 1000);
                }
            }
        });
    });
});
