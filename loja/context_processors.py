from .cart import Cart
from .models import Categoria

def cart(request):
    return {'cart': Cart(request)}

def categories(request):
    return {'all_categories': Categoria.objects.all()}
