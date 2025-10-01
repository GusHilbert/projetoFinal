from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User # Adicionado

class Departamento(models.Model):
    nome = models.CharField('Nome', max_length=100)
    slug = models.SlugField('Slug', max_length=100, unique=True)
    descricao = models.TextField('Descrição', blank=True)
    
    class Meta:
        ordering = ('nome',)
        verbose_name = 'departamento'
        verbose_name_plural = 'departamentos'
    
    def __str__(self):
        return self.nome
        
    def get_absolute_url(self):
        return reverse('loja:produtos_por_departamento', args=[self.slug])

class Categoria(models.Model):
    departamento = models.ForeignKey(Departamento, verbose_name='Departamento', related_name='categorias', on_delete=models.CASCADE)
    nome = models.CharField('Nome', max_length=100)
    slug = models.SlugField('Slug', max_length=100, unique=True)
    descricao = models.TextField('Descrição', blank=True)
    
    class Meta:
        ordering = ('nome',)
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'
    
    def __str__(self):
        return self.nome
        
    def get_absolute_url(self):
        return reverse('loja:produtos_por_categoria', args=[self.departamento.slug, self.slug])

class Produto(models.Model):
    categoria = models.ForeignKey(Categoria, verbose_name='Categoria', related_name='produtos', on_delete=models.CASCADE)
    nome = models.CharField('Nome', max_length=100)
    slug = models.SlugField('Slug', max_length=100, unique=True)
    descricao = models.TextField('Descrição', blank=True)
    preco = models.DecimalField('Preço', max_digits=10, decimal_places=2)
    percentual_desconto = models.DecimalField('Percentual de Desconto (%)', max_digits=5, decimal_places=2, null=True, blank=True)
    preco_promocional = models.DecimalField('Preço Promocional', max_digits=10, decimal_places=2, null=True, blank=True)
    em_promocao = models.BooleanField('Em Promoção', default=False)
    estoque = models.PositiveIntegerField('Estoque', default=0)
    disponivel = models.BooleanField('Disponível', default=True)
    criado = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        ordering = ('nome',)
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse('loja:produto_detalhe', args=[self.slug])

    def save(self, *args, **kwargs):
        # Prioridade 1: O percentual de desconto é a fonte da verdade.
        if self.percentual_desconto and self.percentual_desconto > 0:
            self.preco_promocional = self.preco - (self.preco * (self.percentual_desconto / 100))
            self.em_promocao = True
        # Prioridade 2: Se o percentual não foi usado, verifique o preço promocional.
        elif self.preco_promocional and self.preco_promocional > 0:
            if self.preco > self.preco_promocional:
                desconto = self.preco - self.preco_promocional
                self.percentual_desconto = round((desconto / self.preco) * 100, 2)
                self.em_promocao = True
            else:
                # Se o preço promo for maior/igual ao normal, não é promoção.
                self.em_promocao = False
                self.percentual_desconto = 0
                self.preco_promocional = None
        # Se nenhuma das condições for atendida, não há promoção.
        else:
            self.em_promocao = False
            self.percentual_desconto = 0
            self.preco_promocional = None
            
        super().save(*args, **kwargs)

    @property
    def imagem_principal(self):
        return self.imagens.first()

class ImagemProduto(models.Model):
    produto = models.ForeignKey(Produto, related_name='imagens', on_delete=models.CASCADE)
    imagem = models.ImageField('Imagem', upload_to='produtos/', blank=True)

    class Meta:
        verbose_name = 'Imagem do Produto'
        verbose_name_plural = 'Imagens do Produto'

    def __str__(self):
        return f"Imagem de {self.produto.nome}"


class Order(models.Model):
    first_name = models.CharField('Nome', max_length=50)
    last_name = models.CharField('Sobrenome', max_length=50)
    email = models.EmailField('E-mail')
    address = models.CharField('Endereço', max_length=250)
    postal_code = models.CharField('CEP', max_length=20)
    city = models.CharField('Cidade', max_length=100)
    created = models.DateTimeField('Criado em', auto_now_add=True)
    updated = models.DateTimeField('Atualizado em', auto_now=True)
    paid = models.BooleanField('Pago', default=False)

    class Meta:
        ordering = ('-created',)
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'

    def __str__(self):
        return f'Pedido {self.id}'

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Produto, related_name='order_items', on_delete=models.CASCADE)
    price = models.DecimalField('Preço', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Quantidade', default=1)

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        return self.price * self.quantity


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cpf = models.CharField('CPF', max_length=14, unique=True, blank=True, null=True)
    telefone_celular = models.CharField('Telefone Celular', max_length=15, blank=True, null=True)

    class Meta:
        verbose_name = 'Perfil do Usuário'
        verbose_name_plural = 'Perfis dos Usuários'

    def __str__(self):
        return self.user.username
