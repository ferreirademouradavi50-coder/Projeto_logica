#!/usr/bin/env python3
"""Sistema de Lógica Proposicional - Questão 2 (AB2)."""

from dataclasses import dataclass
import re


# ==========================================================
# ESTRUTURA DO ARGUMENTO
# ==========================================================

@dataclass
class Argumento:
    texto_natural: str
    proposicoes: dict[str, str]
    premissas: list[str]
    conclusao: str


# ==========================================================
# PARSER DE FÓRMULAS PROPOSICIONAIS
# ==========================================================

def tokenizar(formula: str) -> list[str]:
    limpa = formula.replace(" ", "")
    tokens = re.findall(r"<->|->|[()~&|]|[A-Z]", limpa)

    if "".join(tokens) != limpa:
        raise ValueError("Fórmula possui símbolos inválidos.")

    return tokens


class Parser:
    def __init__(self, formula: str):
        self.tokens = tokenizar(formula)
        self.pos = 0

    def atual(self) -> str | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consumir(self, token: str | None = None) -> str | None:
        atual = self.atual()

        if token is not None and atual != token:
            raise ValueError(f"Esperado '{token}', encontrado '{atual}'.")

        self.pos += 1
        return atual

    def parse(self):
        if not self.tokens:
            raise ValueError("Fórmula vazia.")
        resultado = self.bicondicional()

        if self.atual() is not None:
            raise ValueError("Fórmula mal formada.")

        return resultado

    def bicondicional(self):
        esquerda = self.implicacao()

        while self.atual() == "<->":
            self.consumir("<->")
            direita = self.implicacao()
            esquerda = ("bicond", esquerda, direita)

        return esquerda

    def implicacao(self):
        esquerda = self.disjuncao()

        if self.atual() == "->":
            self.consumir("->")
            direita = self.implicacao()
            return ("imp", esquerda, direita)

        return esquerda

    def disjuncao(self):
        esquerda = self.conjuncao()

        while self.atual() == "|":
            self.consumir("|")
            direita = self.conjuncao()
            esquerda = ("or", esquerda, direita)

        return esquerda

    def conjuncao(self):
        esquerda = self.negacao()

        while self.atual() == "&":
            self.consumir("&")
            direita = self.negacao()
            esquerda = ("and", esquerda, direita)

        return esquerda

    def negacao(self):
        if self.atual() == "~":
            self.consumir("~")
            return ("not", self.negacao())

        if self.atual() == "(":
            self.consumir("(")
            resultado = self.bicondicional()
            self.consumir(")")
            return resultado

        token = self.atual()

        if token is None or not re.fullmatch(r"[A-Z]", token):
            raise ValueError("Proposição inválida.")

        self.consumir()
        return ("var", token)


def analisar_formula(formula: str):
    return Parser(formula).parse()


def mostrar_formula(expr) -> str:
    tipo = expr[0]

    if tipo == "var":
        return expr[1]

    if tipo == "not":
        inner = mostrar_formula(expr[1])
        if expr[1][0] in ("var", "not"):
            return f"~{inner}"
        return f"~({inner})"

    if tipo == "and":
        return f"({mostrar_formula(expr[1])} & {mostrar_formula(expr[2])})"

    if tipo == "or":
        return f"({mostrar_formula(expr[1])} | {mostrar_formula(expr[2])})"

    if tipo == "imp":
        return f"({mostrar_formula(expr[1])} -> {mostrar_formula(expr[2])})"

    if tipo == "bicond":
        return f"({mostrar_formula(expr[1])} <-> {mostrar_formula(expr[2])})"

    raise ValueError(f"Tipo de expressão desconhecido: {tipo}")


def extrair_variaveis(expr) -> set[str]:
    tipo = expr[0]
    if tipo == "var":
        return {expr[1]}
    if tipo == "not":
        return extrair_variaveis(expr[1])
    return extrair_variaveis(expr[1]) | extrair_variaveis(expr[2])


# ==========================================================
# (i) TRADUÇÃO DE LINGUAGEM NATURAL E CADASTRO DO ARGUMENTO
# ==========================================================

def cadastrar_argumento() -> Argumento:
    proposicoes: dict[str, str] = {}
    premissas: list[str] = []

    print("\n===== (i) TRADUÇÃO DE ARGUMENTO PARA LÓGICA PROPOSICIONAL =====")
    texto_natural = input("Cole ou descreva o argumento em linguagem natural:\n> ").strip()

    print("\n--- Mapeamento das proposições atômicas ---")
    while True:
        entrada_qtd = input("Quantas proposições atômicas deseja mapear? ").strip()
        if entrada_qtd.isdigit() and int(entrada_qtd) >= 0:
            quantidade = int(entrada_qtd)
            break
        print("Digite um número inteiro válido.")

    for i in range(quantidade):
        letra = input(f"Letra da proposição {i + 1} (A-Z): ").strip().upper()
        if not re.fullmatch(r"[A-Z]", letra):
            raise ValueError("A letra da proposição deve ser uma única letra de A a Z.")
        significado = input(f"Significado em linguagem natural para {letra}: ").strip()
        proposicoes[letra] = significado

    print("\n--- Formalização das premissas ---")
    while True:
        entrada_premissas = input("Quantas premissas existem? ").strip()
        if entrada_premissas.isdigit() and int(entrada_premissas) >= 0:
            quantidade_premissas = int(entrada_premissas)
            break
        print("Digite um número inteiro válido.")

    for i in range(quantidade_premissas):
        premissa = input(f"Premissa {i + 1} (ex.: P -> Q): ").strip()
        analisar_formula(premissa)
        premissas.append(premissa)

    conclusao = input("Conclusão (ex.: Q): ").strip()
    analisar_formula(conclusao)

    return Argumento(texto_natural, proposicoes, premissas, conclusao)


def exibir_argumento(argumento: Argumento) -> None:
    print("\n===== ARGUMENTO FORMALIZADO =====")
    if argumento.texto_natural:
        print(f"Texto original: {argumento.texto_natural}")

    print("\nDicionário proposicional:")
    for letra, significado in argumento.proposicoes.items():
        print(f"  {letra} = {significado}")

    print("\nPremissas formalizadas:")
    for i, premissa in enumerate(argumento.premissas, start=1):
        print(f"  P{i}: {premissa}")

    print(f"Conclusão formalizada: {argumento.conclusao}")


# ==========================================================
# (ii) DEDUÇÃO NATURAL - 6 REGRAS DE INFERÊNCIA
# ==========================================================

def deducao_natural(argumento: Argumento) -> bool:
    """
    Regras implementadas:
      - MP: P -> Q, P  |- Q
      - MT: P -> Q, ~Q |- ~P
      - SH: P -> Q, Q -> R |- P -> R
      - SD: P | Q, ~P |- Q  (e P | Q, ~Q |- P)
      - &I: P, Q |- P & Q
      - &E: P & Q |- P (e Q)
    """
    formulas: dict[str, tuple] = {}
    justificativas: dict[str, str] = {}
    fila: list[str] = []

    def adicionar(expr, justificativa: str) -> bool:
        texto = mostrar_formula(expr)
        if texto not in formulas:
            formulas[texto] = expr
            justificativas[texto] = justificativa
            fila.append(texto)
            return True
        return False

    for i, premissa in enumerate(argumento.premissas, start=1):
        adicionar(analisar_formula(premissa), f"Premissa {i}")

    alvo_texto = mostrar_formula(analisar_formula(argumento.conclusao))
    limite = 500

    while fila and len(formulas) < limite:
        if alvo_texto in formulas:
            break

        atual_texto = fila.pop(0)
        expr = formulas[atual_texto]

        # Eliminação da conjunção (&E)
        if expr[0] == "and":
            adicionar(expr[1], f"&E ({atual_texto})")
            adicionar(expr[2], f"&E ({atual_texto})")

        existentes = list(formulas.values())

        for outra in existentes:
            outra_texto = mostrar_formula(outra)

            # Modus Ponens (MP)
            if outra[0] == "imp" and outra[1] == expr:
                adicionar(outra[2], f"MP ({outra_texto}, {atual_texto})")
            if expr[0] == "imp" and outra == expr[1]:
                adicionar(expr[2], f"MP ({atual_texto}, {outra_texto})")

            # Modus Tollens (MT)
            if outra[0] == "imp" and expr == ("not", outra[2]):
                adicionar(("not", outra[1]), f"MT ({outra_texto}, {atual_texto})")
            if expr[0] == "imp" and outra == ("not", expr[2]):
                adicionar(("not", expr[1]), f"MT ({atual_texto}, {outra_texto})")

            # Silogismo Hipotético (SH)
            if expr[0] == "imp" and outra[0] == "imp":
                if expr[2] == outra[1]:
                    adicionar(("imp", expr[1], outra[2]), f"SH ({atual_texto}, {outra_texto})")
                if outra[2] == expr[1]:
                    adicionar(("imp", outra[1], expr[2]), f"SH ({outra_texto}, {atual_texto})")

            # Silogismo Disjuntivo (SD)
            if expr[0] == "or":
                if outra == ("not", expr[1]):
                    adicionar(expr[2], f"SD ({atual_texto}, {outra_texto})")
                if outra == ("not", expr[2]):
                    adicionar(expr[1], f"SD ({atual_texto}, {outra_texto})")
            if outra[0] == "or":
                if expr == ("not", outra[1]):
                    adicionar(outra[2], f"SD ({outra_texto}, {atual_texto})")
                if expr == ("not", outra[2]):
                    adicionar(outra[1], f"SD ({outra_texto}, {atual_texto})")

        # Introdução da conjunção (&I) apenas quando ajuda a compor o alvo ou premissas
        for outra in existentes:
            conj_esq = ("and", expr, outra)
            conj_dir = ("and", outra, expr)
            if mostrar_formula(conj_esq) == alvo_texto or any(
                mostrar_formula(conj_esq) == mostrar_formula(analisar_formula(p))
                for p in argumento.premissas
            ):
                adicionar(conj_esq, f"&I ({atual_texto}, {mostrar_formula(outra)})")
            elif mostrar_formula(conj_dir) == alvo_texto:
                adicionar(conj_dir, f"&I ({mostrar_formula(outra)}, {atual_texto})")

    print("\n===== (ii) RESULTADO DA DEDUÇÃO NATURAL =====")

    if alvo_texto in formulas:
        print(f"Conclusão derivada: {argumento.conclusao} (forma canônica: {alvo_texto})")
        print("Argumento VÁLIDO pela derivação com as 6 regras de inferência.")

        print("\n===== DERIVAÇÃO =====")
        for i, formula_txt in enumerate(formulas, start=1):
            print(f"{i}. {formula_txt}  [{justificativas[formula_txt]}]")
            if formula_txt == alvo_texto:
                break

        return True

    print("A conclusão não foi derivada diretamente pela busca automática com as 6 regras.")
    print("Nota: a ausência de prova automática aqui não atesta isoladamente invalidade semântica.")
    return False


# ==========================================================
# (iii) CONSEQUÊNCIA LÓGICA - DOIS TEOREMAS / RESULTADOS
# ==========================================================

def avaliar(expr, valores: dict[str, bool]) -> bool:
    tipo = expr[0]

    if tipo == "var":
        return valores[expr[1]]
    if tipo == "not":
        return not avaliar(expr[1], valores)
    if tipo == "and":
        return avaliar(expr[1], valores) and avaliar(expr[2], valores)
    if tipo == "or":
        return avaliar(expr[1], valores) or avaliar(expr[2], valores)
    if tipo == "imp":
        return (not avaliar(expr[1], valores)) or avaliar(expr[2], valores)
    if tipo == "bicond":
        return avaliar(expr[1], valores) == avaliar(expr[2], valores)

    raise ValueError(f"Tipo de expressão desconhecido: {tipo}")


def conjuncao_premissas(formulas_premissas: list):
    if not formulas_premissas:
        return None
    atual = formulas_premissas[0]
    for f in formulas_premissas[1:]:
        atual = ("and", atual, f)
    return atual


def verificar_consequencia_teoremas(argumento: Argumento) -> bool:
    formulas_premissas = [analisar_formula(p) for p in argumento.premissas]
    conclusao = analisar_formula(argumento.conclusao)

    vars_usadas = set(argumento.proposicoes.keys())
    for f in formulas_premissas:
        vars_usadas |= extrair_variaveis(f)
    vars_usadas |= extrair_variaveis(conclusao)

    letras = sorted(vars_usadas)

    print("\n===== (iii) VERIFICAÇÃO DE CONSEQUÊNCIA LÓGICA (2 TEOREMAS) =====")

    contraexemplos: list[dict[str, bool]] = []
    linhas_implicacao_falsa: list[dict[str, bool]] = []
    linhas_com_neg_conclusao_sat: list[dict[str, bool]] = []

    conj_p = conjuncao_premissas(formulas_premissas)
    condicional_global = conclusao if conj_p is None else ("imp", conj_p, conclusao)
    neg_conclusao = ("not", conclusao)

    for numero in range(2 ** len(letras)):
        valores = {
            letra: bool((numero >> i) & 1)
            for i, letra in enumerate(letras)
        }

        premissas_ok = all(avaliar(f, valores) for f in formulas_premissas)
        conclusao_ok = avaliar(conclusao, valores)

        # Resultado/Teorema 1: Definição de consequência lógica (ausência de contraexemplo)
        if premissas_ok and not conclusao_ok:
            contraexemplos.append(valores)

        # Resultado/Teorema 2a: Validade via tautologia da condicional (P1 & ... & Pn) -> C
        if not avaliar(condicional_global, valores):
            linhas_implicacao_falsa.append(valores)

        # Resultado/Teorema 2b: Redução a insatisfatibilidade de Gamma U {~C}
        if premissas_ok and avaliar(neg_conclusao, valores):
            linhas_com_neg_conclusao_sat.append(valores)

    valido_t1 = len(contraexemplos) == 0
    valido_t2 = (len(linhas_implicacao_falsa) == 0) and (len(linhas_com_neg_conclusao_sat) == 0)

    print("\n[Teorema/Critério 1 - Consequência Lógica / Ausência de Contraexemplo]")
    print("  Enunciado: Gamma |= C sse não há valoração que torne todas as premissas V e C falsa.")
    print(f"  Resultado: {'VÁLIDO' if valido_t1 else 'INVÁLIDO'}")

    print("\n[Teorema/Critério 2 - Condicional Associada Tautológica e Redução a Insatisfatibilidade]")
    print("  Enunciado: Gamma |= C sse (P1 & ... & Pn) -> C é tautologia e Gamma U {~C} é insatisfatível.")
    print(f"  (P1 & ... & Pn) -> C é tautologia: {'SIM' if not linhas_implicacao_falsa else 'NÃO'}")
    print(f"  Gamma U {{~C}} é insatisfatível: {'SIM' if not linhas_com_neg_conclusao_sat else 'NÃO'}")
    print(f"  Resultado: {'VÁLIDO' if valido_t2 else 'INVÁLIDO'}")

    if contraexemplos:
        print("\nContraexemplos encontrados (premissas V e conclusão F):")
        for cx in contraexemplos:
            print(" ", cx)

    return valido_t1 and valido_t2


# ==========================================================
# MENU PRINCIPAL
# ==========================================================

def menu() -> None:
    argumento: Argumento | None = None

    while True:
        print("\n========== PROJETO DE LÓGICA - QUESTÃO 2 ==========")
        print("1 - (i) Traduzir / cadastrar argumento")
        print("2 - (ii) Verificar validade por dedução natural (6 regras)")
        print("3 - (iii) Verificar consequência lógica (2 teoremas)")
        print("4 - Exibir argumento formalizado")
        print("0 - Sair")

        opcao = input("Escolha: ").strip()

        if opcao == "1":
            try:
                argumento = cadastrar_argumento()
                exibir_argumento(argumento)
            except (ValueError, IndexError) as exc:
                print(f"Erro: {exc}")

        elif opcao == "2":
            if argumento is None:
                print("Cadastre um argumento primeiro (opção 1).")
            else:
                deducao_natural(argumento)

        elif opcao == "3":
            if argumento is None:
                print("Cadastre um argumento primeiro (opção 1).")
            else:
                verificar_consequencia_teoremas(argumento)

        elif opcao == "4":
            if argumento is None:
                print("Cadastre um argumento primeiro (opção 1).")
            else:
                exibir_argumento(argumento)

        elif opcao == "0":
            print("Encerrando.")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()