# Totem de Entregas Ágeis

Programa em C que calcula o percentual de entregas por sprint e um painel web que exibe os resultados.

## 1. Gerar os dados (C)

Rode **a partir da pasta raiz do projeto** (os caminhos `data/` e `painel/` são relativos):

```bash
gcc -Wall -o totem src/main.c
./totem          # no Windows: totem.exe
```

- Opção 1: digitar as sprints manualmente.
- Opção 2: ler `data/entregas_sprints.csv` (`Sprint;Planejadas;Entregues`).

O programa grava `painel/dados.csv` (lido pelo painel) e acrescenta o histórico em `data/historico_sprints.csv`.

## 2. Abrir o painel (web)

O painel usa `fetch`, então **não funciona abrindo o `index.html` direto (file://)**. Suba um servidor na pasta `painel`:

```bash
cd painel
python -m http.server 8000
```

Acesse http://localhost:8000. O painel recarrega `dados.csv` a cada 30 segundos.

Formato esperado de `painel/dados.csv`:

```
numero;planejadas;entregues;percentual;metaAtingida
1;10;9;90.00;true
```
