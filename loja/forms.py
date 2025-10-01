from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
import re # Adicionado para validação de CPF/telefone
from .models import Order, Produto, UserProfile # Adicionado UserProfile
from django.contrib.auth import get_user_model # Para obter o modelo de usuário

User = get_user_model() # Obtém o modelo de usuário ativo

class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = '__all__'

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'email', 'address', 'postal_code', 'city']

class UserRegistrationForm(UserCreationForm):
    cpf = forms.CharField(label='CPF', max_length=14, help_text='Formato: XXX.XXX.XXX-XX', required=True)
    telefone_celular = forms.CharField(label='Telefone Celular', max_length=15, help_text='Formato: (XX) XXXXX-XXXX', required=True)
    email = forms.EmailField(label='E-mail', required=True) # Tornar o email obrigatório

    class Meta(UserCreationForm.Meta):
        model = User # Usa o modelo User padrão
        fields = UserCreationForm.Meta.fields + ('email', 'cpf', 'telefone_celular',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = '' # Remove o texto de ajuda padrão

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists(): # Verifica no modelo User
            raise ValidationError("Este e-mail já está em uso.")
        return email

    def clean_cpf(self):
        cpf = self.cleaned_data['cpf']
        cpf = re.sub(r'[^0-9]', '', cpf) # Remove caracteres não numéricos

        if len(cpf) != 11:
            raise ValidationError("CPF deve ter 11 dígitos.")
        
        # Validação básica de CPF (apenas formato e dígitos, não o algoritmo completo)
        # Para uma validação completa, considere usar uma biblioteca como 'validate-docbr'
        if not cpf.isdigit():
            raise ValidationError("CPF deve conter apenas números.")
        
        # Verifica se todos os dígitos são iguais (CPFs inválidos comuns)
        if cpf == cpf[0] * 11:
            raise ValidationError("CPF inválido.")

        return cpf

    def clean_telefone_celular(self):
        telefone = self.cleaned_data['telefone_celular']
        telefone = re.sub(r'[^0-9]', '', telefone) # Remove caracteres não numéricos

        # Validação para números de celular brasileiros (10 ou 11 dígitos com DDD)
        if not (len(telefone) == 10 or len(telefone) == 11):
            raise ValidationError("Telefone celular deve ter 10 ou 11 dígitos (incluindo DDD).")
        
        if not telefone.isdigit():
            raise ValidationError("Telefone celular deve conter apenas números.")

        return telefone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'] # Salva o email no modelo User
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                cpf=self.cleaned_data['cpf'],
                telefone_celular=self.cleaned_data['telefone_celular']
            )
        return user