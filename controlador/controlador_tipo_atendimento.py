from entidade.tipo_atendimento import TipoAtendimento
from tela.tela_tipo_atendimento import TelaTipoAtendimento
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.tipo_atendimento_ja_cadastrado_exception import TipoAtendimentoJaCadastradoException
from exceptions.tipo_atendimento_nao_encontrado_exception import TipoAtendimentoNaoEncontradoException
from exceptions.tipo_atendimento_em_uso_exception import TipoAtendimentoEmUsoException
from persistencia.tipo_atendimento_dao import TipoAtendimentoDAO

excecoes_tipo = (
    DadoInvalidoException,
    TipoAtendimentoJaCadastradoException,
    TipoAtendimentoNaoEncontradoException,
    TipoAtendimentoEmUsoException,
)


class ControladorTipoAtendimento:
    def __init__(self, controlador_sistema):
        self.__tipo_dao = TipoAtendimentoDAO()  # ALTERAÇÃO: o DAO substitui a lista; criado UMA vez aqui
        self.__tela = TelaTipoAtendimento()
        self.__controlador_sistema = controlador_sistema

    @property
    def tipos(self):
        return list(self.__tipo_dao.get_all())  # ALTERAÇÃO: vem do DAO

    def pega_tipo_por_nome(self, nome: str):
        return self.__tipo_dao.get(nome)  # ALTERAÇÃO: busca direta pela chave; o DAO já normaliza (strip + lower)

    def __dados_tipos(self) -> list:
        return [{"nome": t.nome} for t in self.tipos]

    def __valida_dados(self, dados: dict):
        # sem alterações
        if not dados["nome"].strip():
            raise DadoInvalidoException("O nome do tipo não pode ser vazio")

    def __seleciona_tipo(self):
        if not self.tipos:
            raise TipoAtendimentoNaoEncontradoException()
        nome = self.__tela.seleciona(self.__dados_tipos())
        if nome is None:
            return None  # usuário cancelou
        tipo = self.pega_tipo_por_nome(nome)
        if tipo is None:
            raise TipoAtendimentoNaoEncontradoException()
        return tipo

    def __esta_em_uso(self, tipo) -> bool:
        atendimentos = self.__controlador_sistema.controlador_atendimento.atendimentos
        chave = tipo.nome.strip().lower()
        return any(a.tipo_de_atendimento.nome.strip().lower() == chave for a in atendimentos)  # ALTERAÇÃO: antes "is tipo"; compara pelo nome, pois após o pickle são cópias diferentes

    def incluir(self):
        dados = self.__tela.pega_dados()
        if dados is None:
            return
        try:
            self.__valida_dados(dados)
            if self.pega_tipo_por_nome(dados["nome"]) is not None:  # evita duplicado: o add sobrescreveria em silêncio
                raise TipoAtendimentoJaCadastradoException()

            self.__tipo_dao.add(TipoAtendimento(dados["nome"].strip()))  # ALTERAÇÃO: antes append(); o add insere e grava no arquivo
            self.__tela.mostra_mensagem("Tipo de atendimento cadastrado com sucesso")
        except excecoes_tipo as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        try:
            tipo = self.__seleciona_tipo()
            if tipo is None:
                return
            dados = self.__tela.pega_dados({"nome": tipo.nome})
            if dados is None:
                return
            self.__valida_dados(dados)

            outro = self.pega_tipo_por_nome(dados["nome"])
            if outro is not None and outro.nome.strip().lower() != tipo.nome.strip().lower():  # ALTERAÇÃO: antes "outro is not tipo"; compara pela chave
                raise TipoAtendimentoJaCadastradoException()

            if self.__esta_em_uso(tipo):  # ALTERAÇÃO: NOVO. Cada atendimento guarda uma CÓPIA do tipo; renomear deixaria os atendimentos com o nome antigo (e o __esta_em_uso quebraria). Bloqueia a alteração enquanto estiver em uso
                raise TipoAtendimentoEmUsoException()

            nome_antigo = tipo.nome  # ALTERAÇÃO: guarda a chave antiga ANTES de mudar
            tipo.nome = dados["nome"].strip()
            self.__tipo_dao.remove(nome_antigo)  # ALTERAÇÃO: alterar atributos NÃO grava; remove a chave antiga
            self.__tipo_dao.add(tipo)  # ALTERAÇÃO: adiciona com a chave nova e persiste
            self.__tela.mostra_mensagem("Tipo de atendimento alterado com sucesso")
        except excecoes_tipo as e:
            self.__tela.mostra_mensagem(str(e))

    def excluir(self):
        try:
            tipo = self.__seleciona_tipo()
            if tipo is None:
                return
            if self.__esta_em_uso(tipo):
                raise TipoAtendimentoEmUsoException()
            self.__tipo_dao.remove(tipo.nome)  # ALTERAÇÃO: antes remove(tipo); o DAO recebe a CHAVE (nome)
            self.__tela.mostra_mensagem("Tipo de atendimento excluído com sucesso")
        except excecoes_tipo as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        tipos = self.__dados_tipos()
        if not tipos:
            self.__tela.mostra_mensagem("Nenhum tipo de atendimento cadastrado")
            return
        self.__tela.mostra_lista(tipos)

    def abre_tela(self):
        # sem alterações
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()