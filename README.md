# Projeto de Lógica Aplicada – Questões 1 e 2

Aluno: Davi Ferreira de Moura
Disciplina: Lógica aplicada a computação
Professor: Evandro


## Sobre o projeto

Este repositório contém os programas desenvolvidos para as Questões 1 e 2 da atividade de Lógica Aplicada, utilizando a linguagem Python. O projeto tem como objetivo aplicar conceitos de lógica proposicional por meio de implementações computacionais, permitindo trabalhar com fórmulas lógicas, argumentos, regras de inferência e verificação de validade.

---

## Questão 1 – Ferramentas de lógica proposicional

A primeira questão consiste no desenvolvimento de ferramentas computacionais voltadas ao processamento e à análise de expressões da lógica proposicional.

O programa contempla funcionalidades relacionadas à manipulação de fórmulas proposicionais e à análise lógica, utilizando recursos implementados em Python.

### Funcionalidades

- Processamento de expressões da lógica proposicional.
- Manipulação e análise de fórmulas lógicas.
- Verificação e análise lógica por meio das funcionalidades implementadas no programa.

### Arquivo

- `questao1.py` – Implementação das funcionalidades desenvolvidas para a Questão 1.

---

## Questão 2 – Formalização de argumentos e verificação de validade

A segunda questão consiste no desenvolvimento de um programa para auxiliar na formalização de argumentos em linguagem natural para a lógica proposicional e na análise de sua validade.

O programa permite cadastrar argumentos, definir proposições atômicas, inserir premissas e conclusões formalizadas e realizar verificações utilizando regras de inferência e critérios de consequência lógica.

### (i) Formalização de argumentos

O programa permite cadastrar um argumento apresentado em linguagem natural, definir o significado das proposições atômicas utilizadas e inserir suas premissas e conclusão na forma de fórmulas proposicionais.

A formalização é realizada de maneira assistida, por meio do mapeamento das proposições e da inserção das fórmulas pelo usuário.

### (ii) Verificação por dedução natural

O programa implementa uma busca por derivações utilizando seis regras de inferência:

- **Modus Ponens (MP)**
- **Modus Tollens (MT)**
- **Silogismo Hipotético (SH)**
- **Silogismo Disjuntivo (SD)**
- **Introdução da Conjunção (&I)**
- **Eliminação da Conjunção (&E)**

A partir das premissas cadastradas, o programa tenta derivar a conclusão utilizando as regras implementadas, apresentando as justificativas das fórmulas derivadas quando a conclusão é alcançada.

A busca possui limitações e não garante encontrar todas as derivações possíveis.

### (iii) Verificação de consequência lógica

O programa verifica a validade de argumentos por meio de critérios semânticos de consequência lógica, utilizando valorações das proposições.

São analisados:

- **Critério de consequência lógica e ausência de contraexemplos:** verifica se existe uma valoração que torne todas as premissas verdadeiras e a conclusão falsa.
- **Condicional associada e insatisfatibilidade:** verifica a tautologicidade da condicional associada às premissas e à conclusão, além da insatisfatibilidade do conjunto de premissas acrescido da negação da conclusão.

### Outras funcionalidades

- Cadastro e exibição de argumentos.
- Análise sintática das fórmulas proposicionais.
- Utilização de conectivos lógicos.
- Menu interativo para utilização do programa.

### Arquivo

- `questao2.py` – Implementação das funcionalidades desenvolvidas para a Questão 2.

---

## Como executar os programas

Os programas foram desenvolvidos em Python 3.

### Requisitos

- Python 3 instalado no computador.

### Execução da Questão 1

No terminal, na pasta onde o arquivo está localizado, execute:

```bash
python questao1.py
```

### Execução da Questão 2

No terminal, na pasta onde o arquivo está localizado, execute:

```bash
python questao2.py
```

Caso o comando `python` não funcione no Windows, pode-se utilizar:

```bash
py questao2.py
```

O programa da Questão 2 apresenta um menu interativo para cadastro e análise dos argumentos.

---

## Documentação

O repositório também contém o relatório de documentação das interações entre o aluno e o LLM durante o desenvolvimento das soluções, registrando a utilização da ferramenta como apoio à elaboração, revisão, correção e análise dos códigos.

---

## Tecnologias utilizadas

- **Python 3**
- **GitHub** – Armazenamento e organização dos códigos e da documentação do projeto.
- **LLM (Large Language Model)** – Utilizado como ferramenta de apoio ao desenvolvimento, revisão, explicação e análise das implementações.

---

## Autoria e desenvolvimento

Os programas foram desenvolvidos no contexto da atividade de Lógica Aplicada, com participação do aluno no processo de elaboração, análise, revisão e utilização das soluções, utilizando o LLM como ferramenta de apoio.

