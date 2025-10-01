from django.contrib import admin
from .models import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'produto', 'autor', 'data_publicacao', 'aplicar_desconto_ao_produto', 'desconto_percentual_review')
    list_filter = ('data_publicacao', 'autor', 'produto__categoria')
    search_fields = ('titulo', 'conteudo', 'produto__nome')
    prepopulated_fields = {'slug': ('titulo',)}
    autocomplete_fields = ('produto', 'autor')

    fieldsets = (
        ('Informações Principais', {
            'fields': ('produto', 'autor', 'titulo', 'slug', 'conteudo')
        }),
        ('Promoção via Review', {
            'fields': ('desconto_percentual_review', 'aplicar_desconto_ao_produto'),
            'description': "Para criar uma promoção, defina o percentual de desconto e marque a caixa 'Ativar Desconto Agora'. O preço do produto será atualizado quando você salvar."
        }),
    )