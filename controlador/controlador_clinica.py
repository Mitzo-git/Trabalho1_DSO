from entidade.clinica import Clinica
from tela.tela_clinica import TelaClinica
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.clinica_ja_cadastrada_exception import ClinicaJaCadastradaException
from exceptions.clinica_nao_encontrada_exception import ClinicaNaoEncontradaException
from exceptions.clinica_com_atendimento_exception import ClinicaComAtendimentoException
from persistencia.clinica_dao import ClinicaDAO

excecoes_clinica = (
    DadoInvalidoException,
    ClinicaJaCadastradaException,
    ClinicaNaoEncontradaException,
    ClinicaComAtendimentoException,
)


class ControladorClinica:
    def __init__(self, controlador_sistema):
        self.__clinica_dao = ClinicaDAO()
        self.__tela = TelaClinica()
        self.__controlador_sistema = controlador_sistema

    @property
    def clinicas(self):
        return list(self.__clinica_dao.get_all())

    def pega_clinica_por_nome(self, nome: str):
        return self.__clinica_dao.get(nome)

    def pega_atendimentos_da_clinica(self, nome: str):  #método NOVO. Substitui clinica.atendimentos, filtrando o AtendimentoDAO pelo nome da clínica
        chave = nome.strip().lower()
        atendimentos = self.__controlador_sistema.controlador_atendimento.atendimentos
        return [a for a in atendimentos if a.clinica.nome.strip().lower() == chave]

    def __valida_dados(self, dados: dict):
        if not dados["nome"].strip():
            raise DadoInvalidoException("O nome não pode ser vazio")
        if not dados["cidade"].strip():
            raise DadoInvalidoException("A cidade não pode ser vazia")
        if not dados["descricao"].strip():
            raise DadoInvalidoException("A descrição não pode ser vazia")
        if dados["horario_abertura"] >= dados["horario_fechamento"]:
            raise DadoInvalidoException("O horário de abertura deve ser antes do fechamento")

    def __seleciona_clinica(self):
        if not self.clinicas:
            raise ClinicaNaoEncontradaException()
        self.listar()
        clinica = self.pega_clinica_por_nome(self.__tela.seleciona())
        if clinica is None:
            raise ClinicaNaoEncontradaException()
        return clinica

    def incluir(self):
        dados = self.__tela.pega_dados()
        try:
            self.__valida_dados(dados)
            if self.pega_clinica_por_nome(dados["nome"]) is not None:  #evita duplicado: o add do DAO sobrescreveria em silêncio
                raise ClinicaJaCadastradaException()

            clinica = Clinica(dados["nome"].strip(), dados["cidade"].strip(),
                              dados["descricao"].strip(),
                              dados["horario_abertura"], dados["horario_fechamento"])
            self.__clinica_dao.add(clinica)
            self.__tela.mostra_mensagem("Clínica cadastrada com sucesso")
        except excecoes_clinica as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        try:
            clinica = self.__seleciona_clinica()
            dados = self.__tela.pega_dados()
            self.__valida_dados(dados)

            outra = self.pega_clinica_por_nome(dados["nome"])
            if outra is not None and outra.nome.strip().lower() != clinica.nome.strip().lower():
                raise ClinicaJaCadastradaException()

            atendimentos = self.pega_atendimentos_da_clinica(clinica.nome)
            for atendimento in atendimentos:
                if (atendimento.horario_inicio.time() < dados["horario_abertura"]
                        or atendimento.horario_fim.time() > dados["horario_fechamento"]):
                    raise DadoInvalidoException(
                        "Existem atendimentos marcados fora do novo horário de funcionamento")

            nome_antigo = clinica.nome

            clinica.nome = dados["nome"].strip()
            clinica.cidade = dados["cidade"].strip()
            clinica.descricao = dados["descricao"].strip()
            clinica.altera_horarios(dados["horario_abertura"], dados["horario_fechamento"])

            self.__clinica_dao.remove(nome_antigo)
            self.__clinica_dao.add(clinica)

            for atendimento in atendimentos:  # Cada atendimento guarda uma cópia da clínica; atualiza para a versão alterada, senão mostraria nome/horários antigos
                atendimento.clinica = clinica
                self.__controlador_sistema.controlador_atendimento.salva_atendimento(atendimento)

            self.__tela.mostra_mensagem("Clínica alterada com sucesso")
        except excecoes_clinica as e:
            self.__tela.mostra_mensagem(str(e))

    def excluir(self):
        try:
            clinica = self.__seleciona_clinica()
            if self.pega_atendimentos_da_clinica(clinica.nome):
                raise ClinicaComAtendimentoException()
            self.__clinica_dao.remove(clinica.nome)  #antes remove(clinica); o DAO recebe a CHAVE (nome)
            self.__tela.mostra_mensagem("Clínica excluída com sucesso")
        except excecoes_clinica as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        clinicas = self.clinicas  # lista vinda do DAO (via property)
        if not clinicas:
            self.__tela.mostra_mensagem("Nenhuma clínica cadastrada")
            return
        for clinica in clinicas:
            self.__tela.mostra_dados({
                "nome": clinica.nome,
                "cidade": clinica.cidade,
                "descricao": clinica.descricao,
                "horario_abertura": clinica.horario_abertura,
                "horario_fechamento": clinica.horario_fechamento,
                "total_atendimentos": len(self.pega_atendimentos_da_clinica(clinica.nome)),
            })

    def abre_tela(self):
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()