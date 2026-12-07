"""
Arquivo com a aplicação em Python do projeto Refuse It.

Igor Blacconaro Santos 
Andrew Rodrigues Lima da Silva 
Bryan Costa Silva 
Luis Henrique Rondão Mendonça
Luis Felipe Fernandes Esteves
"""

import oracledb

from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from contextlib import contextmanager


# ============================================================
# 1. CONFIGURAÇÃO E CONEXÃO COM ORACLE
# ============================================================


USUARIO_ORACLE = "seu_usuario"
SENHA_ORACLE = "sua_senha"
DSN_ORACLE = "dsn"


def obter_conexao():
    """
    Estabelece uma conexão com o banco Oracle.

    Returns:
        oracledb.Connection: conexão ativa com o banco.

    Raises:
        oracledb.DatabaseError: caso a conexão falhe.
    """

    return oracledb.connect(
        user=USUARIO_ORACLE,
        password=SENHA_ORACLE,
        dsn=DSN_ORACLE
    )

@contextmanager
def operacao_banco(conexao:oracledb.Connection, gravar=False):
    """
    Gerencia um cursor individual e uma transação.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        gravar (bool): indica se a operação realiza alterações.

    Yields:
        oracledb.Cursor: cursor utilizado na operação.

    Returns:
        None: o cursor é encerrado ao final da operação.
    """

    cursor = conexao.cursor()

    try:
        yield cursor

        if gravar:
            conexao.commit()

    except Exception:
        if gravar:
            conexao.rollback()

        raise

    finally:
        cursor.close()


# ============================================================
# 2. FUNÇÕES DE ENTRADA E VALIDAÇÃO
# ============================================================
def ler_texto(mensagem:str, obrigatorio=True) -> str:
    """
    Recebe e valida uma entrada textual.

    Args:
        mensagem (str): mensagem apresentada ao usuário.
        obrigatorio (bool): determina se o campo pode ficar vazio.

    Returns:
        mensagem_validada (str): texto validado.
    """

    while True:
        valor = input(mensagem).strip()

        if obrigatorio and not valor:
            print("Campo obrigatório. Tente novamente.")
            continue

        return valor

def ler_opcao(mensagem:str, minimo:int, maximo:int) -> int:
    """
    Recebe uma opção numérica dentro de um intervalo.

    Args:
        mensagem (str): mensagem apresentada.
        minimo (int): menor opção permitida.
        maximo (int): maior opção permitida.

    Returns:
        opcao (int): opção validada.
    """

    while True:
        try:
            valor = int(input(mensagem))

            if minimo <= valor <= maximo:
                return valor

            print(f"Escolha um número entre {minimo} e {maximo}.")

        except ValueError:
            print("Entrada inválida. Digite um número inteiro.")

def ler_quantidade(mensagem:str) -> Decimal:
    """
    Recebe uma quantidade decimal positiva.

    Args:
        mensagem (str): mensagem apresentada.

    Returns:
        quantidade (Decimal): quantidade validada.
    """

    while True:
        try:
            valor = input(mensagem).strip().replace(",", ".")
            quantidade = Decimal(valor)

            if not quantidade.is_finite() or quantidade <= 0:
                print("Informe uma quantidade maior que zero.")
                continue

            if quantidade > Decimal("99999999.99"):
                print("Quantidade acima do limite permitido.")
                continue

            if quantidade != quantidade.quantize(Decimal("0.01")):
                print("Utilize no máximo duas casas decimais.")
                continue

            return quantidade

        except (InvalidOperation, ValueError):
            print("Quantidade inválida. Exemplo: 10 ou 10.50.")

def validar_cnpj(cnpj:str) -> str:
    """
    Verifica somente a quantidade de caracteres do CNPJ.

    Args:
        cnpj (str): documento informado.

    Returns:
        cnpj (str): CNPJ sem pontuação.

    Raises:
        ValueError: caso não possua 14 caracteres.
    """

    cnpj = (
        cnpj.replace(".", "")
        .replace("/", "")
        .replace("-", "")
        .replace(" ", "")
    )

    if len(cnpj) != 14:
        raise ValueError("O CNPJ deve possuir 14 caracteres.")

    return cnpj

def ler_cnpj(mensagem:str, obrigatorio=True) -> str:
    """
    Recebe um CNPJ validado.

    Args:
        mensagem (str): mensagem apresentada.
        obrigatorio (bool): determina se o campo e obrigatório.

    Returns:
        cnpj (str): CNPJ sem pontuação.
    """

    while True:
        valor = ler_texto(mensagem, obrigatorio)

        if not valor and not obrigatorio:
            return None

        try:
            return validar_cnpj(valor)

        except ValueError as erro:
            print(erro)

def ler_cep() -> str:
    """
    Recebe um CEP e verifica somente a quantidade de caracteres.

    Returns:
        cep (str): CEP com oito caracteres.
    """

    while True:
        cep = ler_texto("CEP: ")
        cep = cep.replace("-", "").replace(" ", "")

        if len(cep) == 8:
            return cep

        print("CEP inválido. Informe oito caracteres.")

def ler_estado() -> str:
    """
    Recebe a sigla de um estado brasileiro.

    Returns:
        UF (str): sigla do estado em letras maiúsculas.
    """

    estados = {
        "AC", "AL", "AP", "AM", "BA", "CE", "DF",
        "ES", "GO", "MA", "MT", "MS", "MG", "PA",
        "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
        "RO", "RR", "SC", "SP", "SE", "TO"
    }

    while True:
        estado = ler_texto("Estado (UF): ").upper()

        if estado in estados:
            return estado

        print("Informe uma sigla de estado válida.")

def ler_data(mensagem:str) -> date:
    """
    Recebe uma data no formato DD/MM/AAAA.

    Args:
        mensagem (str): mensagem apresentada.

    Returns:
        data (date): data validada.
    """

    while True:
        try:
            valor = input(mensagem).strip()
            return datetime.strptime(valor, "%d/%m/%Y").date()

        except ValueError:
            print("Data inválida. Utilize DD/MM/AAAA.")

def ler_senha() -> str:
    """
    Recebe uma senha em texto simples.

    Returns:
        senha (str): senha informada pelo usuário.
    """

    while True:
        senha = input("Senha: ")

        if len(senha) < 8:
            print("A senha deve possuir pelo menos 8 caracteres.")
            continue

        confirmacao = input("Confirme a senha: ")

        if senha != confirmacao:
            print("As senhas nao correspondem.")
            continue

        return senha


# ============================================================
# 3. CADASTRO DE USUÁRIOS
# ============================================================
def cadastrar_usuario(conexao:oracledb.Connection):
    """
    Cadastra um estabelecimento ou uma instituição social.

    O cadastro principal é realizado em REFUSE_USUARIO.
    Os dados específicos são registrados na tabela correspondente.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        None: apresenta o resultado no terminal.
    """

    print("\n========== CADASTRO REFUSE IT ==========")
    print("1 - Estabelecimento doador")
    print("2 - Instituição social")

    tipo_opcao = ler_opcao("Escolha o perfil: ", 1, 2)

    if tipo_opcao == 1:
        tipo_usuario = "DOADOR"
    else:
        tipo_usuario = "INSTITUICAO"

    nome = ler_texto("Nome completo ou responsável: ")

    email = ler_texto("Email: ").lower()
    senha = ler_senha()

    telefone = ler_texto(
        "Telefone (opcional): ",
        obrigatorio=False
    )

    if telefone:
        telefone = (
            telefone.replace("(", "")
            .replace(")", "")
            .replace("-", "")
            .replace(" ", "")
            .replace("+", "")
        )

        if len(telefone) < 10 or len(telefone) > 13:
            print("O telefone deve possuir entre 10 e 13 caracteres.")
            return

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            INSERT INTO REFUSE_USUARIO (
                nome,
                email,
                senha,
                telefone,
                tipo_usuario,
                data_cadastro,
                status
            )
            VALUES (
                :nome,
                :email,
                :senha,
                :telefone,
                :tipo,
                SYSTIMESTAMP,
                'ATIVO'
            )
        """, {
            "nome": nome,
            "email": email,
            "senha": senha,
            "telefone": telefone if telefone else None,
            "tipo": tipo_usuario
        })

        cursor.execute("""
            SELECT id_usuario
            FROM REFUSE_USUARIO
            WHERE email = :email
        """, {"email": email})

        resultado = cursor.fetchone()

        if resultado is None:
            raise RuntimeError(
                "Não foi possível recuperar o usuário cadastrado."
            )

        id_usuario = resultado[0]

        if tipo_usuario == "DOADOR":
            cadastrar_estabelecimento(
                cursor,
                id_usuario
            )

        else:
            cadastrar_instituicao(
                cursor,
                id_usuario
            )

    print("\nCadastro realizado com sucesso!")
    print(f"Usuário registrado: {email}")

def cadastrar_estabelecimento(cursor:oracledb.Cursor, id_usuario:int):
    """
    Registra os dados complementares de um estabelecimento.

    Args:
        cursor (oracledb.Cursor): cursor da transação.
        id_usuario (int): identificador do usuário.

    Returns:
        None: realiza a inserçãõ no Oracle.
    """

    print("\n========== DADOS DO ESTABELECIMENTO ==========")

    nome_fantasia = ler_texto("Nome fantasia: ")
    razao_social = ler_texto("Razão social: ")
    cnpj = ler_cnpj("CNPJ: ")

    categorias = (
        "RESTAURANTE",
        "MERCADO",
        "PADARIA",
        "PRODUTOR",
        "OUTRO"
    )

    print("\nCategorias:")

    for indice, categoria in enumerate(categorias, start=1):
        print(f"{indice} - {categoria}")

    categoria = categorias[
        ler_opcao("Escolha: ", 1, len(categorias)) - 1
    ]

    endereco = ler_texto("Endereço completo: ")
    cidade = ler_texto("Cidade: ")
    estado = ler_estado()
    cep = ler_cep()

    cursor.execute("""
        INSERT INTO REFUSE_ESTABELECIMENTO (
            id_usuario,
            nome_fantasia,
            razao_social,
            cnpj,
            categoria,
            endereco,
            cidade,
            estado,
            cep
        )
        VALUES (
            :usuario,
            :fantasia,
            :razao,
            :cnpj,
            :categoria,
            :endereco,
            :cidade,
            :estado,
            :cep
        )
    """, {
        "usuario": id_usuario,
        "fantasia": nome_fantasia,
        "razao": razao_social,
        "cnpj": cnpj,
        "categoria": categoria,
        "endereco": endereco,
        "cidade": cidade,
        "estado": estado,
        "cep": cep
    })

def cadastrar_instituicao(cursor:oracledb.Cursor, id_usuario:int):
    """
    Registra os dados complementares de uma instituição social.

    Args:
        cursor (oracledb.Cursor): cursor da transação.
        id_usuario (int): identificador do usuário.

    Returns:
        None: realiza a inserção no Oracle.
    """

    print("\n========== DADOS DA INSTITUIÇÃO ==========")

    nome = ler_texto("Nome da instituição: ")

    possui_cnpj = ler_opcao(
        "Possui CNPJ? 1 - Sim | 2 - Não: ",
        1,
        2
    )

    cnpj = None

    if possui_cnpj == 1:
        cnpj = ler_cnpj("CNPJ: ")

    tipo = ler_texto("Tipo de instituição: ")
    descricao = ler_texto(
        "Descrição (opcional): ",
        obrigatorio=False
    )

    endereco = ler_texto("Endereço completo: ")
    cidade = ler_texto("Cidade: ")
    estado = ler_estado()
    cep = ler_cep()

    cursor.execute("""
        INSERT INTO REFUSE_INSTITUICAO (
            id_usuario,
            nome,
            cnpj,
            tipo_instituicao,
            descricao,
            endereco,
            cidade,
            estado,
            cep
        )
        VALUES (
            :usuario,
            :nome,
            :cnpj,
            :tipo,
            :descricao,
            :endereco,
            :cidade,
            :estado,
            :cep
        )
    """, {
        "usuario": id_usuario,
        "nome": nome,
        "cnpj": cnpj,
        "tipo": tipo,
        "descricao": descricao if descricao else None,
        "endereco": endereco,
        "cidade": cidade,
        "estado": estado,
        "cep": cep
    })


# ============================================================
# 4. LOGIN E AUTENTICAÇÃO
# ============================================================
def realizar_login(conexao:oracledb.Connection) -> dict | None:
    """
    Autentica um usuário e identifica seu perfil.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        usuario (dict | None): dados do usuário autenticado ou None.
    """

    print("\n========== LOGIN REFUSE IT ==========")

    email = ler_texto("Email: ").lower()
    senha = input("Senha: ")

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                id_usuario,
                nome,
                email,
                senha,
                tipo_usuario,
                status
            FROM REFUSE_USUARIO
            WHERE email = :email
        """, {"email": email})

        usuario = cursor.fetchone()

    if usuario is None:
        print("Email ou senha incorretos.")
        return None

    if usuario[5] != "ATIVO":
        print("Este usuário encontra-se inativo.")
        return None

    if senha != usuario[3]:
        print("Email ou senha incorretos.")
        return None

    id_perfil = None

    with operacao_banco(conexao) as cursor:

        if usuario[4] == "DOADOR":

            cursor.execute("""
                SELECT id_estabelecimento
                FROM REFUSE_ESTABELECIMENTO
                WHERE id_usuario = :id
            """, {"id": usuario[0]})

        elif usuario[4] == "INSTITUICAO":

            cursor.execute("""
                SELECT id_instituicao
                FROM REFUSE_INSTITUICAO
                WHERE id_usuario = :id
            """, {"id": usuario[0]})

        else:
            print("Perfil não permitido nesta versão.")
            return None

        perfil = cursor.fetchone()

        if perfil is None:
            print("Perfil complementar não encontrado.")
            return None

        id_perfil = perfil[0]

    usuario_logado = {
        "id_usuario": usuario[0],
        "nome": usuario[1],
        "email": usuario[2],
        "tipo": usuario[4],
        "id_perfil": id_perfil
    }

    print(f"\nBem-vindo(a), {usuario_logado['nome']}!")

    return usuario_logado


# ============================================================
# 5. CATALOGO DE ALIMENTOS
# ============================================================
UNIDADES_MEDIDA = (
    "KG",
    "GRAMA",
    "LITRO",
    "ML",
    "UNIDADE"
)

def listar_alimentos(conexao:oracledb.Connection) -> list:
    """
    Consulta os alimentos cadastrados no catalogo.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        alimentos (list): registros de alimentos encontrados.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                id_alimento,
                nome,
                categoria,
                descricao,
                unidade_medida
            FROM REFUSE_ALIMENTO
            ORDER BY nome
        """)

        alimentos = cursor.fetchall()

    if not alimentos:
        print("\nNenhum alimento cadastrado.")
        return []

    print("\n========== CATALOGO DE ALIMENTOS ==========")

    for alimento in alimentos:
        print(
            f"\nID: {alimento[0]}"
            f"\nNome: {alimento[1]}"
            f"\nCategoria: {alimento[2]}"
            f"\nDescrição: {alimento[3] or 'Não informada'}"
            f"\nUnidade: {alimento[4]}"
        )

    return alimentos

def cadastrar_alimento(conexao:oracledb.Connection):
    """
    Adiciona um novo alimento ao catalogo da plataforma.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        None: apresenta o resultado do cadastro.
    """

    print("\n========== NOVO ALIMENTO ==========")

    nome = ler_texto("Nome do alimento: ")
    categoria = ler_texto("Categoria: ").upper()

    descricao = ler_texto(
        "Descrição (opcional): ",
        obrigatorio=False
    )

    print("\nUnidades de medida:")

    for indice, unidade in enumerate(UNIDADES_MEDIDA, start=1):
        print(f"{indice} - {unidade}")

    unidade = UNIDADES_MEDIDA[
        ler_opcao("Escolha a unidade: ", 1, len(UNIDADES_MEDIDA)) - 1
    ]

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            INSERT INTO REFUSE_ALIMENTO (
                nome,
                categoria,
                descricao,
                unidade_medida
            )
            VALUES (
                :nome,
                :categoria,
                :descricao,
                :unidade
            )
        """, {
            "nome": nome,
            "categoria": categoria,
            "descricao": descricao if descricao else None,
            "unidade": unidade
        })

    print("\nAlimento cadastrado com sucesso!")

def selecionar_alimento(conexao:oracledb.Connection) -> int | None:
    """
    Apresenta o catalogo e permite selecionar um alimento.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        alimento (int | None): identificador do alimento escolhido.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT id_alimento, nome, categoria, unidade_medida
            FROM REFUSE_ALIMENTO
            ORDER BY nome
        """)

        alimentos = cursor.fetchall()

    if not alimentos:
        print("\nO catalogo esta vazio.")
        opcao = ler_opcao(
            "Deseja cadastrar um alimento? 1 - Sim | 2 - Não: ",
            1,
            2
        )

        if opcao == 1:
            cadastrar_alimento(conexao)

        return None

    print("\n========== SELECIONE O ALIMENTO ==========")

    for alimento in alimentos:
        print(
            f"ID {alimento[0]} - {alimento[1]} "
            f"({alimento[2]} | {alimento[3]})"
        )

    print("0 - Cadastrar novo alimento")

    id_escolhido = ler_opcao(
        "Informe o ID do alimento: ",
        0,
        999999999
    )

    if id_escolhido == 0:
        cadastrar_alimento(conexao)
        return None

    for alimento in alimentos:
        if alimento[0] == id_escolhido:
            return id_escolhido

    print("Alimento não encontrado no catalogo.")
    return None


# ============================================================
# 6. PUBLICAÇÃO DE DOAÇÕES
# ============================================================
def atualizar_status_doacao(cursor:oracledb.Cursor, id_doacao:int):
    """
    Atualiza o status de uma doação conforme sua disponibilidade.

    Args:
        cursor (oracledb.Cursor): cursor da transação.
        id_doacao (int): identificador da doação.

    Returns:
        None: atualiza o registro no Oracle.
    """

    cursor.execute("""
        SELECT
            quantidade_total,
            quantidade_disponivel,
            data_validade
        FROM REFUSE_DOACAO
        WHERE id_doacao = :id
    """, {"id": id_doacao})

    doacao = cursor.fetchone()

    if doacao is None:
        raise ValueError("Doação não encontrada.")

    total = Decimal(str(doacao[0]))
    disponivel = Decimal(str(doacao[1]))
    validade = doacao[2]

    if isinstance(validade, datetime):
        validade = validade.date()

    if validade <= date.today():
        status = "EXPIRADA"

    elif disponivel == 0:
        status = "ESGOTADA"

    elif disponivel < total:
        status = "PARCIALMENTE_RESERVADA"

    else:
        status = "DISPONIVEL"

    cursor.execute("""
        UPDATE REFUSE_DOACAO
        SET status = :status
        WHERE id_doacao = :id
    """, {
        "status": status,
        "id": id_doacao
    })

def publicar_doacao(conexao:oracledb.Connection, usuario:dict):
    """
    Publica uma nova doação vinculada ao estabelecimento logado.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): dados do estabelecimento autenticado.

    Returns:
        None: registra a doação no Oracle.
    """

    print("\n========== PUBLICAR DOACAO ==========")

    id_alimento = selecionar_alimento(conexao)

    if id_alimento is None:
        return

    quantidade = ler_quantidade("Quantidade total: ")

    validade = ler_data(
        "Data de validade (DD/MM/AAAA): "
    )

    retirada = ler_data(
        "Data limite para retirada (DD/MM/AAAA): "
    )

    hoje = date.today()

    if validade <= hoje:
        print("A validade deve ser uma data futura.")
        return

    if retirada <= hoje or retirada > validade:
        print("A retirada deve ocorrer a partir de amanhã e até a validade.")
        return

    condicao = ler_texto(
        "Condições de armazenamento (opcional): ",
        obrigatorio=False
    )

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            INSERT INTO REFUSE_DOACAO (
                id_estabelecimento,
                id_alimento,
                quantidade_total,
                quantidade_disponivel,
                data_publicacao,
                data_validade,
                data_limite_retirada,
                condicao_armazenamento,
                status
            )
            VALUES (
                :estabelecimento,
                :alimento,
                :quantidade,
                :disponivel,
                SYSTIMESTAMP,
                :validade,
                :retirada,
                :condicao,
                'DISPONIVEL'
            )
        """, {
            "estabelecimento": usuario["id_perfil"],
            "alimento": id_alimento,
            "quantidade": quantidade,
            "disponivel": quantidade,
            "validade": validade,
            "retirada": retirada,
            "condicao": condicao if condicao else None
        })

    print("\nDoação publicada com sucesso!")
    print(f"Quantidade disponibilizada: {quantidade}")

def listar_minhas_doacoes(conexao:oracledb.Connection, usuario:dict) -> list:
    """
    Consulta as doações publicadas pelo estabelecimento logado.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): dados do estabelecimento autenticado.

    Returns:
        doacoes (list): doações encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                d.id_doacao,
                a.nome,
                a.unidade_medida,
                d.quantidade_total,
                d.quantidade_disponivel,
                d.data_validade,
                d.data_limite_retirada,
                d.status
            FROM REFUSE_DOACAO d
            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento
            WHERE d.id_estabelecimento = :id
            ORDER BY d.data_publicacao DESC
        """, {"id": usuario["id_perfil"]})

        doacoes = cursor.fetchall()

    if not doacoes:
        print("\nVocê ainda não publicou doações.")
        return []

    print("\n========== MINHAS DOAÇÕES ==========")

    for doacao in doacoes:
        print(
            f"\nID: {doacao[0]}"
            f"\nAlimento: {doacao[1]}"
            f"\nQuantidade total: {doacao[3]} {doacao[2]}"
            f"\nDisponível: {doacao[4]} {doacao[2]}"
            f"\nValidade: {doacao[5]}"
            f"\nLimite de retirada: {doacao[6]}"
            f"\nStatus: {doacao[7]}"
        )

    return doacoes


# ============================================================
# 7. CONSULTA DE DOAÇÕES PELAS INSTITUIÇÕES
# ============================================================
def consultar_doacoes(conexao:oracledb.Connection, termo="", cidade="") -> list:
    """
    Pesquisa doações disponíveis por alimento ou localidade.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        termo (str): nome ou parte do nome do alimento.
        cidade (str): cidade desejada.

    Returns:
        doacoes (list): doações encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                d.id_doacao,
                a.nome,
                a.categoria,
                a.unidade_medida,
                d.quantidade_disponivel,
                d.data_validade,
                d.data_limite_retirada,
                e.nome_fantasia,
                e.cidade,
                e.estado,
                e.endereco,
                d.condicao_armazenamento
            FROM REFUSE_DOACAO d

            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento

            INNER JOIN REFUSE_ESTABELECIMENTO e
                ON e.id_estabelecimento = d.id_estabelecimento

            WHERE d.status IN (
                'DISPONIVEL',
                'PARCIALMENTE_RESERVADA'
            )
            AND d.quantidade_disponivel > 0
            AND d.data_validade > SYSDATE
            AND d.data_limite_retirada > SYSDATE
            AND UPPER(a.nome) LIKE UPPER(:termo)
            AND UPPER(e.cidade) LIKE UPPER(:cidade)

            ORDER BY d.data_validade ASC
        """, {
            "termo": f"%{termo}%",
            "cidade": f"%{cidade}%"
        })

        doacoes = cursor.fetchall()

    if not doacoes:
        print("\nNenhuma doação encontrada com esses critérios.")
        return []

    print("\n========== DOACOES DISPONÍVEIS ==========")

    for doacao in doacoes:
        print(
            f"\nID DA DOAÇÃO: {doacao[0]}"
            f"\nAlimento: {doacao[1]}"
            f"\nCategoria: {doacao[2]}"
            f"\nQuantidade disponível: {doacao[4]} {doacao[3]}"
            f"\nValidade: {doacao[5]}"
            f"\nLimite para retirada: {doacao[6]}"
            f"\nEstabelecimento: {doacao[7]}"
            f"\nLocalidade: {doacao[8]} - {doacao[9]}"
            f"\nEndereço: {doacao[10]}"
            f"\nArmazenamento: {doacao[11] or 'Nao informado'}"
        )

    return doacoes

def menu_consultar_doacoes(conexao:oracledb.Connection):
    """
    Oferece filtros de pesquisa de doações.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        None: apresenta os resultados no terminal.
    """

    print("\n========== PESQUISAR DOAÇÕES ==========")
    print("1 - Todas as doações disponíveis")
    print("2 - Pesquisar por alimento")
    print("3 - Pesquisar por cidade")
    print("4 - Pesquisar por alimento e cidade")

    opcao = ler_opcao("Escolha: ", 1, 4)

    termo = ""
    cidade = ""

    match opcao:
        case 1:
            pass

        case 2:
            termo = ler_texto("Nome do alimento: ")

        case 3:
            cidade = ler_texto("Cidade: ")

        case 4:
            termo = ler_texto("Nome do alimento: ")
            cidade = ler_texto("Cidade: ")

    consultar_doacoes(conexao, termo, cidade)


# ============================================================
# 8. SOLICITAÇÃO DE RESERVAS
# ============================================================
def solicitar_reserva(conexao:oracledb.Connection, usuario:dict):
    """
    Registra uma solicitação de reserva de alimentos.

    A quantidade e retirada da disponibilidade imediatamente,
    evitando reservas simultâneas acima do estoque existente.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        None: registra a solicitação no Oracle.
    """

    print("\n========== SOLICITAR RESERVA ==========")

    id_doacao = ler_opcao(
        "Informe o ID da doação desejada: ",
        1,
        999999999
    )

    quantidade = ler_quantidade(
        "Quantidade desejada: "
    )

    observacao = ler_texto(
        "Observação (opcional): ",
        obrigatorio=False
    )

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            SELECT
                id_doacao,
                quantidade_total,
                quantidade_disponivel,
                data_validade,
                data_limite_retirada,
                status
            FROM REFUSE_DOACAO
            WHERE id_doacao = :id
            FOR UPDATE
        """, {"id": id_doacao})

        doacao = cursor.fetchone()

        if doacao is None:
            raise ValueError("Doação não encontrada.")

        disponivel = Decimal(str(doacao[2]))

        if doacao[5] not in (
            "DISPONIVEL",
            "PARCIALMENTE_RESERVADA"
        ):
            raise ValueError("Esta doação não esta disponível.")

        if doacao[3].date() <= date.today():
            raise ValueError("A doação está vencida.")

        if doacao[4].date() <= date.today():
            raise ValueError("O prazo de retirada expirou.")

        if quantidade > disponivel:
            raise ValueError(
                f"Quantidade indisponível. Estoque atual: {disponivel}"
            )

        nova_disponibilidade = disponivel - quantidade

        cursor.execute("""
            INSERT INTO REFUSE_RESERVA (
                id_doacao,
                id_instituicao,
                quantidade_solicitada,
                data_reserva,
                status,
                observacao
            )
            VALUES (
                :doacao,
                :instituicao,
                :quantidade,
                SYSTIMESTAMP,
                'PENDENTE',
                :observacao
            )
        """, {
            "doacao": id_doacao,
            "instituicao": usuario["id_perfil"],
            "quantidade": quantidade,
            "observacao": observacao if observacao else None
        })

        cursor.execute("""
            UPDATE REFUSE_DOACAO
            SET quantidade_disponivel = :disponivel
            WHERE id_doacao = :id
        """, {
            "disponivel": nova_disponibilidade,
            "id": id_doacao
        })

        atualizar_status_doacao(cursor, id_doacao)

    print("\nSolicitação enviada com sucesso!")
    print("Status atual: PENDENTE")
    print("Aguarde a aprovação do estabelecimento.")


# ============================================================
# 9. CONSULTA DE RESERVAS DA INSTITUIÇÃO
# ============================================================
def listar_minhas_reservas(conexao:oracledb.Connection, usuario:dict) -> list:
    """
    Consulta as reservas realizadas pela instituição logada.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        reservas_instituicao (list): reservas encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                r.id_reserva,
                a.nome,
                r.quantidade_solicitada,
                a.unidade_medida,
                r.data_reserva,
                r.status,
                e.nome_fantasia,
                e.cidade,
                e.estado
            FROM REFUSE_RESERVA r

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento

            INNER JOIN REFUSE_ESTABELECIMENTO e
                ON e.id_estabelecimento = d.id_estabelecimento

            WHERE r.id_instituicao = :id

            ORDER BY r.data_reserva DESC
        """, {"id": usuario["id_perfil"]})

        reservas = cursor.fetchall()

    if not reservas:
        print("\nVoce ainda não realizou reservas.")
        return []

    print("\n========== MINHAS RESERVAS ==========")

    for reserva in reservas:
        print(
            f"\nID da reserva: {reserva[0]}"
            f"\nAlimento: {reserva[1]}"
            f"\nQuantidade: {reserva[2]} {reserva[3]}"
            f"\nData: {reserva[4]}"
            f"\nStatus: {reserva[5]}"
            f"\nEstabelecimento: {reserva[6]}"
            f"\nLocalidade: {reserva[7]} - {reserva[8]}"
        )

    return reservas


# ============================================================
# 10. CANCELAMENTO DE RESERVAS
# ============================================================
def cancelar_reserva(conexao:oracledb.Connection, usuario:dict):
    """
    Cancela uma reserva ainda pendente ou aprovada.

    A quantidade reservada retorna ao estoque da doação.
    Reservas com entrega registrada não podem ser canceladas.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        None: atualiza a reserva e a disponibilidade.
    """

    print("\n========== CANCELAR RESERVA ==========")

    id_reserva = ler_opcao(
        "Informe o ID da reserva: ",
        1,
        999999999
    )

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            SELECT
                r.id_doacao,
                r.quantidade_solicitada,
                r.status
            FROM REFUSE_RESERVA r
            WHERE r.id_reserva = :reserva
            AND r.id_instituicao = :instituicao
            FOR UPDATE
        """, {
            "reserva": id_reserva,
            "instituicao": usuario["id_perfil"]
        })

        reserva = cursor.fetchone()

        if reserva is None:
            raise ValueError(
                "Reserva não encontrada para esta instituição."
            )

        if reserva[2] not in ("PENDENTE", "APROVADA"):
            raise ValueError(
                "Esta reserva não pode ser cancelada."
            )

        cursor.execute("""
            SELECT id_entrega
            FROM REFUSE_ENTREGA
            WHERE id_reserva = :id
        """, {"id": id_reserva})

        if cursor.fetchone() is not None:
            raise ValueError(
                "A reserva possui entrega registrada e não pode "
                "ser cancelada por esta opção."
            )

        cursor.execute("""
            UPDATE REFUSE_RESERVA
            SET status = 'CANCELADA'
            WHERE id_reserva = :id
        """, {"id": id_reserva})

        cursor.execute("""
            UPDATE REFUSE_DOACAO
            SET quantidade_disponivel =
                quantidade_disponivel + :quantidade
            WHERE id_doacao = :id
        """, {
            "quantidade": reserva[1],
            "id": reserva[0]
        })

        atualizar_status_doacao(cursor, reserva[0])

    print("\nReserva cancelada com sucesso.")
    print("Quantidade devolvida ao estoque.")


# ============================================================
# 11. CONSULTA E GERENCIAMENTO DAS RESERVAS PELO ESTABELECIMENTO
# ============================================================
def listar_reservas_estabelecimento(conexao:oracledb.Connection, usuario:dict) -> list:
    """
    Consulta todas as reservas das doações do estabelecimento.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): estabelecimento autenticado.

    Returns:
        reservas_estabelecimento (list): reservas encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                r.id_reserva,
                a.nome,
                r.quantidade_solicitada,
                a.unidade_medida,
                r.data_reserva,
                r.status,
                i.nome,
                i.cidade,
                i.estado,
                d.id_doacao
            FROM REFUSE_RESERVA r

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento

            INNER JOIN REFUSE_INSTITUICAO i
                ON i.id_instituicao = r.id_instituicao

            WHERE d.id_estabelecimento = :id

            ORDER BY r.data_reserva DESC
        """, {"id": usuario["id_perfil"]})

        reservas = cursor.fetchall()

    if not reservas:
        print("\nNenhuma reserva encontrada.")
        return []

    print("\n========== RESERVAS RECEBIDAS ==========")

    for reserva in reservas:
        print(
            f"\nID da reserva: {reserva[0]}"
            f"\nAlimento: {reserva[1]}"
            f"\nQuantidade: {reserva[2]} {reserva[3]}"
            f"\nData: {reserva[4]}"
            f"\nStatus: {reserva[5]}"
            f"\nInstituição: {reserva[6]}"
            f"\nLocalidade: {reserva[7]} - {reserva[8]}"
            f"\nID da doação: {reserva[9]}"
        )

    return reservas

def processar_reserva(conexao:oracledb.Connection, usuario:dict):
    """
    Aprova ou recusa uma solicitação de reserva.

    Na recusa, a quantidade retorna automaticamente ao estoque.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): estabelecimento autenticado.

    Returns:
        None: atualiza o status da reserva.
    """

    print("\n========== PROCESSAR RESERVA ==========")

    id_reserva = ler_opcao(
        "Informe o ID da reserva: ",
        1,
        999999999
    )

    print("\n1 - Aprovar reserva")
    print("2 - Recusar reserva")

    opcao = ler_opcao("Escolha: ", 1, 2)

    if opcao == 1:
        novo_status = "APROVADA"
    else:
        novo_status = "RECUSADA"

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            SELECT
                r.id_doacao,
                r.quantidade_solicitada,
                r.status
            FROM REFUSE_RESERVA r

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            WHERE r.id_reserva = :reserva
            AND d.id_estabelecimento = :estabelecimento

            FOR UPDATE OF r.status
        """, {
            "reserva": id_reserva,
            "estabelecimento": usuario["id_perfil"]
        })

        reserva = cursor.fetchone()

        if reserva is None:
            raise ValueError(
                "Reserva não encontrada para este estabelecimento."
            )

        if reserva[2] != "PENDENTE":
            raise ValueError(
                "Somente reservas pendentes podem ser processadas."
            )

        cursor.execute("""
            UPDATE REFUSE_RESERVA
            SET status = :status
            WHERE id_reserva = :id
        """, {
            "status": novo_status,
            "id": id_reserva
        })

        if novo_status == "RECUSADA":

            cursor.execute("""
                UPDATE REFUSE_DOACAO
                SET quantidade_disponivel =
                    quantidade_disponivel + :quantidade
                WHERE id_doacao = :id
            """, {
                "quantidade": reserva[1],
                "id": reserva[0]
            })

            atualizar_status_doacao(cursor, reserva[0])

    if novo_status == "APROVADA":
        print("\nReserva aprovada com sucesso!")

    else:
        print("\nReserva recusada.")
        print("A quantidade foi devolvida ao estoque.")


# ============================================================
# 12. AGENDAMENTO DE ENTREGAS
# ============================================================
def agendar_entrega(conexao:oracledb.Connection, usuario:dict):
    """
    Agenda a entrega ou retirada de uma reserva aprovada.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        None: registra o agendamento no Oracle.
    """

    print("\n========== AGENDAR ENTREGA ==========")

    id_reserva = ler_opcao(
        "Informe o ID da reserva aprovada: ",
        1,
        999999999
    )

    print("\n1 - Retirada no estabelecimento")
    print("2 - Entrega para a instituição")

    opcao = ler_opcao("Tipo de entrega: ", 1, 2)

    if opcao == 1:
        tipo = "RETIRADA"
    else:
        tipo = "ENTREGA"

    data_agendada = ler_data(
        "Data do agendamento (DD/MM/AAAA): "
    )

    while True:
        horario = ler_texto("Horário (HH:MM): ")

        try:
            horario_validado = datetime.strptime(
                horario,
                "%H:%M"
            ).time()

            break

        except ValueError:
            print("Horário inválido. Utilize HH:MM.")

    agendamento = datetime.combine(
        data_agendada,
        horario_validado
    )

    if agendamento <= datetime.now():
        print("O agendamento deve ocorrer no futuro.")
        return

    responsavel = ler_texto(
        "Nome do responsável (opcional): ",
        obrigatorio=False
    )

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            SELECT id_reserva, status
            FROM REFUSE_RESERVA
            WHERE id_reserva = :reserva
            AND id_instituicao = :instituicao
            FOR UPDATE
        """, {
            "reserva": id_reserva,
            "instituicao": usuario["id_perfil"]
        })

        reserva = cursor.fetchone()

        if reserva is None:
            raise ValueError(
                "Reserva não encontrada para esta instituição."
            )

        if reserva[1] != "APROVADA":
            raise ValueError(
                "A reserva precisa estar aprovada para agendar."
            )

        cursor.execute("""
            SELECT id_entrega
            FROM REFUSE_ENTREGA
            WHERE id_reserva = :reserva
        """, {"reserva": id_reserva})

        if cursor.fetchone() is not None:
            raise ValueError(
                "Esta reserva já possui um agendamento."
            )

        cursor.execute("""
            INSERT INTO REFUSE_ENTREGA (
                id_reserva,
                data_agendada,
                tipo_entrega,
                responsavel,
                status
            )
            VALUES (
                :reserva,
                :data,
                :tipo,
                :responsavel,
                'AGENDADA'
            )
        """, {
            "reserva": id_reserva,
            "data": agendamento,
            "tipo": tipo,
            "responsavel": responsavel if responsavel else None
        })

    print("\nAgendamento realizado com sucesso!")
    print(f"Data: {agendamento.strftime('%d/%m/%Y %H:%M')}")
    print(f"Tipo: {tipo}")


# ============================================================
# 13. CONSULTA DE ENTREGAS DO ESTABELECIMENTO
# ============================================================
def listar_entregas_estabelecimento(conexao:oracledb.Connection, usuario:dict) -> list:
    """
    Consulta entregas vinculadas ás doações do estabelecimento.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): estabelecimento autenticado.

    Returns:
        entregas_estabelecimento (list): entregas encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                en.id_entrega,
                r.id_reserva,
                a.nome,
                i.nome,
                en.data_agendada,
                en.data_conclusao,
                en.tipo_entrega,
                en.responsavel,
                en.status
            FROM REFUSE_ENTREGA en

            INNER JOIN REFUSE_RESERVA r
                ON r.id_reserva = en.id_reserva

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento

            INNER JOIN REFUSE_INSTITUICAO i
                ON i.id_instituicao = r.id_instituicao

            WHERE d.id_estabelecimento = :id

            ORDER BY en.data_agendada DESC
        """, {"id": usuario["id_perfil"]})

        entregas = cursor.fetchall()

    if not entregas:
        print("\nNenhuma entrega agendada.")
        return []

    print("\n========== ENTREGAS DAS MINHAS DOAÇÕES ==========")

    for entrega in entregas:
        print(
            f"\nID da entrega: {entrega[0]}"
            f"\nID da reserva: {entrega[1]}"
            f"\nAlimento: {entrega[2]}"
            f"\nInstituição: {entrega[3]}"
            f"\nData agendada: {entrega[4]}"
            f"\nData de conclusão: {entrega[5] or 'Pendente'}"
            f"\nTipo: {entrega[6]}"
            f"\nResponsável: {entrega[7] or 'Nao informado'}"
            f"\nStatus: {entrega[8]}"
        )

    return entregas


# ============================================================
# 14. CONSULTA DE ENTREGAS DA INSTITUIÇÃO
# ============================================================
def listar_entregas_instituicao(conexao:oracledb.Connection, usuario:dict) -> list:
    """
    Consulta os agendamentos da instituição autenticada.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        entregas_instituicao (list): entregas encontradas.
    """

    with operacao_banco(conexao) as cursor:

        cursor.execute("""
            SELECT
                en.id_entrega,
                r.id_reserva,
                a.nome,
                e.nome_fantasia,
                en.data_agendada,
                en.data_conclusao,
                en.tipo_entrega,
                en.responsavel,
                en.status
            FROM REFUSE_ENTREGA en

            INNER JOIN REFUSE_RESERVA r
                ON r.id_reserva = en.id_reserva

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            INNER JOIN REFUSE_ALIMENTO a
                ON a.id_alimento = d.id_alimento

            INNER JOIN REFUSE_ESTABELECIMENTO e
                ON e.id_estabelecimento = d.id_estabelecimento

            WHERE r.id_instituicao = :id

            ORDER BY en.data_agendada DESC
        """, {"id": usuario["id_perfil"]})

        entregas = cursor.fetchall()

    if not entregas:
        print("\nVoce não possui entregas agendadas.")
        return []

    print("\n========== MINHAS ENTREGAS ==========")

    for entrega in entregas:
        print(
            f"\nID da entrega: {entrega[0]}"
            f"\nReserva: {entrega[1]}"
            f"\nAlimento: {entrega[2]}"
            f"\nEstabelecimento: {entrega[3]}"
            f"\nAgendamento: {entrega[4]}"
            f"\nConclusão: {entrega[5] or 'Pendente'}"
            f"\nTipo: {entrega[6]}"
            f"\nResponsável: {entrega[7] or 'Nao informado'}"
            f"\nStatus: {entrega[8]}"
        )

    return entregas


# ============================================================
# 15. ATUALIZAÇÃO DO STATUS DE ENTREGAS
# ============================================================
def atualizar_entrega(conexao:oracledb.Connection, usuario:dict):
    """
    Atualiza o andamento de uma entrega do estabelecimento.

    Ao concluir, registra a data de conclusão e finaliza
    automaticamente a reserva correspondente.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): estabelecimento autenticado.

    Returns:
        None: atualiza os registros no Oracle.
    """

    print("\n========== ATUALIZAR ENTREGA ==========")

    id_entrega = ler_opcao(
        "Informe o ID da entrega: ",
        1,
        999999999
    )

    print("\n1 - Em andamento")
    print("2 - Concluída")
    print("3 - Não realizada")

    opcao = ler_opcao("Novo status: ", 1, 3)

    if opcao == 1:
        novo_status = "EM_ANDAMENTO"

    elif opcao == 2:
        novo_status = "CONCLUIDA"

    else:
        novo_status = "NAO_REALIZADA"

    with operacao_banco(conexao, gravar=True) as cursor:

        cursor.execute("""
            SELECT
                en.id_reserva,
                en.status
            FROM REFUSE_ENTREGA en

            INNER JOIN REFUSE_RESERVA r
                ON r.id_reserva = en.id_reserva

            INNER JOIN REFUSE_DOACAO d
                ON d.id_doacao = r.id_doacao

            WHERE en.id_entrega = :id
            AND d.id_estabelecimento = :estabelecimento

            FOR UPDATE OF en.status
        """, {
            "id": id_entrega,
            "estabelecimento": usuario["id_perfil"]
        })

        entrega = cursor.fetchone()

        if entrega is None:
            raise ValueError(
                "Entrega não encontrada para este estabelecimento."
            )

        if entrega[1] not in ("AGENDADA", "EM_ANDAMENTO"):
            raise ValueError(
                "Esta entrega já foi finalizada."
            )

        if novo_status == "CONCLUIDA":

            cursor.execute("""
                UPDATE REFUSE_ENTREGA
                SET status = 'CONCLUIDA',
                    data_conclusao = SYSTIMESTAMP
                WHERE id_entrega = :id
            """, {"id": id_entrega})

            cursor.execute("""
                UPDATE REFUSE_RESERVA
                SET status = 'CONCLUIDA'
                WHERE id_reserva = :reserva
                AND status = 'APROVADA'
            """, {"reserva": entrega[0]})

        else:

            cursor.execute("""
                UPDATE REFUSE_ENTREGA
                SET status = :status
                WHERE id_entrega = :id
            """, {
                "status": novo_status,
                "id": id_entrega
            })

    print(f"\nEntrega atualizada: {novo_status}")


# ============================================================
# 16. TRATAMENTO DE ERROS DAS OPERAÇÕES
# ============================================================
def executar_acao(funcao:callable, *argumentos) -> object:
    """
    Executa uma funcionalidade com tratamento de erros.

    Args:
        funcao (callable): função que será executada.
        *argumentos: argumentos da funcionalidade.

    Returns:
        object | None: resultado da função, quando existente.
    """

    try:
        return funcao(*argumentos)

    except oracledb.IntegrityError as erro:
        print("\nErro de integridade no banco de dados.")
        print(
            "Verifique se os dados informados já existem "
            "ou se respeitam as restrições do cadastro."
        )
        print(f"Detalhes: {erro}")

    except oracledb.DatabaseError as erro:
        print("\nErro ao executar a operação no Oracle.")
        print(f"Detalhes: {erro}")

    except ValueError as erro:
        print(f"\nOperação não realizada: {erro}")

    except RuntimeError as erro:
        print(f"\nErro na operação: {erro}")

    except (TypeError, InvalidOperation) as erro:
        print(f"\nErro no processamento dos dados: {erro}")

    except Exception as erro:
        print("\nOcorreu um erro inesperado.")
        print(f"Detalhes: {erro}")

    return None


# ============================================================
# 17. MENU DO ESTABELECIMENTO
# ============================================================
def menu_estabelecimento(conexao:oracledb.Connection, usuario:dict):
    """
    Apresenta as funcionalidades disponíveis ao estabelecimento.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): estabelecimento autenticado.

    Returns:
        None: retorna ao menu inicial quando ocorre logout.
    """

    while True:

        print("\n")
        print("=" * 48)
        print("          REFUSE IT - ESTABELECIMENTO")
        print("=" * 48)

        print(f"Usuário: {usuario['nome']}")
        print("\n1 - Publicar nova doação")
        print("2 - Consultar minhas doações")
        print("3 - Consultar reservas recebidas")
        print("4 - Aprovar ou recusar reserva")
        print("5 - Consultar entregas")
        print("6 - Atualizar status de entrega")
        print("7 - Consultar catalogo de alimentos")
        print("8 - Cadastrar novo alimento")
        print("0 - Logout")

        opcao = ler_opcao("\nEscolha uma opção: ", 0, 8)

        match opcao:

            case 1:
                executar_acao(
                    publicar_doacao,
                    conexao,
                    usuario
                )

            case 2:
                executar_acao(
                    listar_minhas_doacoes,
                    conexao,
                    usuario
                )

            case 3:
                executar_acao(
                    listar_reservas_estabelecimento,
                    conexao,
                    usuario
                )

            case 4:
                executar_acao(
                    processar_reserva,
                    conexao,
                    usuario
                )

            case 5:
                executar_acao(
                    listar_entregas_estabelecimento,
                    conexao,
                    usuario
                )

            case 6:
                executar_acao(
                    atualizar_entrega,
                    conexao,
                    usuario
                )

            case 7:
                executar_acao(
                    listar_alimentos,
                    conexao
                )

            case 8:
                executar_acao(
                    cadastrar_alimento,
                    conexao
                )

            case 0:
                print("\nLogout realizado com sucesso!")
                print("Retornando ao menu inicial...")
                return


# ============================================================
# 18. MENU DA INSTITUIÇÃO
# ============================================================
def menu_instituicao(conexao:oracledb.Connection, usuario:dict):
    """
    Apresenta as funcionalidades disponíveis a instituição social.

    Args:
        conexao (oracledb.Connection): conexão ativa.
        usuario (dict): instituição autenticada.

    Returns:
        None: retorna ao menu inicial quando ocorre logout.
    """

    while True:

        print("\n")
        print("=" * 48)
        print("             REFUSE IT - INSTITUIÇÃO")
        print("=" * 48)

        print(f"Usuário: {usuario['nome']}")
        print("\n1 - Consultar estabelecimentos e doações")
        print("2 - Solicitar reserva de alimento")
        print("3 - Consultar minhas reservas")
        print("4 - Cancelar reserva")
        print("5 - Agendar entrega ou retirada")
        print("6 - Consultar minhas entregas")
        print("7 - Consultar catalogo de alimentos")
        print("0 - Logout")

        opcao = ler_opcao("\nEscolha uma opção: ", 0, 7)

        match opcao:

            case 1:
                executar_acao(
                    menu_consultar_doacoes,
                    conexao
                )

            case 2:
                executar_acao(
                    solicitar_reserva,
                    conexao,
                    usuario
                )

            case 3:
                executar_acao(
                    listar_minhas_reservas,
                    conexao,
                    usuario
                )

            case 4:
                executar_acao(
                    cancelar_reserva,
                    conexao,
                    usuario
                )

            case 5:
                executar_acao(
                    agendar_entrega,
                    conexao,
                    usuario
                )

            case 6:
                executar_acao(
                    listar_entregas_instituicao,
                    conexao,
                    usuario
                )

            case 7:
                executar_acao(
                    listar_alimentos,
                    conexao
                )

            case 0:
                print("\nLogout realizado com sucesso!")
                print("Retornando ao menu inicial...")
                return


# ============================================================
# 19. MENU PRINCIPAL E AUTENTICAÇÃO
# ============================================================
def menu_principal(conexao:oracledb.Connection):
    """
    Controla o fluxo principal de autenticação e navegação.

    Permite cadastrar usuários, realizar login, acessar
    os menus por perfil e realizar logout.

    Args:
        conexao (oracledb.Connection): conexão ativa.

    Returns:
        None: encerra quando o usuário escolhe sair.
    """

    while True:

        print("\n")
        print("=" * 48)
        print("                  REFUSE IT")
        print("       PLATAFORMA DE REDISTRIBUIÇÃO")
        print("=" * 48)

        print("\n1 - Login")
        print("2 - Cadastrar usuário")
        print("0 - Sair do programa")

        opcao = ler_opcao("\nEscolha uma opção: ", 0, 2)

        match opcao:

            case 1:
                usuario = executar_acao(
                    realizar_login,
                    conexao
                )

                if usuario is None:
                    continue

                if usuario["tipo"] == "DOADOR":

                    menu_estabelecimento(
                        conexao,
                        usuario
                    )

                elif usuario["tipo"] == "INSTITUICAO":

                    menu_instituicao(
                        conexao,
                        usuario
                    )

            case 2:
                executar_acao(
                    cadastrar_usuario,
                    conexao
                )

            case 0:
                print("\nObrigado por utilizar o Refuse It!")
                print("Encerrando o programa...")
                break


# ============================================================
# 20. EXECUÇÃO PRINCIPAL
# ============================================================
def main():
    """
    Inicializa o sistema e controla o ciclo de vida da conexão.

    A conexão é estabelecida antes da exibição dos menus.
    Existe somente uma conexão durante toda a execução.

    Returns:
        None: encerra o programa e fecha a conexão no finally.
    """

    conexao = None

    try:

        print("=" * 48)
        print("          INICIALIZANDO REFUSE IT")
        print("=" * 48)

        print("\nEstabelecendo conexão com Oracle...")

        conexao = obter_conexao()

        print("Conexão estabelecida com sucesso!")

        menu_principal(conexao)

    except KeyboardInterrupt:
        print("\n\nExecução interrompida pelo usuário.")

    except RuntimeError as erro:
        print(f"\nErro de configuração: {erro}")

    except oracledb.DatabaseError as erro:
        print("\nNão foi possível estabelecer ou manter a conexão.")
        print(f"Detalhes: {erro}")

    except Exception as erro:
        print("\nOcorreu um erro fatal no programa.")
        print(f"Detalhes: {erro}")

    finally:

        if conexao is not None:

            try:
                conexao.close()
                print("\nConexão com Oracle encerrada com sucesso.")

            except oracledb.DatabaseError as erro:
                print("\nErro ao encerrar a conexão.")
                print(f"Detalhes: {erro}")

        print("\nSistema Refuse It finalizado.")


# ============================================================
# 21. INÍCIO DA APLICAÇÃO
# ============================================================
if __name__ == "__main__":
    main()

