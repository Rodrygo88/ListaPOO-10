from servico import Servico


def ler_id(texto="ID: "):
    return int(input(texto))


def ler_preco(texto="Preço: R$ "):
    return float(input(texto).replace(",", "."))


def mostrar_lista(titulo, itens):
    print(f"\n{titulo}")
    if not itens:
        print("Nenhum registro cadastrado.")
    for item in itens:
        print(item)


def executar():
    sistema = Servico()
    while True:
        print("\n=== Sistema de Comércio ===")
        print("1. Inserir cliente       2. Listar clientes")
        print("3. Inserir categoria     4. Listar categorias")
        print("5. Inserir produto       6. Listar produtos")
        print("7. Atualizar cadastro    8. Excluir cadastro")
        print("9. Reajustar preços      10. Ajustar estoque")
        print("0. Sair")
        opcao = input("Escolha: ").strip()

        try:
            if opcao == "1":
                sistema.inserir_cliente(
                    input("Nome: "), input("E-mail: "), input("Senha: "))
                print("Cliente cadastrado.")
            elif opcao == "2":
                mostrar_lista("Clientes", sistema.listar_clientes())
            elif opcao == "3":
                sistema.inserir_categoria(input("Nome da categoria: "))
                print("Categoria cadastrada.")
            elif opcao == "4":
                mostrar_lista("Categorias", sistema.listar_categorias())
            elif opcao == "5":
                nome = input("Nome do produto: ")
                preco = ler_preco()
                estoque = int(input("Estoque inicial: "))
                categoria_id = ler_id("ID da categoria: ")
                sistema.inserir_produto(nome, preco, estoque, categoria_id)
                print("Produto cadastrado.")
            elif opcao == "6":
                mostrar_lista("Produtos", sistema.listar_produtos())
            elif opcao == "7":
                _atualizar(sistema)
            elif opcao == "8":
                _excluir(sistema)
            elif opcao == "9":
                percentual = float(input("Percentual (ex.: 10 ou -5): ").replace(",", "."))
                sistema.reajustar_produtos(percentual)
                print("Preços dos produtos atualizados.")
            elif opcao == "10":
                sistema.ajustar_estoque(
                    ler_id("ID do produto: "),
                    int(input("Quantidade (use negativo para retirar): ")))
                print("Estoque atualizado.")
            elif opcao == "0":
                print("Até logo!")
                break
            else:
                print("Opção inválida.")
        except ValueError as erro:
            print(f"Erro: {erro}")


def _atualizar(sistema):
    tipo = input("Atualizar (cliente/categoria/produto): ").strip().lower()
    id = ler_id()
    if tipo == "cliente":
        atualizado = sistema.atualizar_cliente(
            id, input("Novo nome: "), input("Novo e-mail: "))
    elif tipo == "categoria":
        atualizado = sistema.atualizar_categoria(id, input("Novo nome: "))
    elif tipo == "produto":
        atualizado = sistema.atualizar_produto(
            id, input("Novo nome: "), ler_preco("Novo preço: R$ "),
            int(input("Novo estoque: ")), ler_id("ID da categoria: "))
    else:
        print("Tipo inválido.")
        return
    print("Cadastro atualizado." if atualizado else "ID não encontrado.")


def _excluir(sistema):
    tipo = input("Excluir (cliente/categoria/produto): ").strip().lower()
    id = ler_id()
    operacoes = {
        "cliente": sistema.excluir_cliente,
        "categoria": sistema.excluir_categoria,
        "produto": sistema.excluir_produto,
    }
    if tipo not in operacoes:
        print("Tipo inválido.")
        return
    removido = operacoes[tipo](id)
    print("Cadastro excluído." if removido else "ID não encontrado.")
