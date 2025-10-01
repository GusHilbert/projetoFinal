from django.contrib import admin
from .models import Departamento, Categoria, Produto, Order, OrderItem, ImagemProduto

# Tradução dos nomes no admin
admin.site.site_header = 'Administração do Universo Miau'
admin.site.site_title = 'Universo Miau'
admin.site.index_title = 'Painel de Controle'

@admin.register(Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'slug']
    prepopulated_fields = {'slug': ('nome',)}

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'departamento', 'slug']
    list_filter = ['departamento']
    prepopulated_fields = {'slug': ('nome',)}

class ImagemProdutoInline(admin.TabularInline):
    model = ImagemProduto
    extra = 1

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'preco', 'percentual_desconto', 'preco_promocional', 'em_promocao', 'estoque', 'disponivel']
    list_filter = ['disponivel', 'em_promocao', 'categoria', 'categoria__departamento']
    list_editable = ['preco', 'percentual_desconto', 'preco_promocional', 'em_promocao', 'estoque', 'disponivel']
    prepopulated_fields = {'slug': ('nome',)}
    inlines = [ImagemProdutoInline]
    search_fields = ['nome', 'descricao'] # Adicionado para autocomplete no blog

    class Media:
        js = ('js/admin_produto.js',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0 # Não mostra formulários extras para adicionar itens por aqui

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'email',
                    'address', 'postal_code', 'city', 'paid',
                    'created', 'updated']
    list_filter = ['paid', 'created', 'updated']
    inlines = [OrderItemInline]
    readonly_fields = ['created', 'updated']
