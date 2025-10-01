console.log("cart_ajax.js loaded");

document.addEventListener('DOMContentLoaded', () => {
    console.log("DOM fully loaded and parsed");
    const cartToastEl = document.getElementById('cartToast');
    const cartToast = new bootstrap.Toast(cartToastEl);
    const cartBadge = document.querySelector('.header-link .badge');
    const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    // Select all add-to-cart buttons
    document.querySelectorAll('.btn-add-to-cart, .btn-add-to-cart-detail').forEach(button => {
        console.log('Adding event listener to button:', button);
        button.addEventListener('click', (e) => {
            e.preventDefault();
            const productId = button.dataset.produtoId;
            const url = document.getElementById('cart-ajax-script').dataset.url;
            let quantity = 1; // Default quantity for card buttons

            // If it's the detail page button, get quantity from input
            if (button.classList.contains('btn-add-to-cart-detail')) {
                const quantityInput = document.getElementById('quantidade');
                if (quantityInput) {
                    quantity = parseInt(quantityInput.value, 10);
                    if (isNaN(quantity) || quantity < 1) {
                        quantity = 1; // Fallback to 1 if invalid
                    }
                }
            }

            console.log('Adding to cart:', { productId, quantity });

            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                },
                body: JSON.stringify({
                    'product_id': productId,
                    'quantity': quantity // Include quantity in the request
                })
            })
            .then(response => response.json())
            .then(data => {
                console.log('Add to cart response:', data);
                if (data.status === 'ok') {
                    cartToast.show();
                    if (cartBadge) {
                        cartBadge.textContent = data.cart_total_items;
                        cartBadge.classList.remove('d-none');
                    } else {
                        const cartIcon = document.querySelector('.header-link .bi-cart-fill');
                        if(cartIcon) {
                            const newBadge = document.createElement('span');
                            newBadge.className = 'position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger';
                            newBadge.textContent = data.cart_total_items;
                            cartIcon.parentElement.appendChild(newBadge);
                        }
                    }
                } else {
                    console.error('Erro ao adicionar produto:', data.message);
                }
            })
            .catch(error => {
                console.error('Erro no fetch:', error);
            });
        });
    });
});

