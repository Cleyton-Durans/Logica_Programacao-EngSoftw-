#include <stdio.h>
#include <stdlib.h>

#define META_PERCENTUAL 80.0
#define MAX_SPRINTS 50

// Cores ANSI para Terminal (Windows 10/11, Linux e macOS)
#define COR_RESET    "\033[0m"
#define COR_VERDE    "\033[1;32m"
#define COR_VERMELHO "\033[1;31m"
#define COR_CIANO    "\033[1;36m"
#define COR_AMARELO  "\033[1;33m"

typedef struct {
    int numero;
    int planejamento;
    int entregues;
    float percentual;
    int atingiu_meta;
} sprint;

void limpar_tela() {
#ifdef _WIN32
    system("cls");
#else
    system("clear");
#endif
}

void desenhar_barra(float percentual) {
    int blocos = (int)(percentual / 5.0);
    if (blocos > 20) blocos = 20;

    printf("[");
    for (int i = 0; i < 20; i++) {
        if (i < blocos) printf("#");
        else printf("-");
    }
    printf("]");
}

void exibir_totem(sprint lista[], int qtd, int tot_plan, int tot_ent, float media, int na_meta) {
    limpar_tela();
    printf(COR_CIANO);
    printf("==========================================================================\n");
    printf("                  TOTEM DE GESTAO AGIL - MONITOR DE SPRINTS               \n");
    printf("==========================================================================\n");
    printf(COR_RESET);
    printf(" SPRINT | PLAN | ENTR | PROGRESSO VISUAL       |  TAXA   | STATUS\n");
    printf("--------------------------------------------------------------------------\n");

    for (int i = 0; i < qtd; i++) {
        printf("   #%02d  |  %02d  |  %02d  | ",
               lista[i].numero, lista[i].planejamento, lista[i].entregues);

        if (lista[i].atingiu_meta) {
            printf(COR_VERDE);
            desenhar_barra(lista[i].percentual);
            printf(" | %6.2f%% | META ATINGIDA\n", lista[i].percentual);
        } else {
            printf(COR_VERMELHO);
            desenhar_barra(lista[i].percentual);
            printf(" | %6.2f%% | ABAIXO DA META\n", lista[i].percentual);
        }
        printf(COR_RESET);
    }

    printf("==========================================================================\n");
    printf(COR_AMARELO);
    printf(" RESUMO CONSOLIDADO:\n");
    printf(" Total Planejado: %d tarefas  |  Total Entregue: %d tarefas\n", tot_plan, tot_ent);
    printf(" Media Geral: %.2f%%         |  Sprints na Meta (>=%.0f%%): %d de %d\n",
           media, META_PERCENTUAL, na_meta, qtd);
    printf("==========================================================================\n");
    printf(COR_RESET);
}

int ler_inteiro() {
    int valor;
    while (scanf("%d", &valor) != 1) {
        scanf("%*[^\n]"); // descarta entrada nao numerica
        printf("Digite um numero: ");
    }
    return valor;
}

int main() {
    sprint sprints[MAX_SPRINTS];
    int opcao, qtd = 0;
    int tot_plan = 0, tot_ent = 0, na_meta = 0;
    float soma_perc = 0.0;

    printf("=== CONFIGURACAO DO TOTEM DE SPRINTS ===\n");
    printf("1 - Digitar Sprints manualmente\n");
    printf("2 - Carregar de 'data/entregas_sprints.csv'\n");
    printf("Opcao: ");
    if (scanf("%d", &opcao) != 1) opcao = 0;

    FILE *historico = fopen("data/historico_sprints.csv", "a");
    if (historico != NULL) {
        fseek(historico, 0, SEEK_END);
        if (ftell(historico) == 0) {
            fprintf(historico, "Sprint;Planejadas;Entregues;Percentual;Status\n");
        }
    }

    if (opcao == 1) {
        do {
            printf("Quantas sprints deseja exibir no Totem (1 a %d)? ", MAX_SPRINTS);
            qtd = ler_inteiro();
        } while (qtd <= 0 || qtd > MAX_SPRINTS);

        for (int i = 0; i < qtd; i++) {
            sprints[i].numero = i + 1;
            printf("\n--- Sprint %d ---\n", sprints[i].numero);
            do {
                printf("Planejadas: ");
                sprints[i].planejamento = ler_inteiro();
            } while (sprints[i].planejamento <= 0);

            do {
                printf("Entregues: ");
                sprints[i].entregues = ler_inteiro();
            } while (sprints[i].entregues < 0 || sprints[i].entregues > sprints[i].planejamento);
        }
    } else if (opcao == 2) {
        FILE *entrada = fopen("data/entregas_sprints.csv", "r");
        if (entrada == NULL) {
            printf("Erro ao abrir 'data/entregas_sprints.csv'.\n");
            if (historico != NULL) fclose(historico);
            return 1;
        }
        fscanf(entrada, "%*[^\n]"); // ignora a linha de cabecalho

        while (qtd < MAX_SPRINTS &&
               fscanf(entrada, "%d;%d;%d", &sprints[qtd].numero,
                      &sprints[qtd].planejamento, &sprints[qtd].entregues) == 3) {
            if (sprints[qtd].planejamento > 0 && sprints[qtd].entregues >= 0 &&
                sprints[qtd].entregues <= sprints[qtd].planejamento) {
                qtd++;
            }
        }
        fclose(entrada);
    } else {
        printf("Opcao invalida.\n");
        if (historico != NULL) fclose(historico);
        return 1;
    }

    for (int i = 0; i < qtd; i++) {
        sprints[i].percentual = ((float)sprints[i].entregues / sprints[i].planejamento) * 100.0;
        sprints[i].atingiu_meta = (sprints[i].percentual >= META_PERCENTUAL);

        tot_plan += sprints[i].planejamento;
        tot_ent += sprints[i].entregues;
        soma_perc += sprints[i].percentual;
        if (sprints[i].atingiu_meta) na_meta++;

        if (historico != NULL) {
            fprintf(historico, "%d;%d;%d;%.2f;%s\n",
                    sprints[i].numero, sprints[i].planejamento, sprints[i].entregues,
                    sprints[i].percentual,
                    sprints[i].atingiu_meta ? "Meta atingida" : "Abaixo da meta");
        }
    }
    if (historico != NULL) fclose(historico);

    if (qtd > 0) {
        // Gera o arquivo lido pelo Totem Web (painel/index.html)
        FILE *csv = fopen("painel/dados.csv", "w");
        if (csv != NULL) {
            fprintf(csv, "numero;planejadas;entregues;percentual;metaAtingida\n");
            for (int i = 0; i < qtd; i++) {
                fprintf(csv, "%d;%d;%d;%.2f;%s\n",
                        sprints[i].numero, sprints[i].planejamento, sprints[i].entregues,
                        sprints[i].percentual, sprints[i].atingiu_meta ? "true" : "false");
            }
            fclose(csv);
        } else {
            printf("Erro ao gravar 'painel/dados.csv'.\n");
        }

        exibir_totem(sprints, qtd, tot_plan, tot_ent, soma_perc / qtd, na_meta);
        printf("\n[OK] Dados atualizados em 'painel/dados.csv' e 'data/historico_sprints.csv'.\n");
        printf("Pressione ENTER para encerrar...");
        getchar();
        getchar();
    }

    return 0;
}