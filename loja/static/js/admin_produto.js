document.addEventListener('DOMContentLoaded', function() {
    // Aguarda o DOM do admin do Django carregar
    // O jQuery já vem carregado no admin do Django, então podemos usá-lo
    if (typeof django !== 'undefined' && typeof django.jQuery !== 'undefined') {
        (function($) {
            $(document).ready(function() {
                // Seleciona os campos do formulário
                const precoField = $('#id_preco');
                const percentualField = $('#id_percentual_desconto');
                const promocionalField = $('#id_preco_promocional');

                // Função para calcular e atualizar o preço promocional
                function atualizarPrecoPromocional() {
                    const preco = parseFloat(precoField.val().replace(',', '.'));
                    const percentual = parseFloat(percentualField.val().replace(',', '.'));

                    if (!isNaN(preco) && !isNaN(percentual) && percentual > 0) {
                        const precoPromocional = preco - (preco * (percentual / 100));
                        // Formata para 2 casas decimais e usa vírgula como separador
                        promocionalField.val(precoPromocional.toFixed(2).replace('.', ','));
                    } else {
                        promocionalField.val('');
                    }
                }

                // Função para calcular e atualizar o percentual de desconto
                function atualizarPercentual() {
                    const preco = parseFloat(precoField.val().replace(',', '.'));
                    const promocional = parseFloat(promocionalField.val().replace(',', '.'));

                    if (!isNaN(preco) && !isNaN(promocional) && promocional > 0 && preco > promocional) {
                        const desconto = preco - promocional;
                        const percentual = (desconto / preco) * 100;
                        // Formata para 2 casas decimais e usa vírgula como separador
                        percentualField.val(percentual.toFixed(2).replace('.', ','));
                    } else {
                        percentualField.val('');
                    }
                }

                // Adiciona os listeners para os eventos de input
                percentualField.on('keyup change', function() {
                    // Para evitar loop, removemos o listener do outro campo temporariamente
                    promocionalField.off('keyup change');
                    atualizarPrecoPromocional();
                    // E o adicionamos de volta depois
                    promocionalField.on('keyup change', atualizarPercentual);
                });

                promocionalField.on('keyup change', function() {
                    percentualField.off('keyup change');
                    atualizarPercentual();
                    percentualField.on('keyup change', atualizarPrecoPromocional);
                });

                // Listener no campo de preço base para recalcular tudo se ele mudar
                precoField.on('keyup change', function() {
                    atualizarPrecoPromocional();
                });
            });
        })(django.jQuery);
    }
});