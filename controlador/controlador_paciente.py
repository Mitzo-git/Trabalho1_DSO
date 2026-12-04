from datetime import date
from entidade.paciente import Paciente
from tela.tela_paciente import TelaPaciente
from exceptions.paciente_ja_cadastrado_exception import PacienteJaCadastradoException
from exceptions.paciente_nao_encontrado_exception import PacienteNaoEncontradoException
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.paciente_com_atendimento_exception import PacienteComAtendimentoException
from persistencia.paciente_dao import PacienteDAO

class ControladorPaciente:
    def __init__(self, controlador_sistema):
        #self.__pacientes = [] O DAO SUBSTITUI A LISTA
        self.__paciente_dao = PacienteDAO()  # cria o PacienteDAO
        self.__tela = TelaPaciente()
        self.__controlador_sistema = controlador_sistema


    @property
    def pacientes(self):
        return list(self.__paciente_dao.get_all())

    @staticmethod
    def __dados_do_paciente(paciente) -> dict:
        return {"nome": paciente.nome, "celular": paciente.celular,
                "cpf": paciente.cpf, "data_de_nascimento": paciente.data_de_nascimento}

    def __dados_pacientes(self) -> list:
        return [self.__dados_do_paciente(p) for p in self.pacientes]

    def pega_paciente_por_cpf(self, cpf: str):
        return self.__paciente_dao.get(cpf) #não precisa mais percorrer a lista com for, já que o dao guarda os pacientes em um dicionário com o cpf como chave

    def __valida_dados(self, dados: dict):
        if not dados["nome"].strip():
            raise DadoInvalidoException("O nome não pode ser vazio")
        if not dados["cpf"].isdigit() or len(dados["cpf"]) != 11:
            raise DadoInvalidoException("CPF deve ter 11 dígitos numéricos")
        if not dados["celular"].isdigit() or len(dados["celular"]) < 10:
            raise DadoInvalidoException("Celular inválido (use apenas números com DDD)")
        if dados["data_de_nascimento"] > date.today():
            raise DadoInvalidoException("Data de nascimento não pode ser no futuro")

    def incluir(self):
        dados = self.__tela.pega_dados()
        if dados is None:
            return
        try:
            self.__valida_dados(dados)
            if self.pega_paciente_por_cpf(dados["cpf"]) is not None:
                raise PacienteJaCadastradoException()

            paciente = Paciente(dados["nome"], dados["celular"],
                                dados["cpf"], dados["data_de_nascimento"])
            self.__paciente_dao.add(paciente) #o add do DAO coloca o paciente no dicionario e já grava
            self.__tela.mostra_mensagem("Paciente cadastrado com sucesso")
        except (DadoInvalidoException, PacienteJaCadastradoException) as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        cpf = self.__tela.seleciona(self.__dados_pacientes())
        if cpf is None:
            return
        try:
            paciente = self.pega_paciente_por_cpf(cpf)
            if paciente is None:
                raise PacienteNaoEncontradoException()

            novos_dados = self.__tela.pega_dados(self.__dados_do_paciente(paciente))
            if novos_dados is None:
                return
            self.__valida_dados(novos_dados)

            outro = self.pega_paciente_por_cpf(novos_dados["cpf"])
            if outro is not None and outro.cpf != paciente.cpf:
                raise PacienteJaCadastradoException()

            cpf_antigo = paciente.cpf

            paciente.nome = novos_dados["nome"]
            paciente.celular = novos_dados["celular"]
            paciente.cpf = novos_dados["cpf"]
            paciente.data_de_nascimento = novos_dados["data_de_nascimento"]

            self.__paciente_dao.remove(cpf_antigo) #1) remove a chave antiga (e regrava o arquivo)
            self.__paciente_dao.add(paciente) #2) adiciona com a chave nova (e regrava o arquivo)

            self.__tela.mostra_mensagem("Paciente alterado com sucesso")
        except (PacienteNaoEncontradoException, DadoInvalidoException,
                PacienteJaCadastradoException) as e:
            self.__tela.mostra_mensagem(str(e))

    def __tem_atendimentos(self, paciente):
        atendimentos = self.__controlador_sistema.controlador_atendimento.atendimentos
        return any(a.paciente.cpf == paciente.cpf for a in atendimentos)

    def excluir(self):
        cpf = self.__tela.seleciona(self.__dados_pacientes())
        if cpf is None:
            return
        try:
            paciente = self.pega_paciente_por_cpf(cpf)
            if paciente is None:
                raise PacienteNaoEncontradoException()
            if self.__tem_atendimentos(paciente):
                raise PacienteComAtendimentoException()
            self.__paciente_dao.remove(paciente.cpf) #troca o remove da lista pro remove dao
            self.__tela.mostra_mensagem("Paciente excluído com sucesso")

        except (PacienteNaoEncontradoException, PacienteComAtendimentoException) as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        pacientes = self.__dados_pacientes()
        if not pacientes:
            self.__tela.mostra_mensagem("Nenhum paciente cadastrado")
            return
        self.__tela.mostra_lista(pacientes)

    def abre_tela(self):
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()