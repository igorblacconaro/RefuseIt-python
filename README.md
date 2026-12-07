# Refuse It 🍃

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle_Database-F80000?style=for-the-badge&logo=oracle&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=for-the-badge&logo=databricks&logoColor=white)
![Status](https://img.shields.io/badge/Status-Concluído-success?style=for-the-badge)

O **Refuse It** é um projeto acadêmico desenvolvido em Python, integrado a um banco de dados Oracle, com o objetivo de reduzir o desperdício de alimentos por meio da conexão entre estabelecimentos doadores e instituições sociais interessadas em receber alimentos.

A aplicação permite gerenciar o processo de doação, desde o cadastro dos usuários e a publicação dos alimentos disponíveis até a solicitação de reservas e o acompanhamento das entregas ou retiradas.

---

## 🎯 Objetivo do projeto

O desperdício de alimentos representa um problema social, econômico e ambiental. Enquanto estabelecimentos comerciais descartam alimentos próprios para consumo, instituições sociais enfrentam dificuldades para obter esses recursos.

O Refuse It propõe uma solução para centralizar e facilitar esse processo, permitindo que estabelecimentos disponibilizem alimentos para doação e que instituições consultem as ofertas e solicitem os itens de que precisam.

## ⚙️ Funcionalidades

A aplicação conta com funcionalidades organizadas de acordo com o perfil de cada usuário:

- **Cadastro de usuários:** registro de estabelecimentos, instituições e administradores.
- **Autenticação:** acesso ao sistema por meio de credenciais.
- **Gerenciamento de alimentos:** consulta e cadastro de alimentos, categorias e unidades de medida.
- **Publicação de doações:** cadastro de alimentos disponíveis, com quantidade, validade, prazo de retirada e condições de armazenamento.
- **Consulta de doações:** pesquisa das doações disponíveis.
- **Gerenciamento de reservas:** solicitação, aprovação, recusa e cancelamento de reservas.
- **Gerenciamento de entregas:** agendamento e atualização do andamento de retiradas ou entregas.
- **Histórico de operações:** consulta de informações relacionadas às doações, reservas e entregas.

## 🛠️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python 3.10+ | Desenvolvimento da aplicação |
| Oracle Database | Armazenamento e persistência dos dados |
| Oracle SQL Developer | Administração e execução dos scripts SQL |
| python-oracledb | Integração entre Python e Oracle |

## 🗄️ Banco de dados

A persistência das informações é realizada no Oracle Database, utilizando sete tabelas relacionais:

- `REFUSE_USUARIO`
- `REFUSE_ESTABELECIMENTO`
- `REFUSE_INSTITUICAO`
- `REFUSE_ALIMENTO`
- `REFUSE_DOACAO`
- `REFUSE_RESERVA`
- `REFUSE_ENTREGA`

O modelo utiliza chaves primárias, chaves estrangeiras, restrições de integridade e regras de validação para manter a consistência dos dados.

### Configuração do banco de dados

Antes de executar a aplicação, é necessário criar as tabelas no Oracle.

1. Abra o Oracle SQL Developer.
2. Conecte-se ao seu usuário/schema Oracle.
3. Abra o arquivo `DDL-RefuseIt.sql`.
4. Verifique os comandos `DROP TABLE` no início do script.
5. Execute o script para criar a estrutura do banco de dados.

**Atenção:** o DDL contém comandos de exclusão de tabelas com `CASCADE CONSTRAINTS`, utilizados para recriar a estrutura. Caso as tabelas já existam, seus dados poderão ser excluídos. Execute o script somente em um schema destinado ao projeto e faça um backup antes de recriar uma estrutura existente. Em um schema vazio, revise ou comente os comandos `DROP TABLE` referentes às tabelas que ainda não existem.

## 💻 Instalação e configuração

### 1. Pré-requisitos

Antes de iniciar, certifique-se de possuir:

- Python 3.10 ou superior instalado.
- Oracle Database acessível.
- Oracle SQL Developer ou outra ferramenta para executar o DDL.
- Git instalado (opcional, para clonar o repositório).

### 2. Clonar o repositório

Caso esteja utilizando Git, execute:

```bash
git clone https://github.com/igorblacconaro/RefuseIt-python.git
```

Entre no diretório do projeto:

```bash
cd RefuseIt-python
```

### 3. Criar o ambiente virtual

Recomenda-se utilizar um ambiente virtual para isolar as dependências do projeto.

**Windows:**

```bash
python -m venv .venv
```

Ative o ambiente:

```bash
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

### 4. Instalar as dependências

Com o ambiente virtual ativado, instale as dependências e versões especificadas no arquivo `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

O arquivo contém as versões utilizadas no desenvolvimento, incluindo `oracledb`, responsável pela comunicação com o banco Oracle.

## 🔐 Configuração das credenciais Oracle

Cada integrante ou pessoa que executar o projeto deverá configurar suas próprias credenciais de acesso ao banco de dados.

No arquivo `refuseit.py`, localize as constantes de configuração no início do código:

```python
USUARIO_ORACLE = "seu_usuario"
SENHA_ORACLE = "sua_senha"
DSN_ORACLE = "dsn"
```

Substitua os valores pelos dados da sua conexão Oracle:

- `USUARIO_ORACLE`: usuário utilizado para acessar o banco.
- `SENHA_ORACLE`: senha correspondente ao usuário.
- `DSN_ORACLE`: identificador de conexão do banco de dados, conforme a configuração Oracle utilizada.

O DSN normalmente segue o formato:

```text
host:porta/nome_do_servico
```

**Importante:** não compartilhe nem publique suas credenciais. Caso altere esses valores localmente, não envie o arquivo com suas informações pessoais para o repositório. O projeto utiliza essas constantes diretamente no código; não possui configuração automática por arquivo `.env`.

## ▶️ Como executar

Depois de configurar o banco de dados, ajustar as credenciais e instalar as dependências, execute no terminal:

```bash
python refuseit.py
```

Na inicialização, o programa tenta estabelecer uma conexão com o Oracle Database. Caso a conexão não seja bem-sucedida, a aplicação não apresenta os menus e encerra sua execução.

Com a conexão estabelecida, o usuário poderá acessar as opções disponíveis de acordo com seu perfil.

Ao encerrar o sistema, a conexão com o banco de dados é finalizada.

## 🧠 Conceitos de programação aplicados

O desenvolvimento utiliza o paradigma de programação procedural, com funcionalidades organizadas em funções independentes.

Entre os principais conceitos aplicados estão:

- Variáveis e tipos de dados.
- Estruturas condicionais (`if`, `elif`, `else`).
- Estruturas de repetição (`while` e `for`).
- Estrutura de seleção (`match-case`).
- Listas, tuplas, dicionários e conjuntos.
- Funções com parâmetros e retornos.
- Validação de dados.
- Tratamento de exceções.
- Manipulação de datas com `datetime`.
- Manipulação de valores numéricos com `decimal`.

### Integração e persistência de dados

A comunicação com o Oracle é realizada por meio da biblioteca `oracledb`.

A aplicação estabelece uma conexão no início da execução e mantém essa conexão durante o funcionamento do sistema. Cada operação utiliza um cursor individual, que é encerrado ao final da operação.

Nas operações que modificam os dados, são utilizados:

- `COMMIT`: confirma as alterações realizadas no banco.
- `ROLLBACK`: desfaz as alterações em caso de falha.

A conexão principal é encerrada ao finalizar a aplicação, inclusive quando ocorre uma interrupção ou exceção.

---

## 👥 Equipe de desenvolvimento

**Equipe DevUps**

- Igor Blacconaro Santos
- Andrew Rodrigues Lima da Silva
- Bryan Costa Silva
- Luis Henrique Rondão Mendonça
- Luis Felipe Fernandes Esteves

**Instituição:** FIAP – Faculdade de Informática e Administração Paulista  
**Curso:** Análise e Desenvolvimento de Sistemas  
**Turma:** 1TDSPF  
**Disciplina:** Computational Thinking Using Python  
**Projeto:** Global Solution 2 – 2026

---

*Refuse It — Conectando alimentos a quem precisa, reduzindo o desperdício e incentivando o reaproveitamento.*
