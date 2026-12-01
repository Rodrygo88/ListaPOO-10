from datetime import datetime

from dao import ClienteDAO, CategoriaDAO, ProdutoDAO, VendaDAO, VendaItemDAO
from modelo import Cliente, Categoria, Produto


class Servico:
    def __init__(self):
        self.clientes = ClienteDAO()
        self.categorias = CategoriaDAO()
        self.produtos = ProdutoDAO()
        self.vendas = VendaDAO()
        self.itens_venda = VendaItemDAO()
        admin = next((c for c in self.listar_clientes()
                      if c.email.casefold() == "admin"), None)
        if admin is None:
            self.clientes.inserir_objeto(Cliente(0, "Admin", "Admin", "1234"))
        elif admin.senha != "1234":
            self.clientes.atualizar(admin.id, "Admin", "Admin", "1234")

    def inserir_cliente(self, nome, email, senha):
        email = email.strip()
        if not nome.strip() or not email or not senha:
            raise ValueError("Nome, e-mail e senha são obrigatórios.")
        if any(c.email.casefold() == email.casefold() for c in self.listar_clientes()):
            raise ValueError("Já existe um cliente com esse e-mail.")
        return self.clientes.inserir_objeto(Cliente(0, nome.strip(), email, senha))

    cadastrar_cliente = inserir_cliente

    def autenticar(self, email, senha):
        email = email.strip().casefold()
        if not email or not senha:
            return None
        return next((c for c in self.listar_clientes()
                     if c.email.casefold() == email and c.senha == senha), None)

    def listar_clientes(self):
        return self.clientes.listar()

    def listar_id_cliente(self, id):
        return self.clientes.buscar(id)

    def atualizar_cliente(self, id, nome, email):
        cliente = self.listar_id_cliente(id)
        if cliente is None:
            return False
        email = email.strip()
        if any(c.id != id and c.email.casefold() == email.casefold()
               for c in self.listar_clientes()):
            raise ValueError("Já existe um cliente com esse e-mail.")
        return self.clientes.atualizar(id, nome, email, cliente.senha)

    def excluir_cliente(self, id):
        return self.clientes.excluir(id)

    def inserir_categoria(self, nome):
        return self.categorias.inserir_objeto(Categoria(0, nome))

    cadastrar_categoria = inserir_categoria

    def listar_categorias(self):
        return self.categorias.listar()

    def listar_id_categoria(self, id):
        return self.categorias.buscar(id)

    def atualizar_categoria(self, id, nome):
        return self.categorias.atualizar(id, nome)

    def excluir_categoria(self, id):
        if any(p.categoria_id == id for p in self.produtos.listar()):
            raise ValueError("A categoria possui produtos cadastrados.")
        return self.categorias.excluir(id)

    def inserir_produto(self, nome, preco, estoque, categoria_id):
        self._validar_produto(preco, estoque, categoria_id)
        return self.produtos.inserir_objeto(
            Produto(0, nome, preco, estoque, categoria_id))

    cadastrar_produto = inserir_produto

    def listar_produtos(self):
        return self.produtos.listar()

    def listar_id_produto(self, id):
        return self.produtos.buscar(id)

    def atualizar_produto(self, id, nome, preco, estoque, categoria_id):
        self._validar_produto(preco, estoque, categoria_id)
        return self.produtos.atualizar(id, nome, preco, estoque, categoria_id)

    def excluir_produto(self, id):
        return self.produtos.excluir(id)

    def reajustar_produtos(self, percentual):
        percentual = float(percentual)
        if percentual <= -100:
            raise ValueError("O percentual não pode reduzir o preço a zero ou menos.")
        fator = 1 + percentual / 100
        for produto in self.produtos.listar():
            self.produtos.atualizar(
                produto.id, produto.nome, round(produto.preco * fator, 2),
                produto.estoque, produto.categoria_id)
        return self.produtos.listar()

    def ajustar_estoque(self, produto_id, quantidade):
        produto = self.listar_id_produto(produto_id)
        if produto is None:
            raise ValueError("Produto não encontrado.")
        novo_estoque = produto.estoque + quantidade
        if novo_estoque < 0:
            raise ValueError("Estoque não pode ficar negativo.")
        return self.atualizar_produto(produto.id, produto.nome, produto.preco,
                                      novo_estoque, produto.categoria_id)

    def comprar_carrinho(self, cliente_id, carrinho):
        if self.listar_id_cliente(cliente_id) is None:
            raise ValueError("Cliente não encontrado.")
        if not carrinho:
            raise ValueError("O carrinho está vazio.")

        itens = []
        for produto_id, quantidade in carrinho.items():
            produto = self.listar_id_produto(produto_id)
            if produto is None:
                raise ValueError(f"Produto {produto_id} não encontrado.")
            if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 1:
                raise ValueError("A quantidade dos produtos deve ser um número positivo.")
            if quantidade > produto.estoque:
                raise ValueError(f"Estoque insuficiente para {produto.nome}.")
            itens.append((produto, quantidade))

        total = round(sum(produto.preco * quantidade for produto, quantidade in itens), 2)
        data = datetime.now().strftime("%d/%m/%Y %H:%M")
        venda = self.vendas.inserir(cliente_id, data, total)
        for produto, quantidade in itens:
            self.itens_venda.inserir(venda.id, produto.id, quantidade, produto.preco)
            self.produtos.atualizar(
                produto.id, produto.nome, produto.preco,
                produto.estoque - quantidade, produto.categoria_id)
        return venda

    def listar_vendas(self):
        return self.vendas.listar()

    def listar_compras_cliente(self, cliente_id):
        return [v for v in self.listar_vendas() if v.cliente_id == cliente_id]

    def listar_itens_venda(self, venda_id):
        return [i for i in self.itens_venda.listar() if i.venda_id == venda_id]

    def _validar_produto(self, preco, estoque, categoria_id):
        if self.listar_id_categoria(categoria_id) is None:
            raise ValueError("Categoria não encontrada.")
        if preco < 0 or estoque < 0:
            raise ValueError("Preço e estoque devem ser positivos.")
