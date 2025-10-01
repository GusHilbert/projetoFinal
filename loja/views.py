from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
import json
import urllib.request
from decimal import Decimal
from django.views.decorators.http import require_POST
from django.db.models import Q, Sum
from django.db import transaction
from .cart import Cart
from .forms import UserRegistrationForm
from .models import Departamento, Categoria, Produto, Order
from blog.models import Post # Adicionado
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

def home(request):
    produtos_destaque = Produto.objects.filter(disponivel=True)[:6]
    departamentos = Departamento.objects.all()
    categorias = Categoria.objects.all()
    produtos_promocao = Produto.objects.filter(disponivel=True, em_promocao=True)
    recent_posts = Post.objects.all()[:3] # Adicionado
    return render(request, 'loja/home.html', {
        'produtos_destaque': produtos_destaque,
        'departamentos': departamentos,
        'categorias': categorias,
        'produtos_promocao': produtos_promocao,
        'recent_posts': recent_posts, # Adicionado
    })

def produtos(request):
    categorias = Categoria.objects.all()
    produtos = Produto.objects.filter(disponivel=True)
    query = request.GET.get('q')
    categoria_selecionada_slug = request.GET.get('categoria', None)
    categoria_selecionada = None
    filtro = request.GET.get('filtro')

    if categoria_selecionada_slug:
        categoria_selecionada = get_object_or_404(Categoria, slug=categoria_selecionada_slug)
        produtos = produtos.filter(categoria=categoria_selecionada)
    
    if query:
        produtos = produtos.filter(
            Q(nome__icontains=query) |
            Q(descricao__icontains=query) |
            Q(categoria__nome__icontains=query) |
            Q(categoria__departamento__nome__icontains=query)
        ).distinct()

    if filtro == 'ofertas':
        produtos = produtos.filter(em_promocao=True)
    elif filtro == 'mais-vendidos':
        produtos = produtos.annotate(total_vendido=Sum('order_items__quantity')).order_by('-total_vendido')

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        try:
            min_price = float(min_price)
            produtos = produtos.filter(
                Q(em_promocao=True, preco_promocional__gte=min_price) |
                Q(em_promocao=False, preco__gte=min_price) |
                Q(em_promocao=True, preco_promocional__isnull=True, preco__gte=min_price) # Fallback if promo price is null
            )
        except ValueError:
            pass # Ignore invalid price
    
    if max_price:
        try:
            max_price = float(max_price)
            produtos = produtos.filter(
                Q(em_promocao=True, preco_promocional__lte=max_price) |
                Q(em_promocao=False, preco__lte=max_price) |
                Q(em_promocao=True, preco_promocional__isnull=True, preco__lte=max_price) # Fallback if promo price is null
            )
        except ValueError:
            pass # Ignore invalid price

    ordem = request.GET.get('ordem', '')
    if ordem == 'nome_asc':
        produtos = produtos.order_by('nome')
    elif ordem == 'nome_desc':
        produtos = produtos.order_by('-nome')
    elif ordem == 'preco_asc':
        produtos = produtos.order_by('preco')
    elif ordem == 'preco_desc':
        produtos = produtos.order_by('-preco')
    
    context = {
        'produtos': produtos,
        'categorias': categorias,
        'categoria_selecionada': categoria_selecionada,
        'ordem_atual': ordem,
        'search_query': query,
        'filtro': filtro,
    }
    
    return render(request, 'loja/produtos.html', context)

def produto_detalhe(request, slug):
    produto = get_object_or_404(Produto, slug=slug, disponivel=True)
    produtos_relacionados = Produto.objects.filter(categoria=produto.categoria).exclude(id=produto.id)[:4]
    return render(request, 'loja/produto_detalhe.html', {
        'produto': produto,
        'produtos_relacionados': produtos_relacionados
    })

def produtos_por_departamento(request, departamento_slug):
    departamento = get_object_or_404(Departamento, slug=departamento_slug)
    categorias = departamento.categorias.all()
    produtos = Produto.objects.filter(categoria__departamento=departamento, disponivel=True)
    
    # Ordenação dos produtos
    ordem = request.GET.get('ordem', '')
    if ordem == 'nome_asc':
        produtos = produtos.order_by('nome')
    elif ordem == 'nome_desc':
        produtos = produtos.order_by('-nome')
    elif ordem == 'preco_asc':
        produtos = produtos.order_by('preco')
    elif ordem == 'preco_desc':
        produtos = produtos.order_by('-preco')
    
    return render(request, 'loja/produtos.html', {
        'departamento': departamento,
        'categorias': categorias,
        'produtos': produtos,
        'ordem_atual': ordem
    })

def produtos_por_categoria(request, departamento_slug, categoria_slug):
    departamento = get_object_or_404(Departamento, slug=departamento_slug)
    categoria = get_object_or_404(Categoria, slug=categoria_slug, departamento=departamento)
    produtos = Produto.objects.filter(categoria=categoria, disponivel=True)
    
    # Ordenação dos produtos
    ordem = request.GET.get('ordem', '')
    if ordem == 'nome_asc':
        produtos = produtos.order_by('nome')
    elif ordem == 'nome_desc':
        produtos = produtos.order_by('-nome')
    elif ordem == 'preco_asc':
        produtos = produtos.order_by('preco')
    elif ordem == 'preco_desc':
        produtos = produtos.order_by('-preco')
    
    return render(request, 'loja/produtos.html', {
        'departamento': departamento,
        'categoria': categoria,
        'produtos': produtos,
        'ordem_atual': ordem
    })

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Produto, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    cart.add(product=product, quantity=quantity)
    return redirect('loja:carrinho')

def cart_increase(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Produto, id=product_id)
    cart.add(product=product, quantity=1)
    return redirect('loja:carrinho')

def cart_decrease(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Produto, id=product_id)
    cart.decrease(product)
    return redirect('loja:carrinho')

def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Produto, id=product_id)
    cart.remove(product)
    return redirect('loja:carrinho')

def carrinho(request):
    cart = Cart(request)
    return render(request, 'loja/carrinho.html', {'cart': cart})

def calcular_frete(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            cep = data.get('cep')
            cart = Cart(request)
            cart_total = cart.get_total_price()
            shipping_cost = Decimal('0.00')
            location_data = {}

            if not cep:
                return JsonResponse({'error': 'CEP não fornecido'}, status=400)

            cep_digits = ''.join(filter(str.isdigit, cep))

            if len(cep_digits) == 8:
                # Lógica para CEPs brasileiros: primeiro busca o endereço
                try:
                    with urllib.request.urlopen(f'https://viacep.com.br/ws/{cep_digits}/json/') as url:
                        location_data = json.loads(url.read().decode())
                except urllib.error.URLError:
                    return JsonResponse({'error': 'Não foi possível consultar o CEP'}, status=500)

                if location_data.get('erro'):
                    return JsonResponse({'error': 'CEP não encontrado'}, status=404)

                # Agora, com o endereço em mãos, aplica as regras de frete
                if cart_total > 2500:
                    shipping_cost = Decimal('0.00')
                else:
                    cidade = location_data.get('localidade', '')
                    estado = location_data.get('uf', '')
                    if cidade == 'Petrópolis' and estado == 'RJ':
                        shipping_cost = Decimal('0.00')
                    elif estado == 'RJ':
                        shipping_cost = Decimal('34.00')
                    else: # Outras localidades no Brasil
                        shipping_cost = Decimal('49.90')
            else:
                # Lógica para frete internacional (CEP não brasileiro)
                if cart_total > 2500:
                    shipping_cost = Decimal('0.00')
                else:
                    cart_total_float = float(cart_total)
                    shipping_cost_float = max(100.00, cart_total_float * 0.10)
                    shipping_cost = Decimal(str(shipping_cost_float))

            total_price = cart_total + shipping_cost

            address_response = {
                'logradouro': location_data.get('logradouro'),
                'bairro': location_data.get('bairro'),
                'localidade': location_data.get('localidade'),
                'uf': location_data.get('uf'),
            }

            return JsonResponse({
                'shipping_cost': f'{shipping_cost:.2f}',
                'total_price': f'{total_price:.2f}',
                'address': address_response
            })

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Método inválido'}, status=405)

def contato(request):
    return render(request, 'loja/contato.html')

def sobre(request):
    return render(request, 'loja/sobre.html')
    
def departamentos(request):
    departamentos = Departamento.objects.all()
    return render(request, 'loja/departamentos.html', {'departamentos': departamentos})

@login_required
def checkout(request):
    cart = Cart(request)
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            for item in cart:
                OrderItem.objects.create(order=order,
                                         product=item['product'],
                                         price=item['price'],
                                         quantity=item['quantity'])
                # Dá baixa no estoque
                product = item['product']
                product.estoque -= item['quantity']
                product.save()
            # Limpa o carrinho
            cart.clear()
            return render(request,
                          'loja/order_created.html',
                          {'order': order})
    else:
        form = OrderCreateForm()
    return render(request,
                  'loja/checkout.html',
                  {'cart': cart, 'form': form})

@transaction.atomic
def cadastro(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('loja:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'loja/cadastro.html', {'form': form})

@login_required
def perfil(request):
    orders = Order.objects.filter(email=request.user.email).order_by('-created')
    return render(request, 'loja/perfil.html', {'orders': orders})

@require_POST
def cart_add_ajax(request):
    cart = Cart(request)
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1) # Get quantity, default to 1
        
        if not product_id:
            return JsonResponse({'status': 'error', 'message': 'Product ID não encontrado'}, status=400)
        
        product = get_object_or_404(Produto, id=product_id)
        cart.add(product=product, quantity=int(quantity)) # Use the received quantity
        
        return JsonResponse({'status': 'ok', 'cart_total_items': len(cart)})
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'JSON inválido'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
