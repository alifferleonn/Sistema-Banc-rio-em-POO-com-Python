import textwrap
import json
import os
from abc import ABC, abstractmethod
from datetime import datetime

class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)

class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf

class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            }
        )

class Conta:
    def __init__(self, numero, cliente, saldo=0, historico=None):
        self._saldo = saldo
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = historico if historico else Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self): return self._saldo
    @property
    def numero(self): return self._numero
    @property
    def agencia(self): return self._agencia
    @property
    def cliente(self): return self._cliente
    @property
    def historico(self): return self._historico

    def sacar(self, valor):
        if valor > self.saldo:
            print("\n@@@ Operação falhou! Saldo insuficiente. @@@")
        elif valor > 0:
            self._saldo -= valor
            print("\n=== Saque realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! Valor inválido. @@@")
        return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("\n=== Depósito realizado com sucesso! ===")
            return True
        print("\n@@@ Operação falhou! Valor inválido. @@@")
        return False

class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3, saldo=0, historico=None):
        super().__init__(numero, cliente, saldo, historico)
        self._limite = limite
        self._limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques = len([t for t in self.historico.transacoes if t["tipo"] == "Saque"])
        if valor > self._limite:
            print("\n@@@ Operação falhou! Excede o limite por saque. @@@")
        elif numero_saques >= self._limite_saques:
            print("\n@@@ Operação falhou! Limite de saques diários atingido. @@@")
        else:
            return super().sacar(valor)
        return False

    def __str__(self):
        return f"Agência: {self.agencia} | C/C: {self.numero} | Titular: {self.cliente.nome}"

class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self): pass

    @abstractmethod
    def registrar(self, conta): pass

class Saque(Transacao):
    def __init__(self, valor): self._valor = valor
    @property
    def valor(self): return self._valor
    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)

class Deposito(Transacao):
    def __init__(self, valor): self._valor = valor
    @property
    def valor(self): return self._valor
    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)

FILE_PATH = "banco_dados.json"

def salvar_dados(clientes):
    data = {"clientes": []}
    for cliente in clientes:
        cliente_dict = {
            "nome": cliente.nome,
            "cpf": cliente.cpf,
            "data_nascimento": cliente.data_nascimento,
            "endereco": cliente.endereco,
            "contas": []
        }
        for conta in cliente.contas:
            cliente_dict["contas"].append({
                "numero": conta.numero,
                "saldo": conta.saldo,
                "historico": conta.historico.transacoes
            })
        data["clientes"].append(cliente_dict)
    
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def carregar_dados():
    if not os.path.exists(FILE_PATH):
        return []
    
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    clientes = []
    for c_data in data["clientes"]:
        cliente = PessoaFisica(c_data["nome"], c_data["data_nascimento"], c_data["cpf"], c_data["endereco"])
        for con_data in c_data["contas"]:
            hist = Historico()
            hist._transacoes = con_data["historico"]
            conta = ContaCorrente(con_data["numero"], cliente, saldo=con_data["saldo"], historico=hist)
            cliente.adicionar_conta(conta)
        clientes.append(cliente)
    return clientes


def menu():
    m = """\n
    ================ MENU ================
    [d] Depositar    [s] Sacar
    [e] Extrato      [nc] Nova conta
    [nu] Novo usuário [lc] Listar contas
    [q] Sair
    => """
    return input(textwrap.dedent(m)).lower()

def filtrar_cliente(cpf, clientes):
    return next((c for c in clientes if c.cpf == cpf), None)

def recuperar_conta_cliente(cliente):
    if not cliente.contas:
        print("\n@@@ Cliente não possui conta! @@@")
        return None
    return cliente.contas[0] 

def main():
    clientes = carregar_dados()

    while True:
        opcao = menu()

        if opcao == "d":
            cpf = input("CPF: ")
            cliente = filtrar_cliente(cpf, clientes)
            if cliente:
                valor = float(input("Valor: "))
                cliente.realizar_transacao(recuperar_conta_cliente(cliente), Deposito(valor))
                salvar_dados(clientes)
            else: print("Cliente não encontrado.")

        elif opcao == "s":
            cpf = input("CPF: ")
            cliente = filtrar_cliente(cpf, clientes)
            if cliente:
                valor = float(input("Valor: "))
                cliente.realizar_transacao(recuperar_conta_cliente(cliente), Saque(valor))
                salvar_dados(clientes)
            else: print("Cliente não encontrado.")

        elif opcao == "nc":
            cpf = input("CPF: ")
            cliente = filtrar_cliente(cpf, clientes)
            if cliente:
                num = sum(len(c.contas) for c in clientes) + 1
                nova_c = ContaCorrente.nova_conta(cliente, num)
                cliente.adicionar_conta(nova_c)
                salvar_dados(clientes)
                print("Conta criada!")
            else: print("Cliente não encontrado.")

        elif opcao == "nu":
            cpf = input("CPF: ")
            if filtrar_cliente(cpf, clientes):
                print("CPF já cadastrado.")
            else:
                nome = input("Nome: ")
                nasc = input("Data (dd-mm-aaaa): ")
                end = input("Endereço: ")
                clientes.append(PessoaFisica(nome, nasc, cpf, end))
                salvar_dados(clientes)
                print("Usuário criado!")

        elif opcao == "lc":
            for c in clientes:
                for conta in c.contas: print(conta)

        elif opcao == "e":
            cpf = input("CPF: ")
            cliente = filtrar_cliente(cpf, clientes)
            if cliente:
                conta = recuperar_conta_cliente(cliente)
                print("\n======= EXTRATO =======")
                for t in conta.historico.transacoes:
                    print(f"{t['data']} - {t['tipo']}: R$ {t['valor']:.2f}")
                print(f"Saldo: R$ {conta.saldo:.2f}")
            else: print("Cliente não encontrado.")

        elif opcao == "q":
            break

if __name__ == "__main__":
    main()