#!/usr/bin/env python3
"""Sistema de Logica Proposicional: equivalencia, FNC/FND e SAT (DPLL).
Operadores: ~ negacao, & conjuncao, | disjuncao, -> implicacao, <-> bicondicional.
Constantes: V/TRUE e F/FALSE.
"""
import itertools
import re

TOKEN_RE = re.compile(r"\s*(<->|->|[()~&|]|[A-Za-z][A-Za-z0-9_]*)")

class ParseError(Exception):
    """Formula proposicional mal formada."""

class Parser:
    def __init__(self, text):
        self.tokens, pos = [], 0
        while pos < len(text):
            # Permite whitespace final sem exigir token depois dele.
            if text[pos:].strip() == "":
                pos = len(text); break
            m = TOKEN_RE.match(text, pos)
            if not m:
                raise ParseError(f"Token invalido perto de: {text[pos:pos+12]!r}")
            self.tokens.append(m.group(1)); pos = m.end()
        self.i = 0

    def peek(self): return self.tokens[self.i] if self.i < len(self.tokens) else None
    def take(self, expected=None):
        t = self.peek()
        if t is None: raise ParseError("Formula incompleta.")
        if expected is not None and t != expected: raise ParseError(f"Esperava {expected!r}, encontrei {t!r}.")
        self.i += 1; return t
    def parse(self):
        if not self.tokens: raise ParseError("Formula vazia.")
        n = self.biconditional()
        if self.peek() is not None: raise ParseError(f"Token inesperado: {self.peek()!r}.")
        return n
    def biconditional(self):
        n = self.implication()
        while self.peek() == "<->": self.take(); n = ("<->", n, self.implication())
        return n
    def implication(self):
        n = self.disjunction()
        if self.peek() == "->": self.take(); n = ("->", n, self.implication()) # associativa a direita
        return n
    def disjunction(self):
        n = self.conjunction()
        while self.peek() == "|": self.take(); n = ("|", n, self.conjunction())
        return n
    def conjunction(self):
        n = self.unary()
        while self.peek() == "&": self.take(); n = ("&", n, self.unary())
        return n
    def unary(self):
        if self.peek() == "~": self.take(); return ("~", self.unary())
        if self.peek() == "(": self.take(); n = self.biconditional(); self.take(")"); return n
        t = self.peek()
        if t is None or t in ("&", "|", "->", "<->", ")"):
            raise ParseError("Esperava proposicao ou parenteses.")
        self.take(); u = t.upper()
        if u in ("T", "TRUE", "V"): return ("const", True)
        if u in ("F", "FALSE"): return ("const", False)
        return ("var", t)

def parse_formula(s): return Parser(s).parse()

def variables_of(n):
    if n[0] == "var": return {n[1]}
    if n[0] == "const": return set()
    if n[0] == "~": return variables_of(n[1])
    return variables_of(n[1]) | variables_of(n[2])

def evaluate(n, a):
    op=n[0]
    if op=="var": return a[n[1]]
    if op=="const": return bool(n[1])
    if op=="~": return not evaluate(n[1],a)
    x,y=evaluate(n[1],a),evaluate(n[2],a)
    return {"&":lambda:x and y,"|":lambda:x or y,"->":lambda:(not x) or y,"<->":lambda:x==y}[op]()

def format_formula(n):
    op=n[0]
    if op=="var": return n[1]
    if op=="const": return "V" if n[1] else "F"
    if op=="~":
        s=format_formula(n[1]); return "~"+s if n[1][0] in ("var","const","~") else "~("+s+")"
    return f"({format_formula(n[1])} {op} {format_formula(n[2])})"

def flatten(n, op): return flatten(n[1],op)+flatten(n[2],op) if n[0]==op else [n]
def build_chain(op, items):
    if not items: return ("const", op=="&")
    n=items[0]
    for x in items[1:]: n=(op,n,x)
    return n

def eliminate_connectives(n):
    op=n[0]
    if op in ("var","const"): return n
    if op=="~": return ("~",eliminate_connectives(n[1]))
    a,b=eliminate_connectives(n[1]),eliminate_connectives(n[2])
    if op=="->": return ("|",("~",a),b)
    if op=="<->": return ("&",("|",("~",a),b),("|",("~",b),a))
    return (op,a,b)

def to_nnf(n, neg=False):
    op=n[0]
    if op=="const": return ("const",not n[1] if neg else n[1])
    if op=="var": return ("~",n) if neg else n
    if op=="~": return to_nnf(n[1],not neg)
    if op in ("&","|"):
        newop=("|" if op=="&" else "&") if neg else op
        return (newop,to_nnf(n[1],neg),to_nnf(n[2],neg))
    raise ValueError("Operador nao eliminado antes da FNN.")

def distribute(n, target):
    outer,inner=("|","&") if target=="cnf" else ("&","|") if target=="dnf" else (None,None)
    if outer is None: raise ValueError("Alvo deve ser cnf ou dnf.")
    if n[0] in ("var","const","~"): return n
    a,b=distribute(n[1],target),distribute(n[2],target)
    if n[0]==inner: return (inner,a,b)
    if n[0]==outer:
        if a[0]==inner: return (inner,distribute((outer,a[1],b),target),distribute((outer,a[2],b),target))
        if b[0]==inner: return (inner,distribute((outer,a,b[1]),target),distribute((outer,a,b[2]),target))
    return (n[0],a,b)

def complement(n): return n[1] if n[0]=="~" else ("~",n)
def simplify(n):
    op=n[0]
    if op in ("var","const"): return n
    if op=="~":
        x=simplify(n[1]); return ("const",not x[1]) if x[0]=="const" else ("~",x)
    a,b=simplify(n[1]),simplify(n[2])
    if op not in ("&","|"): return (op,a,b)
    items=[]
    for p in flatten((op,a,b),op):
        if p[0]=="const":
            if (op=="&" and not p[1]) or (op=="|" and p[1]): return p
            continue
        if p not in items: items.append(p)
    if any(complement(x) in items for x in items): return ("const",op=="|")
    if not items: return ("const",op=="&")
    return build_chain(op,sorted(items,key=format_formula))

def to_normal_form(n,kind):
    steps=[]; x=eliminate_connectives(n); steps.append(("Eliminacao de -> e <->",format_formula(x)))
    x=to_nnf(x); steps.append(("Negacoes ate os literais (De Morgan / dupla negacao)",format_formula(x)))
    x=distribute(x,kind); steps.append(("Distribuicao",format_formula(x)))
    x=simplify(x); steps.append(("Simplificacao",format_formula(x)))
    return x,steps

def truth_table(n):
    names=sorted(variables_of(n)); rows=[]
    for vals in itertools.product((False,True),repeat=len(names)):
        a=dict(zip(names,vals)); rows.append((a,evaluate(n,a)))
    return names,rows

def truth_equivalent(a,b):
    names=sorted(variables_of(a)|variables_of(b))
    for vals in itertools.product((False,True),repeat=len(names)):
        ass=dict(zip(names,vals))
        if evaluate(a,ass)!=evaluate(b,ass): return False,ass
    return True,None

def canonical_cnf(n, variable_set=None):
    names=sorted(variable_set if variable_set is not None else variables_of(n))
    if not names: return ("const",evaluate(n,{}))
    clauses=[]
    for vals in itertools.product((False,True),repeat=len(names)):
        ass=dict(zip(names,vals))
        if not evaluate(n,ass):
            # Para falsificar a clausula: variavel F => literal positivo; V => literal negado.
            lits=[("~",("var",v)) if ass[v] else ("var",v) for v in names]
            clauses.append(build_chain("|",lits))
    return ("const",True) if not clauses else simplify(build_chain("&",clauses))

# DPLL trabalha com clausulas/listas de literais. Literal: (nome, polaridade); polaridade True = positivo.
def cnf_clauses(n):
    cnf,_=to_normal_form(n,"cnf")
    if cnf[0]=="const": return [] if cnf[1] else [[]]
    raw=flatten(cnf,"&"); clauses=[]
    for c in raw:
        lits=[]
        for l in flatten(c,"|"):
            if l[0]=="const": return [] if l[1] else [[]]
            if l[0]=="var": lits.append((l[1],True))
            elif l[0]=="~" and l[1][0]=="var": lits.append((l[1][1],False))
            else: raise ValueError("Literal invalido na CNF.")
        # tautologia de clausula, duplicatas removidas
        if any((v,not p) in lits for v,p in lits): continue
        lits=list(dict.fromkeys(lits)); clauses.append(lits)
    return clauses

def dpll(n, initial_assignment=None):
    names=sorted(variables_of(n)); initial=dict(initial_assignment or {})
    if any(v not in names for v in initial): raise ValueError("Atribuicao inicial contem variavel desconhecida.")
    if any(type(val) is not bool for val in initial.values()): raise ValueError("Atribuicoes devem ser booleanas.")
    clauses=cnf_clauses(n)
    def solve(cs,ass):
        while True:
            reduced=[]
            for clause in cs:
                if any(ass.get(v)==p for v,p in clause): continue
                residual=[lit for lit in clause if lit[0] not in ass]
                if not residual: return None
                reduced.append(residual)
            if not reduced: return ass
            units=[c[0] for c in reduced if len(c)==1]
            if units:
                for v,p in units:
                    if v in ass and ass[v]!=p: return None
                    ass[v]=p
                continue
            polarities={}
            for c in reduced:
                for v,p in c: polarities.setdefault(v,set()).add(p)
            pure=next(((v,next(iter(ps))) for v,ps in polarities.items() if len(ps)==1),None)
            if pure:
                v,p=pure; ass[v]=p; continue
            v=next(v for v in names if v not in ass)
            for p in (True,False):
                candidate=dict(ass); candidate[v]=p; result=solve(reduced,candidate)
                if result is not None: return result
            return None
    model=solve(clauses,initial)
    if model is not None:
        # Completa variaveis que nao precisaram ser decididas.
        for v in names: model.setdefault(v,False)
    return model is not None, model

def print_truth_table(n):
    names,rows=truth_table(n)
    if not names: print("Resultado:","V" if rows[0][1] else "F"); return
    print(" | ".join(names+["Resultado"])); print("-"*(len(names)*4+12))
    for ass,val in rows: print(" | ".join("V" if ass[v] else "F" for v in names)+" | "+("V" if val else "F"))

def equivalence_menu():
    a=parse_formula(input("Primeira formula: ")); b=parse_formula(input("Segunda formula: "))
    ca,sa=to_normal_form(a,"cnf"); cb,sb=to_normal_form(b,"cnf")
    print("\n--- Metodo algebrico: reducao para FNC ---")
    print("As transformacoes abaixo aplicam equivalencias logicas (eliminacao de implicacao/bicondicional, De Morgan, dupla negacao, distribuicao e simplificacao).")
    for label,steps,result in (("Formula 1",sa,ca),("Formula 2",sb,cb)):
        print("\n"+label+":")
        for i,(name,value) in enumerate(steps,1): print(f"  {i}. {name}: {value}")
        print("  FNC obtida:",format_formula(result))
    # A igualdade entre as FNC obtidas e testada semanticamente, sem depender
    # de igualdade textual ou ordenacao sintatica dos termos.
    algebraic_equal,_=truth_equivalent(ca,cb)
    print("\n--- Comparacao das FNC obtidas ---")
    print("FNC 1:",format_formula(ca)); print("FNC 2:",format_formula(cb))
    print("Equivalentes pelo metodo de reducao a FNC:","SIM" if algebraic_equal else "NAO")
    eq,ce=truth_equivalent(a,b)
    print("\n--- Verificacao por tabela-verdade ---")
    print("Equivalentes:","SIM" if eq else "NAO")
    if ce: print("Contraexemplo:",", ".join(f"{v}={'V' if x else 'F'}" for v,x in ce.items()))
    print("\nTabela formula 1:"); print_truth_table(a); print("\nTabela formula 2:"); print_truth_table(b)

def normal_form_menu(kind):
    n=parse_formula(input("Formula: ")); result,steps=to_normal_form(n,kind)
    print("\nEtapas:")
    for i,(name,value) in enumerate(steps,1): print(f"{i}. {name}: {value}")
    print("\nResultado:",format_formula(result))

def sat_menu():
    n=parse_formula(input("Formula (sera convertida para FNC): ")); sat,model=dpll(n)
    print("SAT:","satisfativel" if sat else "insatisfativel")
    if sat: print("Modelo:",", ".join(f"{v}={'V' if x else 'F'}" for v,x in model.items()) or "(sem variaveis)")

def main():
    while True:
        print("\n=== SISTEMA DE LOGICA PROPOSICIONAL - V2.3 ===\n1 - Equivalencia (transformacoes para FNC e tabela-verdade)\n2 - Gerar FNC\n3 - Gerar FND\n4 - SAT Solver (DPLL)\n0 - Sair")
        choice=input("Opcao: ").strip()
        try:
            if choice=="1": equivalence_menu()
            elif choice=="2": normal_form_menu("cnf")
            elif choice=="3": normal_form_menu("dnf")
            elif choice=="4": sat_menu()
            elif choice=="0": break
            else: print("Opcao invalida.")
        except (ParseError,KeyError,ValueError,IndexError,RecursionError) as e: print("Erro:",e)
        except Exception as e: print(f"Erro inesperado ({type(e).__name__}): {e}")

# Testes automatizados basicos e de regressao (executar: python arquivo.py --test)
def run_tests():
    cases=[
        ("P",True), ("~P",True), ("P & ~P",False), ("P | ~P",True),
        ("P -> Q",True), ("(P -> Q) & P & ~Q",False),
        ("P <-> Q",True), ("(P & Q) -> P",True),
        ("P | Q",True), ("(P | Q) & (~P | Q)",True),
        ("(P -> Q)",True), ("TRUE",True), ("FALSE",False),
    ]
    for formula,expected in cases:
        n=parse_formula(formula); sat,_=dpll(n)
        assert sat==expected,(formula,sat,expected)
        cnf,_=to_normal_form(n,"cnf"); dnf,_=to_normal_form(n,"dnf")
        names=sorted(variables_of(n))
        for vals in itertools.product((False,True),repeat=len(names)):
            ass=dict(zip(names,vals)); assert evaluate(n,ass)==evaluate(cnf,ass),("CNF",formula,ass)
            assert evaluate(n,ass)==evaluate(dnf,ass),("DNF",formula,ass)
    pairs=[("P -> Q","~P | Q",True),("P & Q","Q & P",True),("P","Q",False),("P <-> Q","(P & Q) | (~P & ~Q)",True)]
    for x,y,expected in pairs: assert truth_equivalent(parse_formula(x),parse_formula(y))[0]==expected
    assert format_formula(canonical_cnf(parse_formula("P -> Q")))==format_formula(canonical_cnf(parse_formula("~P | Q")))
    assert dpll(parse_formula("P & ~P"))[0] is False
    assert dpll(parse_formula("P | ~P"))[0] is True
    print(f"OK: {len(cases)} formulas, conversoes FNC/FND, equivalencias e SAT testados.")

if __name__=="__main__":
    import sys
    if "--test" in sys.argv: run_tests()
    else: main()
