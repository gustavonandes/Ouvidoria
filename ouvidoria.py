#Faculdade:Unifacisa:
#Curso:Ciências da computação:
#Projeto de ouvidoria:
#Grupo:Gustavo Fernandes Apolinario:
#Matricula:2615130033:

import mysql.connector

# Inicia a conexão com o banco de dados
def criarConexao(endereco, usuario, senha, bancodedados):
    try:
        return mysql.connector.connect(
            host=endereco,
            user=usuario,
            password=senha,
            database=bancodedados
        )
    except mysql.connector.Error as err:
        print(f"Erro ao conectar ao banco de dados: {err}")
        return None

# Encerra a conexão com o banco de dados
def encerrarConexao(connection):
    if connection:
        connection.close()

# Insere dados no banco de dados
def insertNoBancoDados(connection, sql, dados):
    try:
        cursor = connection.cursor(prepared=True)
        cursor.execute(sql, dados)
        connection.commit()
        id = cursor.lastrowid
    except mysql.connector.Error as err:
        print(f"Erro ao inserir no banco de dados: {err}")
        connection.rollback()
        return None
    finally:
        cursor.close()
    return id

# Lista dados do banco de dados com tratamento de exceções
def listarBancoDados(connection, sql, params=None):
    try:
        cursor = connection.cursor(prepared=True)
        if params is None:
            cursor.execute(sql)
        else:
            cursor.execute(sql, params)
        results = cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Erro ao listar do banco de dados: {err}")
        return []
    finally:
        cursor.close()
    return results

# Atualiza dados no banco de dados com tratamento de exceções
def atualizarBancoDados(connection, sql, dados):
    try:
        cursor = connection.cursor(prepared=True)
        cursor.execute(sql, dados)
        connection.commit()
        linhasAfetadas = cursor.rowcount
    except mysql.connector.Error as err:
        print(f"Erro ao atualizar o banco de dados: {err}")
        connection.rollback()
        return 0
    finally:
        cursor.close()
    return linhasAfetadas

# Exclui dados no banco de dados com tratamento de exceções
def excluirBancoDados(connection, sql, dados):
    try:
        cursor = connection.cursor(prepared=True)
        cursor.execute(sql, dados)
        connection.commit()
        linhasAfetadas = cursor.rowcount
    except mysql.connector.Error as err:
        print(f"Erro ao excluir do banco de dados: {err}")
        connection.rollback()
        return 0
    finally:
        cursor.close()
    return linhasAfetadas


# Conexão com o banco de dados
connection = criarConexao("localhost", "root", "", "ouvidoria")

if connection is None:
    print("Não foi possível conectar ao banco de dados. Encerrando sistema.")
    exit()

# Loop principal do programa
while True:
    print("\nSistema de Ouvidoria")
    print("1 - Listar reclamações")
    print("2 - Registrar nova reclamação")
    print("3 - Pesquisar reclamação pelo código")
    print("4 - Atualizar reclamação")
    print("5 - Remover reclamação pelo código")
    print("6 - Quantidade total de reclamações")
    print("7 - Sair")

    # Leitura da escolha do usuário
    opcao = input("Escolha uma opção: ")

    # Listar reclamações op.1
    if opcao == "1":
        resultados = listarBancoDados(connection, "SELECT id, texto FROM reclamacoes")
        if len(resultados) == 0:
            print("\nNenhuma reclamação cadastrada.\n")
        else:
            print("\nLista de Reclamações cadastradas:")
            for linha in resultados:
                print(f"Código {linha[0]}: {linha[1]}")
            print()

    # Registrar nova reclamação op.2
    elif opcao == "2":
        texto = input("\nDigite a reclamação: ")
        if texto != "":
            id_inserido = insertNoBancoDados(connection, "INSERT INTO reclamacoes (texto) VALUES (?)", (texto,))
            if id_inserido:
                print(f"Reclamação registrada com sucesso! Código: {id_inserido}\n")
        else:
            print("A reclamação não pode ser vazia.\n")

    # Pesquisar reclamação pelo código op.3
    elif opcao == "3":
        entrada = input("\nDigite o código da reclamação: ")
        if entrada.isdigit():
            resultados = listarBancoDados(connection, "SELECT id, texto FROM reclamacoes WHERE id = ?", (int(entrada),))
            if len(resultados) == 0:
                print("Nenhuma reclamação encontrada com esse código.\n")
            else:
                print(f"Código {resultados[0][0]}: {resultados[0][1]}\n")
        else:
            print("Entrada inválida. Digite um número.\n")

    # Atualizar reclamação op.4
    elif opcao == "4":
        entrada = input("\nDigite o código da reclamação que deseja atualizar: ")
        if entrada.isdigit():
            resultados = listarBancoDados(connection, "SELECT id, texto FROM reclamacoes WHERE id = ?", (int(entrada),))
            if len(resultados) == 0:
                print("Nenhuma reclamação encontrada com esse código.\n")
            else:
                print(f"Reclamação atual: {resultados[0][1]}")
                novo_texto = input("Digite o novo texto: ")
                if novo_texto != "":
                    linhas = atualizarBancoDados(connection, "UPDATE reclamacoes SET texto = ? WHERE id = ?", (novo_texto, int(entrada)))
                    if linhas > 0:
                        print("Reclamação atualizada com sucesso!\n")
                    else:
                        print("Não foi possível atualizar.\n")
                else:
                    print("O texto não pode ser vazio.\n")
        else:
            print("Entrada inválida. Digite um número.\n")

    # Remover reclamação pelo código op.5
    elif opcao == "5":
        entrada = input("\nDigite o código da reclamação que deseja remover: ")
        if entrada.isdigit():
            resultados = listarBancoDados(connection, "SELECT id, texto FROM reclamacoes WHERE id = ?", (int(entrada),))
            if len(resultados) == 0:
                print("Nenhuma reclamação encontrada com esse código.\n")
            else:
                print(f"Reclamação a remover: {resultados[0][1]}")
                confirmacao = input("Confirma a remoção? (s/n): ")
                if confirmacao.lower() == "s":
                    linhas = excluirBancoDados(connection, "DELETE FROM reclamacoes WHERE id = ?", (int(entrada),))
                    if linhas > 0:
                        print("Reclamação removida com sucesso!\n")
                    else:
                        print("Não foi possível remover.\n")
                else:
                    print("Remoção cancelada.\n")
        else:
            print("Entrada inválida. Digite um número.\n")

    # Quantidade total de reclamações op.6
    elif opcao == "6":
        resultados = listarBancoDados(connection, "SELECT COUNT(*) FROM reclamacoes")
        total = resultados[0][0] if resultados else 0
        print(f"\nTotal de reclamações cadastradas: {total}\n")

    # Encerrando sistema op.7
    elif opcao == "7":
        encerrarConexao(connection)
        print("Sistema encerrado!")
        break

    # Opção inválida
    else:
        print("Opção inválida. Tente novamente.\n")
