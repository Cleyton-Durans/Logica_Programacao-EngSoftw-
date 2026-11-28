#include <stdio.h>

int main()
{
    // Declaração das variáveis fianceiras %f
    float orcamento, custo_efetivo;
    // Declaração das variáveis operacionais %d
    int qnt_produzidas;
    // Declaração das variáveis fianceiras 
    float horas_utilizadas, metas_produzidas, produtividade ;
    // Declaração das variárveide qualidade %f
    int qtd_especionada, qtd_aprovada;
    // Declaração de indicadores. %d
    int indicador_atingido;
    
    // INDICADORES FINANCEIROS
    printf("SISTEMA DE ANÁLISE DE DESEMPENHO DO PROJETO \n");
    printf("Orçamento disponível R$: ");
    scanf("%f", &orcamento);
    printf("Custo efetivo do projeto R$:");
    scanf("%f", &custo_efetivo);
    
    // INDICADORES DE QUALIDADE
    printf("Quantidade de unidades produzidas: ");
    scanf("%d", &qtd_produzidas);
    printf("Quantidade de horas utilizadas: ");
    scanf("%f", &horas_utilizadas);
    printf("Meta mínima de produtividade por hora: ");
    scanf("%d", metas_produzidas);
    
    // INDICADORES DE QUALIDADE
    printf("Quantidade de unidades ou tarefas inspecionadas/testadas: ");
    scanf("%d", qtd_especionada );
    printf("Quantidade de unidades ou tarefas aprovadas: ");
    scanf("%d", qtd_aprovadas);
    
    //VALIDACAO OBRIGATORIAS
    if( &orcamento < 0 || custo_efetivo < 0 || &horas_utilizadas < 0 || &metas_produzidas < 0 ){
        printf("\n ERRO, Valores mencionados negativos!");
        return 1;
    }
    if ( &qtd_aprovada > &qtd_especionada){
        printf("\n ERRO, Quantidade aprovada maior que especionada!")
        return 1; 
    }
    if     
        
    }   
    
    
    
    
    
    
    
    return 0;
}