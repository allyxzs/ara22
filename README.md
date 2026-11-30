<div align="center">
  <img src="assets/logo.svg" width="330" alt="ARA 22 — Clareza financeira" />
  <h1>Seu dinheiro, mais claro.</h1>
  <p>Um CFO pessoal que explica seus gastos em português simples e ajuda você a decidir o próximo passo.</p>
  <p><strong>Python · Streamlit · DuckDB · Plotly</strong></p>
</div>

---

## Visão geral

![Painel de visão geral do ARA 22](screenshots/visao-geral.png)

O ARA 22 organiza a vida financeira sem tentar ser um banco. Ele transforma lançamentos em respostas diretas: para onde o dinheiro foi, quais cobranças se repetem e quanto uma mudança de hábito pode liberar no futuro.

### O simulador em ação

![Demonstração animada do simulador de economia](screenshots/simulador.gif)

## O que dá para fazer

- **Entender o mês:** entradas, despesas, saldo e divisão por categoria em uma visão rápida.
- **Importar um extrato:** envie um CSV com data, descrição, valor e tipo. O app sugere categorias pelo nome do estabelecimento.
- **Encontrar cobranças recorrentes:** veja serviços recorrentes e estimativas mensais e anuais.
- **Simular uma meta:** ajuste quanto quer reduzir e por quantos meses; veja o resultado acumulado, com opção de rendimento estimado.
- **Conversar sobre os números:** pergunte sobre delivery, assinaturas, saldo ou categorias e receba uma resposta demonstrativa em linguagem direta, baseada nos lançamentos carregados.
- **Manter os dados localmente:** o DuckDB armazena a tabela da sessão no arquivo local do projeto.

## Dados de demonstração

A amostra contém três meses de movimentações fictícias em reais, com salário, moradia, mercado, delivery, transporte, saúde e assinaturas. Ela não representa uma pessoa real nem se conecta a bancos. Use **Restaurar demo** na barra lateral para voltar ao exemplo inicial.

## Rodar localmente

Requer Python 3.10 ou mais recente.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

O arquivo `data/demo_transactions.csv` é a base de demonstração. Para gerar uma nova cópia dos lançamentos fictícios:

```bash
python data/make_demo.py
```

## Formato de importação CSV

Colunas obrigatórias: `date`, `description`, `amount`, `type`. `category` é opcional. Use `income` para entradas e `expense` para despesas. O valor deve ser positivo; a direção vem do campo `type`.

## Estrutura

```text
ara-22-cfo-agent/
├── app.py
├── assets/logo.svg
├── data/
│   ├── demo_transactions.csv
│   └── make_demo.py
├── screenshots/
│   ├── simulador.gif
│   └── visao-geral.png
└── requirements.txt
```

## Observação

Este protótipo é educativo. A simulação de rendimento é uma hipótese fixa para demonstração e não é recomendação de investimento. Nenhum dado real é necessário para explorar o painel.
