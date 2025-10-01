from django import template

register = template.Library()

@register.filter
def calc_discount_percent(original_price, sale_price):
    """Calcula a porcentagem de desconto entre o preço original e o preço promocional"""
    if original_price == 0:
        return 0
    discount = ((original_price - sale_price) / original_price) * 100
    return int(discount)

@register.filter(name='brl_format')
def brl_format(value):
    """
    Formata um valor numérico como moeda brasileira (BRL).
    Ex: 1234.56 -> R$ 1.234,56
    """
    try:
        value = float(value)
        # Formata com separador de milhar e duas casas decimais, depois inverte os separadores
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return value
