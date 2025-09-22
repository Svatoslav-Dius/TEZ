new Swiper('.image-slider', {
    navigation: {
        nextEl: '.swiper-button-next',
        prevEl: '.swiper-button-prev'
    },
    pagination: {
        el: '.swiper-pagination',
        clickable: true,
    },
    grabCursor: true,
    keyboard: {
        onlyInViewport: true,
    },
    loop: true,
    autoplay: {
        delay: 6000,
        
    }
});

