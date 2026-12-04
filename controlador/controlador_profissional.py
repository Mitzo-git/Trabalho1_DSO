from entidade.profissional_da_saude import ProfissionalDaSaude
from tela.tela_profissional import TelaProfissional
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.profissional_ja_cadastrado_exception import ProfissionalJaCadastradoException
from exceptions.profissional_nao_encontrado_exception import ProfissionalNaoEncontradoException
from exceptions.profissional_com_atendimento_exception import ProfissionalComAtendimentoException
from persistencia.profissional_dao import ProfissionalDAO

excecoes_profissional = (
    DadoInvalidoException,
    ProfissionalJaCadastradoException,
    ProfissionalNaoEncontradoException,
    ProfissionalComAtendimentoException,
)


class ControladorProfissional:
    def __init__(self, controlador_sistema):
        self.__profissional_dao = ProfissionalDAO()
        self.__tela = TelaProfissional()
        self.__controlador_sistema = controlador_sistema

    @property
    def profissionais(self):
        return list(self.__profissional_dao.get_all())

    @staticmethod
    def __dados_do_profissional(p) -> dict:
        return {"nome": p.nome, "celular": p.celular, "cpf": p.cpf,
                "especialidade": p.especialidade, "registro": p.registro}

    def __dados_profissionais(self) -> list:
        return [self.__dados_do_profissional(p) for p in self.profissionais]

    def pega_profissional_por_cpf(self, cpf: str):
        return self.__profissional_dao.get(cpf) #busca direta pela chave (CPF), sem laço; devolve None se não existir

    def __valida_dados(self, dados: dict):
        if not dados["nome"].strip():
            raise DadoInvalidoException("O nome não pode ser vazio")
        if not dados["cpf"].isdigit() or len(dados["cpf"]) != 11:
            raise DadoInvalidoException("CPF deve ter 11 dígitos numéricos")
        if not dados["celular"].isdigit() or len(dados["celular"]) < 10:
            raise DadoInvalidoException("Celular inválido (use apenas números com DDD)")
        if not dados["especialidade"].strip():
            raise DadoInvalidoException("A especialidade não pode ser vazia")
        if not dados["registro"].strip():
            raise DadoInvalidoException("O registro profissional não pode ser vazio")

    def __seleciona_profissional(self):
        if not self.profissionais:
            raise ProfissionalNaoEncontradoException()
        cpf = self.__tela.seleciona(self.__dados_profissionais())
        if cpf is None:
            return None  # usuário cancelou
        profissional = self.pega_profissional_por_cpf(cpf)
        if profissional is None:
            raise ProfissionalNaoEncontradoException()
        return profissional

    def __tem_vinculos(self, profissional) -> bool:
        atendimentos = self.__controlador_sistema.controlador_atendimento.atendimentos
        for atendimento in atendimentos:
            if atendimento.profissional.cpf == profissional.cpf:
                return True
            for procedimento in atendimento.procedimentos:
                if procedimento.profissional.cpf == profissional.cpf:
                    return True
        return False

    def incluir(self):
        dados = self.__tela.pega_dados()
        if dados is None:
            return
        try:
            self.__valida_dados(dados)
            if self.pega_profissional_por_cpf(dados["cpf"]) is not None:
                raise ProfissionalJaCadastradoException()

            profissional = ProfissionalDaSaude(dados["nome"].strip(), dados["celular"],
                                               dados["cpf"], dados["especialidade"].strip(),
                                               dados["registro"].strip())
            self.__profissional_dao.add(profissional)
            self.__tela.mostra_mensagem("Profissional cadastrado com sucesso")
        except excecoes_profissional as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        try:
            profissional = self.__seleciona_profissional()
            if profissional is None:
                return
            dados = self.__tela.pega_dados(self.__dados_do_profissional(profissional))
            if dados is None:
                return
            self.__valida_dados(dados)

            outro = self.pega_profissional_por_cpf(dados["cpf"])
            if outro is not None and outro.cpf != profissional.cpf:
                raise ProfissionalJaCadastradoException()

            cpf_antigo = profissional.cpf #guarda a chave antiga ANTES de mudar os atributos

            profissional.nome = dados["nome"].strip()
            profissional.celular = dados["celular"]
            profissional.cpf = dados["cpf"]
            profissional.especialidade = dados["especialidade"].strip()
            profissional.registro = dados["registro"].strip()

            self.__profissional_dao.remove(cpf_antigo)  # alterar atributos NÃO grava no arquivo; remove a chave antiga (o CPF pode ter mudado)
            self.__profissional_dao.add(profissional) # adiciona com a chave nova e persiste no arquivo

            self.__tela.mostra_mensagem("Profissional alterado com sucesso")
        except excecoes_profissional as e:
            self.__tela.mostra_mensagem(str(e))

    def excluir(self):
        try:
            profissional = self.__seleciona_profissional()
            if profissional is None:
                return
            if self.__tem_vinculos(profissional):
                raise ProfissionalComAtendimentoException()
            self.__profissional_dao.remove(profissional.cpf)
            self.__tela.mostra_mensagem("Profissional excluído com sucesso")
        except excecoes_profissional as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        profissionais = self.__dados_profissionais()
        if not profissionais:
            self.__tela.mostra_mensagem("Nenhum profissional cadastrado")
            return
        self.__tela.mostra_lista(profissionais)

    def abre_tela(self):
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()