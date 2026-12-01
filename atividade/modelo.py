class Modelo:
    def para_dicionario(self):
        return dict(vars(self))

    @classmethod
    def de_dicionario(cls, dados):
        return cls(**dados)


class Cliente(Modelo):
    def __init__(self, id, nome, email, senha=""):
        self.id, self.nome, self.email, self.senha = id, nome, email, senha

    def get_id(self): return self.id
    def set_id(self, valor): self.id = valor
    def get_nome(self): return self.nome
    def set_nome(self, valor): self.nome = valor
    def get_email(self): return self.email
    def set_email(self, valor): self.email = valor
    def get_senha(self): return self.senha
    def set_senha(self, valor): self.senha = valor
    to_dict = Modelo.para_dicionario
    from_dict = Modelo.de_dicionario

    def __str__(self):
        return f"{self.id} - {self.nome} ({self.email})"


class Categoria(Modelo):
    def __init__(self, id, nome):
        self.id, self.nome = id, nome

    def get_id(self): return self.id
    def set_id(self, valor): self.id = valor
    def get_nome(self): return self.nome
    def set_nome(self, valor): self.nome = valor
    to_dict = Modelo.para_dicionario
    from_dict = Modelo.de_dicionario

    def __str__(self):
        return f"{self.id} - {self.nome}"


class Produto(Modelo):
    def __init__(self, id, nome, preco, estoque, categoria_id):
        self.id, self.nome, self.preco = id, nome, preco
        self.estoque, self.categoria_id = estoque, categoria_id

    def get_id(self): return self.id
    def set_id(self, valor): self.id = valor
    def get_nome(self): return self.nome
    def set_nome(self, valor): self.nome = valor
    def get_preco(self): return self.preco
    def set_preco(self, valor): self.preco = valor
    def get_estoque(self): return self.estoque
    def set_estoque(self, valor): self.estoque = valor
    def get_categoria_id(self): return self.categoria_id
    def set_categoria_id(self, valor): self.categoria_id = valor
    to_dict = Modelo.para_dicionario
    from_dict = Modelo.de_dicionario

    def __str__(self):
        return (f"{self.id} - {self.nome} | R$ {self.preco:.2f} | "
                f"Estoque: {self.estoque} | Categoria: {self.categoria_id}")


class Venda(Modelo):
    def __init__(self, id, cliente_id, data, total=0.0):
        self.id, self.cliente_id, self.data, self.total = id, cliente_id, data, total

    def get_id(self): return self.id
    def set_id(self, valor): self.id = valor
    def get_cliente_id(self): return self.cliente_id
    def set_cliente_id(self, valor): self.cliente_id = valor
    def get_data(self): return self.data
    def set_data(self, valor): self.data = valor
    def get_total(self): return self.total
    def set_total(self, valor): self.total = valor
    to_dict = Modelo.para_dicionario
    from_dict = Modelo.de_dicionario

    def __str__(self):
        return f"Venda {self.id} | Cliente: {self.cliente_id} | {self.data} | R$ {self.total:.2f}"


class VendaItem(Modelo):
    def __init__(self, id, venda_id, produto_id, quantidade, preco_unitario):
        self.id, self.venda_id, self.produto_id = id, venda_id, produto_id
        self.quantidade, self.preco_unitario = quantidade, preco_unitario

    def get_id(self): return self.id
    def set_id(self, valor): self.id = valor
    def get_venda_id(self): return self.venda_id
    def set_venda_id(self, valor): self.venda_id = valor
    def get_produto_id(self): return self.produto_id
    def set_produto_id(self, valor): self.produto_id = valor
    def get_quantidade(self): return self.quantidade
    def set_quantidade(self, valor): self.quantidade = valor
    def get_preco_unitario(self): return self.preco_unitario
    def set_preco_unitario(self, valor): self.preco_unitario = valor
    to_dict = Modelo.para_dicionario
    from_dict = Modelo.de_dicionario

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario

    def __str__(self):
        return (f"Item {self.id} | Venda: {self.venda_id} | Produto: {self.produto_id} | "
                f"Quantidade: {self.quantidade} | Subtotal: R$ {self.subtotal:.2f}")
