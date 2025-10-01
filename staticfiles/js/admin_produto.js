// Garante que o script só rode em páginas de produto do admin do Django
if (/^\/admin\/loja\/produto\/\d+\/change\/$/.test(window.location.pathname)) {
    
    // Espera o DOM estar completamente carregado
    window.addEventListener('DOMContentLoaded', () => {

        // Seleciona os campos de input
        const precoInput = document.getElementById('id_preco');
        const percentualInput = document.getElementById('id_percentual_desconto');
        const precoPromocionalInput = document.getElementById('id_preco_promocional');

        if (!precoInput || !percentualInput || !precoPromocionalInput) {
            console.error("Um ou mais campos de preço não foram encontrados.");
            return;
        }

        // Função para calcular o preço promocional a partir do percentual
        const calcularPrecoPromocional = () => {
            const preco = parseFloat(precoInput.value.replace(',', '.'));
            const percentual = parseFloat(percentualInput.value.replace(',', '.'));

            if (!isNaN(preco) && preco > 0 && !isNaN(percentual)) {
                const novoPreco = preco * (1 - (percentual / 100));
                precoPromocionalInput.value = novoPreco.toFixed(2).replace('.', ',');
            }
        };

        // Função para calcular o percentual a partir do preço promocional
        const calcularPercentual = () => {
            const preco = parseFloat(precoInput.value.replace(',', '.'));
            const precoPromocional = parseFloat(precoPromocionalInput.value.replace(',', '.'));

            if (!isNaN(preco) && preco > 0 && !isNaN(precoPromocional)) {
                const percentual = (1 - (precoPromocional / preco)) * 100;
                percentualInput.value = percentual.toFixed(2).replace('.', ',');
            }
        };

        // Adiciona os listeners de evento
        percentualInput.addEventListener('keyup', calcularPrecoPromocional);
        precoPromocionalInput.addEventListener('keyup', calcularPercentual);
        
        // Recalcula se o preço base mudar
        precoInput.addEventListener('keyup', () => {
            // Decide qual campo tem precedência. Vamos dar ao percentual.
            if (percentualInput.value) {
                calcularPrecoPromocional();
            } else if (precoPromocionalInput.value) {
                calcularPercentual();
            }
        });
    });
}
