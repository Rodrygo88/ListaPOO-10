import json
from pathlib import Path

from modelo import Cliente, Categoria, Produto, Venda, VendaItem


class DAO:
    classe = None
    arquivo = None

    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else Path(__file__).parent / "dados" / self.arquivo
        self.dados = {}
        self.proximo_id = 1
        self.abrir()

    def inserir(self, *valores):
        objeto = self.classe(self.proximo_id, *valores)
        return self.inserir_objeto(objeto)

    def inserir_objeto(self, objeto):
        objeto.set_id(self.proximo_id)
        self.dados[self.proximo_id] = objeto
        self.proximo_id += 1
        self.salvar()
        return objeto

    def listar(self):
        return list(self.dados.values())

    def buscar(self, id):
        return self.dados.get(id)

    listar_id = buscar

    def atualizar(self, id, *valores):
        if id not in self.dados:
            return False
        self.dados[id] = self.classe(id, *valores)
        self.salvar()
        return True

    def excluir(self, id):
        removido = self.dados.pop(id, None) is not None
        if removido:
            self.salvar()
        return removido

    def abrir(self):
        if not self.caminho.exists():
            return
        try:
            with self.caminho.open("r", encoding="utf-8") as arquivo:
                registros = json.load(arquivo)
            if not isinstance(registros, list):
                raise ValueError("O arquivo deve conter uma lista JSON.")
            self.dados = {item["id"]: self.classe.de_dicionario(item) for item in registros}
            self.proximo_id = max(self.dados, default=0) + 1
        except (json.JSONDecodeError, KeyError, TypeError) as erro:
            raise ValueError(f"Não foi possível ler {self.caminho}: {erro}") from erro

    def salvar(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = self.caminho.with_suffix(self.caminho.suffix + ".tmp")
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump([obj.to_dict() for obj in self.listar()], arquivo,
                      ensure_ascii=False, indent=2)
        temporario.replace(self.caminho)

    Inserir = inserir
    Listar = listar
    Listar_Id = listar_id
    Atualizar = atualizar
    Excluir = excluir
    Abrir = abrir
    Salvar = salvar


class ClienteDAO(DAO):
    classe, arquivo = Cliente, "clientes.json"


class CategoriaDAO(DAO):
    classe, arquivo = Categoria, "categorias.json"


class ProdutoDAO(DAO):
    classe, arquivo = Produto, "produtos.json"


class VendaDAO(DAO):
    classe, arquivo = Venda, "vendas.json"


class VendaItemDAO(DAO):
    classe, arquivo = VendaItem, "venda_itens.json"
