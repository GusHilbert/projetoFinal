document.addEventListener('DOMContentLoaded', function() {
    const carouselWrapper = document.querySelector('.carousel-wrapper');
    const prevButton = document.querySelector('.carousel-control.prev');
    const nextButton = document.querySelector('.carousel-control.next');
    
    if (!carouselWrapper || !prevButton || !nextButton) return;
    
    const itemWidth = 320; // largura do item + margem
    
    prevButton.addEventListener('click', function() {
        carouselWrapper.scrollBy({
            left: -itemWidth,
            behavior: 'smooth'
        });
    });
    
    nextButton.addEventListener('click', function() {
        carouselWrapper.scrollBy({
            left: itemWidth,
            behavior: 'smooth'
        });
    });
});