#include <stdio.h>

int main() {
    // Declaração das variáveis financeiras
    float orcamento, custo_efetivo;
    // Declaração das variáveis operacionais
    int qtd_produzidas;
    float horas_utilizadas, meta_produtividade, produtividade;
    // Declaração das variáveis de qualidade
    int qtd_inspecionada, qtd_aprovada;
    float percentual_aprovacao;
    // Variáveis de controle para contar os indicadores atendidos
    int fin_ok, op_ok, qual_ok;
    int indicadores_atingidos = 0;

    printf("=== SISTEMA DE ANALISE DE DESEMPENHO DO PROJETO ===\n\n");

    // 1. ENTRADA DE DADOS - INDICADOR FINANCEIRO
    printf("Orcamento disponivel (R$): ");
    scanf("%f", &orcamento);
    printf("Custo efetivo do projeto (R$): ");
    scanf("%f", &custo_efetivo);

    // 2. ENTRADA DE DADOS - INDICADOR OPERACIONAL
    printf("Quantidade de unidades produzidas: ");
    scanf("%d", &qtd_produzidas);
    printf("Quantidade de horas utilizadas: ");
    scanf("%f", &horas_utilizadas);
    printf("Meta minima de produtividade por hora: ");
    scanf("%f", &meta_produtividade);

    // 3. ENTRADA DE DADOS - INDICADOR DE QUALIDADE
    printf("Quantidade de unidades inspecionadas/testadas: ");
    scanf("%d", &qtd_inspecionada);
    printf("Quantidade de unidades aprovadas: ");
    scanf("%d", &qtd_aprovada);

    // 4. VALIDACOES OBRIGATORIAS
    if (orcamento < 0 || custo_efetivo < 0 || qtd_produzidas < 0 || meta_produtividade < 0 || qtd_aprovada < 0) {
        printf("\nERRO: Os valores informados nao podem ser negativos!\n");
        return 1; 
    }
    
    // Horas e quantidade inspecionada devem ser estritamente maiores que zero
    if (horas_utilizadas <= 0 || qtd_inspecionada <= 0) {
        printf("\nERRO: Horas utilizadas e quantidade inspecionada devem ser maiores que zero!\n");
        return 1;
    }
    
    // Verifica coerencia das quantidades de producao e qualidade
    if (qtd_aprovada > qtd_inspecionada) {
        printf("\nERRO: A quantidade aprovada nao pode ser maior que a inspecionada!\n");
        return 1;
    }
    if (qtd_inspecionada > qtd_produzidas) {
        printf("\nERRO: A quantidade inspecionada nao pode ser maior que a produzida!\n");
        return 1;
    }

    // 5. CALCULOS DOS INDICADORES
    produtividade = (float)qtd_produzidas / horas_utilizadas;
    percentual_aprovacao = ((float)qtd_aprovada / qtd_inspecionada) * 100.0;

    // 6. AVALIACAO INDIVIDUAL COM OPERADOR TERNARIO (?:)

    fin_ok = (custo_efetivo <= orcamento) ? 1 : 0;
    op_ok = (produtividade >= meta_produtividade) ? 1 : 0;
    qual_ok = (percentual_aprovacao >= 90.0) ? 1 : 0;

    // Soma quantos dos 3 indicadores foram atendidos
    indicadores_atingidos = fin_ok + op_ok + qual_ok;

    // 7. RELATORIO FINAL
    printf("\n=== RELATORIO DE DESEMPENHO ===\n");
    
    // Exibicao do resultado financeiro
    printf("Financeiro: %s (Custo: R$ %.2f / Orcamento: R$ %.2f)\n", 
           fin_ok ? "DENTRO DO ORCAMENTO" : "ORCAMENTO EXCEDIDO", custo_efetivo, orcamento);
           
    // Exibicao do resultado operacional
    printf("Operacional: %s (Produtividade: %.2f un/h / Meta: %.2f un/h)\n", 
           op_ok ? "META ATINGIDA" : "META NAO ATINGIDA", produtividade, meta_produtividade);
           
    // Exibicao do resultado de qualidade
    printf("Qualidade: %s (Aprovacao: %.2f%%)\n", 
           qual_ok ? "QUALIDADE APROVADA" : "QUALIDADE ABAIXO DA META", percentual_aprovacao);

    // Desafio adicional: informa a contagem exata de indicadores atendidos
    printf("\nIndicadores atendidos: %d de 3\n", indicadores_atingidos);

    printf("Resultado Geral: ");
    if (indicadores_atingidos == 3) {
        printf("PROJETO APROVADO\n");
    } else if (indicadores_atingidos == 2) {
        printf("PROJETO COM NECESSIDADE DE AJUSTES\n");
    } else {
        printf("PROJETO EM SITUACAO CRITICA\n");
    }

    return 0;
}