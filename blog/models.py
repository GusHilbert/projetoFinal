from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from loja.models import Produto

class Post(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='reviews')
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    titulo = models.CharField('Título', max_length=200)
    slug = models.SlugField('Slug', max_length=200, unique=True)
    conteudo = models.TextField('Conteúdo do Review')
    data_publicacao = models.DateTimeField('Data de Publicação', auto_now_add=True)
    
    # Campos para a promoção especial do review
    desconto_percentual_review = models.DecimalField(
        'Desconto Promocional (%)',
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Defina um percentual de desconto para aplicar ao produto através deste review.'
    )
    
    aplicar_desconto_ao_produto = models.BooleanField(
        'Ativar Desconto Agora',
        default=False,
        help_text='Marque esta opção para aplicar o desconto acima ao produto. O preço será atualizado imediatamente.'
    )

    class Meta:
        ordering = ('-data_publicacao',)
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return reverse('blog:post_detail', args=[self.slug])

    def save(self, *args, **kwargs):
        # Lógica para aplicar o desconto ao produto
        if self.aplicar_desconto_ao_produto and self.desconto_percentual_review is not None:
            # Atualiza o campo de desconto do produto com o valor definido no review
            self.produto.percentual_desconto = self.desconto_percentual_review
            
            # Salva o produto. A lógica de cálculo do preço promocional que já existe no modelo Produto será acionada.
            self.produto.save()
            
            # Desmarca a caixa para evitar que a lógica seja executada novamente sem necessidade
            self.aplicar_desconto_ao_produto = False
            
        super().save(*args, **kwargs)