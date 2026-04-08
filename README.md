# 🏦 Sistema Bancário em Python (POO)

Este projeto implementa um sistema bancário robusto utilizando **Programação Orientada a Objetos (POO)**. O sistema permite o cadastro de usuários, criação de contas correntes, realização de depósitos, saques e visualização de extratos, com persistência de dados em arquivo JSON.

## 🚀 Funcionalidades
- **Gestão de Usuários**: Cadastro de clientes (Pessoa Física) com CPF único.  
- **Gestão de Contas**: Criação de múltiplas contas vinculadas a um usuário.  
- **Operações Financeiras**: Depósitos e saques com validações de saldo e limites.  
- **Histórico**: Registro detalhado de todas as transações realizadas.  
- **Persistência**: Salvamento automático de dados em um arquivo `banco_dados.json`.  

## 🏗️ Estrutura de Classes
O sistema foi desenhado seguindo princípios de abstração e herança:

### 👥 Clientes
- **Cliente**: Classe base que contém o endereço e a lista de contas.  
- **PessoaFisica**: Estende Cliente, adicionando atributos como Nome, CPF e Data de Nascimento.  

### 💳 Contas
- **Conta**: Classe base com operações de sacar e depositar.  
- **ContaCorrente**: Subclasse que define limites de valor por saque e quantidade de saques diários.  
- **Historico**: Gerencia uma lista de transações para cada conta.  

### 💸 Transações
- **Transacao (ABC)**: Classe abstrata (Interface) que define o método `registrar`.  
- **Saque e Deposito**: Implementações específicas que executam a lógica de negócio e registram no histórico.  

## 💾 Persistência de Dados
O sistema utiliza o módulo `json` para garantir que os dados não sejam perdidos ao fechar o programa.  

- **salvar_dados()**: Converte os objetos do sistema em um dicionário estruturado e salva no arquivo `banco_dados.json`.  
- **carregar_dados()**: Lê o arquivo JSON e reconstrói as instâncias de classe (objetos) ao iniciar a aplicação.  

## 🛠️ Como usar
### Execução
Certifique-se de ter o Python instalado e execute:
```bash
python nome_do_arquivo.py
