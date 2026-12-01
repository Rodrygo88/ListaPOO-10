import streamlit as st

from servico import Servico


class IndexUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def main(self):
        st.set_page_config(page_title="Comércio Eletrônico", page_icon="🛒", layout="wide")
        st.sidebar.title("Sistema de comércio")
        cliente_id = st.session_state.get("cliente_id")
        cliente = self.servico.listar_id_cliente(cliente_id) if cliente_id else None
        if cliente is None:
            st.session_state.pop("cliente_id", None)
            st.session_state.pop("carrinho", None)
            paginas = {"Entrar no sistema": "entrar", "Abrir conta": "conta"}
            destino = paginas[st.sidebar.radio("Menu", list(paginas))]
            if destino == "entrar":
                self._entrar()
            else:
                self._abrir_conta()
            return

        admin = cliente.email.casefold() == "admin"
        st.sidebar.write(f"{cliente.nome} ({'Admin' if admin else 'Cliente'})")
        if st.sidebar.button("Sair do sistema"):
            st.session_state.pop("cliente_id", None)
            st.session_state.pop("carrinho", None)
            st.rerun()

        if admin:
            paginas = {
                "Manter clientes": "clientes",
                "Manter categorias": "categorias",
                "Manter produtos": "produtos",
                "Reajustar preços": "reajuste",
                "Listar as vendas": "vendas",
            }
        else:
            st.session_state.setdefault("carrinho", {})
            paginas = {
                "Listar produtos": "produtos_loja",
                "Visualizar o carrinho": "carrinho",
                "Listar minhas compras": "compras",
            }
        destino = paginas[st.sidebar.radio("Menu", list(paginas))]

        if destino == "clientes":
            ManterClienteUI(self.servico).exibir()
        elif destino == "categorias":
            ManterCategoriaUI(self.servico).exibir()
        elif destino == "produtos":
            ManterProdutoUI(self.servico).exibir()
        elif destino == "reajuste":
            ReajustarProdutoUI(self.servico).exibir()
        elif destino == "vendas":
            _exibir_vendas(self.servico, self.servico.listar_vendas(), admin=True)
        elif destino == "produtos_loja":
            ListarProdutosUI(self.servico).exibir()
        elif destino == "carrinho":
            CarrinhoUI(self.servico).exibir(cliente)
        else:
            vendas = self.servico.listar_compras_cliente(cliente.id)
            _exibir_vendas(self.servico, vendas)

    def _entrar(self):
        st.title("Entrar no sistema")
        with st.form("entrar"):
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")
            enviado = st.form_submit_button("Entrar")
        if enviado:
            cliente = self.servico.autenticar(email, senha)
            if cliente is None:
                st.error("E-mail ou senha inválidos.")
            else:
                st.session_state["cliente_id"] = cliente.id
                st.rerun()

    def _abrir_conta(self):
        st.title("Abrir conta")
        with st.form("abrir_conta"):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")
            enviado = st.form_submit_button("Cadastrar")
        if enviado:
            if not nome.strip() or not email.strip() or not senha:
                st.error("Preencha o nome, o e-mail e a senha.")
            else:
                try:
                    self.servico.inserir_cliente(nome.strip(), email.strip(), senha)
                    st.success("Conta cadastrada. Entre no sistema para continuar.")
                except ValueError as erro:
                    st.error(str(erro))


class ManterClienteUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter clientes")
        clientes = self.servico.listar_clientes()
        _mostrar_registros(clientes, lambda c: {
            "ID": c.id, "Nome": c.nome, "E-mail": c.email
        })

        with st.expander("Inserir cliente", expanded=not clientes):
            with st.form("inserir_cliente", clear_on_submit=True):
                nome = st.text_input("Nome")
                email = st.text_input("E-mail")
                senha = st.text_input("Senha", type="password")
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip() or not email.strip() or not senha:
                    st.error("Preencha o nome, o e-mail e a senha.")
                else:
                    try:
                        self.servico.inserir_cliente(nome.strip(), email.strip(), senha)
                        st.success("Cliente cadastrado.")
                        st.rerun()
                    except ValueError as erro:
                        st.error(str(erro))

        if clientes:
            ids = [c.id for c in clientes]
            por_id = {c.id: c for c in clientes}
            with st.expander("Atualizar cliente"):
                id_cliente = st.selectbox("Cliente", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="cliente_atualizar")
                cliente = por_id[id_cliente]
                with st.form("atualizar_cliente"):
                    nome = st.text_input("Nome", value=cliente.nome)
                    email = st.text_input("E-mail", value=cliente.email)
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip() or not email.strip():
                        st.error("Preencha o nome e o e-mail.")
                    else:
                        try:
                            if self.servico.atualizar_cliente(id_cliente, nome.strip(), email.strip()):
                                st.success("Cliente atualizado.")
                                st.rerun()
                            else:
                                st.error("Cliente não encontrado.")
                        except ValueError as erro:
                            st.error(str(erro))

            with st.expander("Excluir cliente"):
                id_cliente = st.selectbox("Cliente para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="cliente_excluir")
                if st.button("Excluir cliente", type="secondary"):
                    if self.servico.excluir_cliente(id_cliente):
                        st.success("Cliente excluído.")
                        st.rerun()
                    else:
                        st.error("Cliente não encontrado.")


class ManterCategoriaUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter categorias")
        categorias = self.servico.listar_categorias()
        _mostrar_registros(categorias)

        with st.expander("Inserir categoria", expanded=not categorias):
            with st.form("inserir_categoria", clear_on_submit=True):
                nome = st.text_input("Nome da categoria")
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip():
                    st.error("Informe o nome da categoria.")
                else:
                    self.servico.inserir_categoria(nome.strip())
                    st.success("Categoria cadastrada.")
                    st.rerun()

        if categorias:
            ids = [c.id for c in categorias]
            por_id = {c.id: c for c in categorias}
            with st.expander("Atualizar categoria"):
                id_categoria = st.selectbox("Categoria", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="categoria_atualizar")
                with st.form("atualizar_categoria"):
                    nome = st.text_input("Nome", value=por_id[id_categoria].nome)
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip():
                        st.error("Informe o nome da categoria.")
                    elif self.servico.atualizar_categoria(id_categoria, nome.strip()):
                        st.success("Categoria atualizada.")
                        st.rerun()
                    else:
                        st.error("Categoria não encontrada.")

            with st.expander("Excluir categoria"):
                id_categoria = st.selectbox("Categoria para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="categoria_excluir")
                if st.button("Excluir categoria", type="secondary"):
                    try:
                        if self.servico.excluir_categoria(id_categoria):
                            st.success("Categoria excluída.")
                            st.rerun()
                        else:
                            st.error("Categoria não encontrada.")
                    except ValueError as erro:
                        st.error(str(erro))


class ManterProdutoUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter produtos")
        produtos = self.servico.listar_produtos()
        categorias = self.servico.listar_categorias()
        nomes_categoria = {c.id: c.nome for c in categorias}
        _mostrar_registros(produtos, lambda p: {
            "ID": p.id,
            "Nome": p.nome,
            "Preço (R$)": f"{p.preco:.2f}",
            "Estoque": p.estoque,
            "Categoria": nomes_categoria.get(p.categoria_id, f"ID {p.categoria_id}"),
        })

        if not categorias:
            st.info("Cadastre uma categoria antes de inserir produtos.")
            return

        categoria_ids = [c.id for c in categorias]
        categoria_label = lambda i: nomes_categoria[i]
        with st.expander("Inserir produto", expanded=not produtos):
            with st.form("inserir_produto", clear_on_submit=True):
                nome = st.text_input("Nome do produto")
                preco = st.number_input("Preço (R$)", min_value=0.0, step=0.5, format="%.2f")
                estoque = st.number_input("Estoque inicial", min_value=0, step=1)
                categoria_id = st.selectbox("Categoria", categoria_ids, format_func=categoria_label)
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip():
                    st.error("Informe o nome do produto.")
                else:
                    self.servico.inserir_produto(nome.strip(), preco, int(estoque), categoria_id)
                    st.success("Produto cadastrado.")
                    st.rerun()

        if produtos:
            ids = [p.id for p in produtos]
            por_id = {p.id: p for p in produtos}
            with st.expander("Atualizar produto"):
                id_produto = st.selectbox("Produto", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="produto_atualizar")
                produto = por_id[id_produto]
                with st.form("atualizar_produto"):
                    nome = st.text_input("Nome", value=produto.nome)
                    preco = st.number_input("Preço (R$)", min_value=0.0, value=float(produto.preco), step=0.5, format="%.2f")
                    estoque = st.number_input("Estoque", min_value=0, value=int(produto.estoque), step=1)
                    indice = categoria_ids.index(produto.categoria_id) if produto.categoria_id in categoria_ids else 0
                    categoria_id = st.selectbox("Categoria", categoria_ids, index=indice,
                                                format_func=categoria_label, key="produto_categoria_editar")
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip():
                        st.error("Informe o nome do produto.")
                    elif self.servico.atualizar_produto(id_produto, nome.strip(), preco, int(estoque), categoria_id):
                        st.success("Produto atualizado.")
                        st.rerun()
                    else:
                        st.error("Produto não encontrado.")

            with st.expander("Excluir produto"):
                id_produto = st.selectbox("Produto para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="produto_excluir")
                if st.button("Excluir produto", type="secondary"):
                    if self.servico.excluir_produto(id_produto):
                        st.success("Produto excluído.")
                        st.rerun()
                    else:
                        st.error("Produto não encontrado.")


class ReajustarProdutoUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Reajustar preços dos produtos")
        produtos = self.servico.listar_produtos()
        if not produtos:
            st.info("Não há produtos cadastrados para reajustar.")
            return

        percentual = st.number_input(
            "Percentual (negativo para promoção)", value=0.0, step=1.0,
            help="Por exemplo, 10 aumenta os preços em 10%; -5 reduz em 5%.")
        st.caption(f"Prévia: os preços serão multiplicados por {1 + percentual / 100:.4f}.")
        if st.button("Aplicar reajuste", type="primary"):
            try:
                atualizados = self.servico.reajustar_produtos(percentual)
                st.success(f"Reajuste aplicado a {len(atualizados)} produto(s).")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

        st.subheader("Preços atuais")
        _mostrar_registros(produtos, lambda p: {
            "ID": p.id, "Produto": p.nome, "Preço (R$)": f"{p.preco:.2f}"
        })


class ListarProdutosUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Listar produtos")
        produtos = self.servico.listar_produtos()
        categorias = {c.id: c.nome for c in self.servico.listar_categorias()}
        _mostrar_registros(produtos, lambda p: {
            "ID": p.id,
            "Nome": p.nome,
            "Preço (R$)": f"{p.preco:.2f}",
            "Estoque": p.estoque,
            "Categoria": categorias.get(p.categoria_id, f"ID {p.categoria_id}"),
        })

        disponiveis = [p for p in produtos if p.estoque > 0]
        if not disponiveis:
            st.info("Não há produtos disponíveis para adicionar ao carrinho.")
            return

        por_id = {p.id: p for p in disponiveis}
        produto_id = st.selectbox(
            "Produto", list(por_id),
            format_func=lambda i: f"{por_id[i].nome} — R$ {por_id[i].preco:.2f}")
        produto = por_id[produto_id]
        quantidade = st.number_input(
            "Quantidade", min_value=1, max_value=int(produto.estoque), value=1, step=1)
        if st.button("Inserir produto no carrinho"):
            carrinho = st.session_state.setdefault("carrinho", {})
            nova_quantidade = carrinho.get(produto_id, 0) + int(quantidade)
            if nova_quantidade > produto.estoque:
                st.error("A quantidade ultrapassa o estoque disponível.")
            else:
                carrinho[produto_id] = nova_quantidade
                st.success(f"{produto.nome} adicionado ao carrinho.")


class CarrinhoUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self, cliente):
        st.title("Visualizar o carrinho")
        carrinho = st.session_state.setdefault("carrinho", {})
        if not carrinho:
            st.info("O carrinho está vazio.")
            return

        produtos = {p.id: p for p in self.servico.listar_produtos()}
        linhas = []
        total = 0.0
        for produto_id, quantidade in carrinho.items():
            produto = produtos.get(produto_id)
            if produto is None:
                linhas.append({"Produto": f"ID {produto_id} (não encontrado)", "Quantidade": quantidade})
                continue
            subtotal = produto.preco * quantidade
            total += subtotal
            linhas.append({
                "Produto": produto.nome,
                "Preço unitário (R$)": f"{produto.preco:.2f}",
                "Quantidade": quantidade,
                "Subtotal (R$)": f"{subtotal:.2f}",
            })
        st.dataframe(linhas, use_container_width=True, hide_index=True)
        st.subheader(f"Total: R$ {total:.2f}")
        if st.button("Comprar o carrinho", type="primary"):
            try:
                venda = self.servico.comprar_carrinho(cliente.id, carrinho)
                carrinho.clear()
                st.success(f"Compra confirmada. Número da venda: {venda.id}.")
            except ValueError as erro:
                st.error(str(erro))


def _exibir_vendas(servico, vendas, admin=False):
    st.title("Listar as vendas" if admin else "Listar minhas compras")
    if not vendas:
        st.info("Nenhuma compra cadastrada.")
        return

    clientes = {c.id: c for c in servico.listar_clientes()}
    linhas = []
    for venda in vendas:
        linha = {
            "Venda": venda.id,
            "Data": venda.data,
            "Total (R$)": f"{venda.total:.2f}",
        }
        if admin:
            cliente = clientes.get(venda.cliente_id)
            linha["Cliente"] = cliente.nome if cliente else f"ID {venda.cliente_id}"
            linha["E-mail"] = cliente.email if cliente else ""
        linhas.append(linha)
    st.dataframe(linhas, use_container_width=True, hide_index=True)

    por_id = {v.id: v for v in vendas}
    venda_id = st.selectbox(
        "Venda para visualizar", list(por_id),
        format_func=lambda i: f"Venda {i} — {por_id[i].data}")
    produtos = {p.id: p for p in servico.listar_produtos()}
    itens = servico.listar_itens_venda(venda_id)
    if not itens:
        st.info("Esta venda não possui itens cadastrados.")
        return
    st.subheader("Produtos da venda")
    st.dataframe([{
        "Produto": produtos[i.produto_id].nome if i.produto_id in produtos else f"ID {i.produto_id}",
        "Quantidade": i.quantidade,
        "Preço unitário (R$)": f"{i.preco_unitario:.2f}",
        "Subtotal (R$)": f"{i.subtotal:.2f}",
    } for i in itens], use_container_width=True, hide_index=True)


def _mostrar_registros(registros, converter=None):
    if not registros:
        st.info("Nenhum registro cadastrado.")
        return
    linhas = [converter(item) if converter else item.to_dict() for item in registros]
    st.dataframe(linhas, use_container_width=True, hide_index=True)
