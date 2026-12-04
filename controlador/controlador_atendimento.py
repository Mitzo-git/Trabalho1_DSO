from entidade.atendimento import Atendimento
from tela.tela_atendimento import TelaAtendimento
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.paciente_nao_encontrado_exception import PacienteNaoEncontradoException
from exceptions.profissional_nao_encontrado_exception import ProfissionalNaoEncontradoException
from exceptions.clinica_nao_encontrada_exception import ClinicaNaoEncontradaException
from exceptions.tipo_atendimento_nao_encontrado_exception import TipoAtendimentoNaoEncontradoException
from exceptions.atendimento_nao_encontrado_exception import AtendimentoNaoEncontradoException
from exceptions.paciente_menor_de_idade_exception import PacienteMenorDeIdadeException
from exceptions.fora_do_horario_exception import ForaDoHorarioException
from exceptions.atendimento_com_pagamento_exception import AtendimentoComPagamentoException
from exceptions.valor_total_menor_que_pago_exception import ValorTotalMenorQuePagoException
from persistencia.atendimento_dao import AtendimentoDAO

idade_minima = 18

excecoes_atendimento = (
    DadoInvalidoException,
    PacienteNaoEncontradoException,
    ProfissionalNaoEncontradoException,
    ClinicaNaoEncontradaException,
    TipoAtendimentoNaoEncontradoException,
    AtendimentoNaoEncontradoException,
    PacienteMenorDeIdadeException,
    ForaDoHorarioException,
    AtendimentoComPagamentoException,
    ValorTotalMenorQuePagoException,
)


class ControladorAtendimento:
    def __init__(self, controlador_sistema):
        self.__atendimento_dao = AtendimentoDAO()
        self.__tela = TelaAtendimento()
        self.__controlador_sistema = controlador_sistema

    @property
    def atendimentos(self):
        return sorted(self.__atendimento_dao.get_all(), key=lambda a: a.codigo)  #vem do DAO, ordenado por codigo (dicionário não garante a ordem de listagem desejada)

    def salva_atendimento(self, atendimento):  # método NOVO. Mudar o objeto não grava no arquivo; quem alterar um atendimento (ex.: adicionar procedimento) deve chamar isto
        self.__atendimento_dao.update(atendimento)

    def __proximo_codigo(self):  # ALTERAÇÃO: método NOVO. Calcula o código a partir do que já está salvo, então não reinicia a cada execução
        return max((a.codigo for a in self.__atendimento_dao.get_all()), default=0) + 1

    def pega_atendimento_por_numero(self, numero: int):
        return self.__atendimento_dao.get(numero)  # antes usava a posição na lista; agora busca direta pelo codigo (devolve None se não existir)

    @staticmethod
    def __dados_do_atendimento(a) -> dict:
        return {"numero": a.codigo,
                "cpf_paciente": a.paciente.cpf, "cpf_profissional": a.profissional.cpf,
                "nome_clinica": a.clinica.nome, "nome_tipo": a.tipo_de_atendimento.nome,
                "clinica": a.clinica.nome, "paciente": a.paciente.nome,
                "profissional": a.profissional.nome, "tipo": a.tipo_de_atendimento.nome,
                "horario_inicio": a.horario_inicio, "horario_fim": a.horario_fim,
                "valor": a.valor}

    def __dados_atendimentos(self) -> list:
        return [self.__dados_do_atendimento(a) for a in self.atendimentos]

    def __opcoes_participantes(self) -> dict:
        s = self.__controlador_sistema
        return {
            "pacientes": {p.cpf: f"{p.nome} ({p.cpf})" for p in s.controlador_paciente.pacientes},
            "profissionais": {p.cpf: f"{p.nome} - {p.especialidade} ({p.cpf})"
                              for p in s.controlador_profissional.profissionais},
            "clinicas": {c.nome: c.nome for c in s.controlador_clinica.clinicas},
            "tipos": {t.nome: t.nome for t in s.controlador_tipo_atendimento.tipos},
        }

    def seleciona_atendimento(self):
        # devolve None se o usuário cancelar a seleção
        if not self.atendimentos:
            raise AtendimentoNaoEncontradoException()
        numero = self.__tela.seleciona(self.__dados_atendimentos())
        if numero is None:
            return None
        atendimento = self.pega_atendimento_por_numero(numero)
        if atendimento is None:
            raise AtendimentoNaoEncontradoException()
        return atendimento

    def __busca_participantes(self, dados: dict):
        sistema = self.__controlador_sistema

        paciente = sistema.controlador_paciente.pega_paciente_por_cpf(dados["cpf_paciente"])
        if paciente is None:
            raise PacienteNaoEncontradoException()

        profissional = sistema.controlador_profissional.pega_profissional_por_cpf(dados["cpf_profissional"])
        if profissional is None:
            raise ProfissionalNaoEncontradoException()

        clinica = sistema.controlador_clinica.pega_clinica_por_nome(dados["nome_clinica"])
        if clinica is None:
            raise ClinicaNaoEncontradaException()

        tipo = sistema.controlador_tipo_atendimento.pega_tipo_por_nome(dados["nome_tipo"])
        if tipo is None:
            raise TipoAtendimentoNaoEncontradoException()

        return paciente, profissional, clinica, tipo

    # ---------- regras de negócio ----------
    def __valida_regras(self, paciente, clinica, inicio, fim, valor):
        if fim <= inicio:
            raise DadoInvalidoException("O horário de fim deve ser depois do início")
        if valor < 0:
            raise DadoInvalidoException("O valor não pode ser negativo")

        if paciente.calcula_idade() < idade_minima:
            raise PacienteMenorDeIdadeException()

        if (inicio.time() < clinica.horario_abertura
                or fim.time() > clinica.horario_fechamento):
            raise ForaDoHorarioException(clinica.horario_abertura, clinica.horario_fechamento)

    def incluir(self):
        dados = self.__tela.pega_dados(self.__opcoes_participantes())
        if dados is None:
            return
        try:
            paciente, profissional, clinica, tipo = self.__busca_participantes(dados)
            self.__valida_regras(paciente, clinica, dados["horario_inicio"],
                                 dados["horario_fim"], dados["valor"])

            atendimento = Atendimento(self.__proximo_codigo(),
                                      dados["horario_inicio"], dados["horario_fim"],
                                      dados["valor"], tipo, paciente, profissional, clinica)
            self.__atendimento_dao.add(atendimento)
            self.__tela.mostra_mensagem("Atendimento cadastrado com sucesso")
        except excecoes_atendimento as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        try:
            atendimento = self.seleciona_atendimento()
            if atendimento is None:
                return
            dados = self.__tela.pega_dados(self.__opcoes_participantes(),
                                           self.__dados_do_atendimento(atendimento))
            if dados is None:
                return
            paciente, profissional, clinica, tipo = self.__busca_participantes(dados)
            self.__valida_regras(paciente, clinica, dados["horario_inicio"],
                                 dados["horario_fim"], dados["valor"])

            novo_total = dados["valor"] + sum(p.custo for p in atendimento.procedimentos)
            self.__controlador_sistema.controlador_pagamento.valida_novo_total(atendimento, novo_total)

            atendimento.clinica = clinica
            atendimento.paciente = paciente
            atendimento.profissional = profissional
            atendimento.tipo_de_atendimento = tipo
            atendimento.altera_horarios(dados["horario_inicio"], dados["horario_fim"])
            atendimento.valor = dados["valor"]
            self.__atendimento_dao.update(atendimento)
            self.__tela.mostra_mensagem("Atendimento alterado com sucesso")
        except excecoes_atendimento as e:
            self.__tela.mostra_mensagem(str(e))

    def excluir(self):
        try:
            atendimento = self.seleciona_atendimento()
            if atendimento is None:
                return

            pagamentos = self.__controlador_sistema.controlador_pagamento.pega_pagamentos_do_atendimento(atendimento)
            if len(pagamentos) > 0:
                raise AtendimentoComPagamentoException()

            self.__atendimento_dao.remove(atendimento.codigo)
            self.__tela.mostra_mensagem("Atendimento excluído com sucesso")
        except excecoes_atendimento as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        atendimentos = self.__dados_atendimentos()
        if not atendimentos:
            self.__tela.mostra_mensagem("Nenhum atendimento cadastrado")
            return
        self.__tela.mostra_lista(atendimentos)

    def abre_tela(self):
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()