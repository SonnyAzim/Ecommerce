/**
 * sliders.js
 * 
 * This file handles the initialization of all Swiper carousels globally.
 * To use a slider, simply add the appropriate class (e.g., .featured-swiper)
 * to your Swiper container in any HTML template.
 */
document.addEventListener('DOMContentLoaded', function() {
    // Shared breakpoint configuration for standard product sliders
    const standardBreakpoints = {
        320: { slidesPerView: 1.2, spaceBetween: 20 },
        576: { slidesPerView: 2.2, spaceBetween: 25 }, 
        768: { slidesPerView: 3.2, spaceBetween: 25 }, 
        1200: { slidesPerView: 4.2, spaceBetween: 30 } 
    };

    // 1. Featured Products Slider
    if (document.querySelector('.featured-swiper')) {
        new Swiper('.featured-swiper', {
            slidesPerView: 'auto',
            spaceBetween: 25,
            navigation: { nextEl: '.featured-swiper .swiper-button-next', prevEl: '.featured-swiper .swiper-button-prev' },
            breakpoints: standardBreakpoints
        });
    }

    // 2. Popular Products Slider
    if (document.querySelector('.popular-swiper')) {
        new Swiper('.popular-swiper', {
            slidesPerView: 'auto',
            spaceBetween: 25,
            navigation: { nextEl: '.popular-swiper .swiper-button-next', prevEl: '.popular-swiper .swiper-button-prev' },
            breakpoints: standardBreakpoints
        });
    }

    // 3. New Arrivals Slider
    if (document.querySelector('.new-swiper')) {
        new Swiper('.new-swiper', {
            slidesPerView: 'auto',
            spaceBetween: 25,
            navigation: { nextEl: '.new-swiper .swiper-button-next', prevEl: '.new-swiper .swiper-button-prev' },
            breakpoints: standardBreakpoints
        });
    }

    // 4. Most Searched Slider
    if (document.querySelector('.most-searched-swiper')) {
        new Swiper('.most-searched-swiper', {
            slidesPerView: 'auto',
            spaceBetween: 25,
            navigation: { nextEl: '.most-searched-swiper .swiper-button-next', prevEl: '.most-searched-swiper .swiper-button-prev' },
            breakpoints: standardBreakpoints
        });
    }

    // 5. Brands Slider
    if (document.querySelector('.brand-swiper')) {
        new Swiper('.brand-swiper', {
            slidesPerView: 2,
            spaceBetween: 15,
            navigation: { nextEl: '.brand-swiper .swiper-button-next', prevEl: '.brand-swiper .swiper-button-prev' },
            breakpoints: { 576: { slidesPerView: 3 }, 768: { slidesPerView: 5 }, 1200: { slidesPerView: 7 } }
        });
    }

    // 6. Category Slider
    if (document.querySelector('.category-swiper')) {
        new Swiper('.category-swiper', {
            slidesPerView: 1.2,
            spaceBetween: 15,
            navigation: {
                nextEl: '.category-swiper .swiper-button-next',
                prevEl: '.category-swiper .swiper-button-prev',
            },
            breakpoints: {
                576: { slidesPerView: 2.2 },
                768: { slidesPerView: 3.2 },
                992: { slidesPerView: 4.2 },
                1200: { slidesPerView: 5.2 }
            }
        });
    }
});
