from entidade.pagamento_dinheiro import PagamentoDinheiro
from entidade.pagamento_pix import PagamentoPix
from entidade.pagamento_cartao import PagamentoCartao
from tela.tela_pagamento import TelaPagamento
from exceptions.dado_invalido_exception import DadoInvalidoException
from exceptions.atendimento_nao_encontrado_exception import AtendimentoNaoEncontradoException
from exceptions.pagamento_nao_encontrado_exception import PagamentoNaoEncontradoException
from exceptions.pagamento_apos_atendimento_exception import PagamentoAposAtendimentoException
from exceptions.valor_excede_restante_exception import ValorExcedeRestanteException
from exceptions.atendimento_quitado_exception import AtendimentoQuitadoException
from exceptions.valor_total_menor_que_pago_exception import ValorTotalMenorQuePagoException
from persistencia.pagamento_dao import PagamentoDAO  # ALTERAÇÃO: import do DAO

excecoes_pagamento = (
    DadoInvalidoException,
    AtendimentoNaoEncontradoException,
    PagamentoNaoEncontradoException,
    PagamentoAposAtendimentoException,
    ValorExcedeRestanteException,
    AtendimentoQuitadoException,
    ValorTotalMenorQuePagoException,
)


class ControladorPagamento:
    def __init__(self, controlador_sistema):
        self.__pagamento_dao = PagamentoDAO()  # ALTERAÇÃO: o DAO substitui a lista; criado UMA vez aqui
        self.__tela = TelaPagamento()
        self.__controlador_sistema = controlador_sistema

    @property
    def pagamentos(self):
        return sorted(self.__pagamento_dao.get_all(), key=lambda p: p.codigo)  # ALTERAÇÃO: vem do DAO, ordenado por codigo

    def __proximo_codigo(self):  # ALTERAÇÃO: método NOVO. Calcula a partir do que já está salvo, então não reinicia a cada execução
        return max((p.codigo for p in self.__pagamento_dao.get_all()), default=0) + 1

    def __atendimento_atual(self, pagamento):  # ALTERAÇÃO: método NOVO. O pagamento guarda uma CÓPIA do atendimento (no pagamento.pkl), que pode estar desatualizada (ex.: procedimentos adicionados depois). Busca a versão atual no AtendimentoDAO
        atual = self.__controlador_sistema.controlador_atendimento.pega_atendimento_por_numero(pagamento.atendimento.codigo)
        return atual if atual is not None else pagamento.atendimento

    def pega_pagamentos_do_atendimento(self, atendimento):
        return [p for p in self.pagamentos if p.atendimento.codigo == atendimento.codigo]  # ALTERAÇÃO: antes "is atendimento"; compara pelo codigo, pois após o pickle são objetos diferentes

    def valor_restante(self, atendimento, ignorar=None) -> float:
        pago = sum(p.valor_pago for p in self.pega_pagamentos_do_atendimento(atendimento)  # ALTERAÇÃO: reaproveita o método acima (comparação por codigo)
                   if ignorar is None or p.codigo != ignorar.codigo)  # ALTERAÇÃO: antes "p is not ignorar"; compara pelo codigo
        return round(atendimento.valor_total() - pago, 2)

    def valida_novo_total(self, atendimento, novo_total: float):
        # sem alterações: já usa pega_pagamentos_do_atendimento
        total_pago = sum(p.valor_pago for p in self.pega_pagamentos_do_atendimento(atendimento))
        if round(novo_total, 2) < round(total_pago, 2):
            raise ValorTotalMenorQuePagoException(total_pago)

    def __resumo(self, atendimento) -> dict:
        # sem alterações
        restante = self.valor_restante(atendimento)
        total = atendimento.valor_total()
        return {"valor_total": total,
                "valor_pago": round(total - restante, 2),
                "valor_restante": restante}

    def __valida_dados(self, dados: dict, atendimento, restante: float):
        # sem alterações: a validação não depende de onde os dados são guardados
        if dados["valor_pago"] <= 0:
            raise DadoInvalidoException("O valor pago deve ser maior que zero")

        data_atendimento = atendimento.horario_inicio.date()
        if dados["data"] > data_atendimento:
            raise PagamentoAposAtendimentoException(data_atendimento)

        if round(dados["valor_pago"], 2) > restante:
            raise ValorExcedeRestanteException(restante)

        if dados["forma"] == "pix":
            cpf = dados["cpf_pagador"]
            if not cpf.isdigit() or len(cpf) != 11:
                raise DadoInvalidoException("CPF do pagador deve ter 11 dígitos numéricos")
        elif dados["forma"] == "cartao":
            numero = dados["numero_cartao"]
            if not numero.isdigit() or not 13 <= len(numero) <= 19:
                raise DadoInvalidoException("Número do cartão deve ter de 13 a 19 dígitos numéricos")
            if not dados["bandeira"].strip():
                raise DadoInvalidoException("A bandeira do cartão não pode ser vazia")

    def __cria_pagamento(self, dados: dict, atendimento):
        # sem alterações
        comuns = (dados["data"], atendimento.valor_total(), dados["valor_pago"],
                  atendimento, atendimento.paciente)
        if dados["forma"] == "pix":
            return PagamentoPix(dados["cpf_pagador"], *comuns)
        if dados["forma"] == "cartao":
            return PagamentoCartao(str(dados["numero_cartao"]), dados["bandeira"].strip(), *comuns)
        return PagamentoDinheiro(*comuns)

    def __dados_pagamentos(self) -> list:
        lista = []
        for p in self.pagamentos:
            atendimento = self.__atendimento_atual(p)  # dados do atendimento sempre atuais
            paciente = self.__controlador_sistema.controlador_paciente.pega_paciente_por_cpf(p.paciente.cpf) or p.paciente
            lista.append({
                "numero": p.codigo,
                "data": p.data,
                "forma": p.forma,
                "paciente": paciente.nome,
                "horario_atendimento": atendimento.horario_inicio,
                "valor_pago": p.valor_pago,
                "valor_restante": self.valor_restante(atendimento),
            })
        return lista

    def __seleciona_pagamento(self):
        if not self.pagamentos:
            raise PagamentoNaoEncontradoException()
        numero = self.__tela.seleciona(self.__dados_pagamentos())
        if numero is None:
            return None  # usuário cancelou
        pagamento = self.__pagamento_dao.get(numero)
        if pagamento is None:
            raise PagamentoNaoEncontradoException()
        return pagamento

    def incluir(self):
        try:
            atendimento = self.__controlador_sistema.controlador_atendimento.seleciona_atendimento()
            if atendimento is None:
                return
            restante = self.valor_restante(atendimento)
            if restante <= 0:
                raise AtendimentoQuitadoException()

            self.__tela.mostra_resumo(self.__resumo(atendimento))
            dados = self.__tela.pega_dados()
            if dados is None:
                return
            self.__valida_dados(dados, atendimento, restante)

            pagamento = self.__cria_pagamento(dados, atendimento)  # ALTERAÇÃO: guarda em variável para definir o codigo antes de gravar
            pagamento.define_codigo(self.__proximo_codigo())  # ALTERAÇÃO: NOVO. Define a chave
            self.__pagamento_dao.add(pagamento)  # ALTERAÇÃO: antes append(); o add insere no dicionário e grava no arquivo
            self.__tela.mostra_mensagem("Pagamento registrado com sucesso")
            self.__tela.mostra_resumo(self.__resumo(atendimento))
        except excecoes_pagamento as e:
            self.__tela.mostra_mensagem(str(e))

    def alterar(self):
        try:
            pagamento = self.__seleciona_pagamento()
            if pagamento is None:
                return
            atendimento = self.__atendimento_atual(pagamento)  # ALTERAÇÃO: antes "pagamento.atendimento" (cópia possivelmente desatualizada); usa a versão atual do AtendimentoDAO
            restante = self.valor_restante(atendimento, ignorar=pagamento)

            dados = self.__tela.pega_dados()
            if dados is None:
                return
            self.__valida_dados(dados, atendimento, restante)

            novo = self.__cria_pagamento(dados, atendimento)  # ALTERAÇÃO: o pagamento é recriado (a forma pode mudar: pix -> cartão)
            novo.define_codigo(pagamento.codigo)  # ALTERAÇÃO: NOVO. Mantém o MESMO codigo, então o add abaixo substitui o antigo
            self.__pagamento_dao.add(novo)  # ALTERAÇÃO: antes "self.__pagamentos[posicao] = ..."; add com a mesma chave substitui e persiste
            self.__tela.mostra_mensagem("Pagamento alterado com sucesso")
        except excecoes_pagamento as e:
            self.__tela.mostra_mensagem(str(e))

    def excluir(self):
        try:
            pagamento = self.__seleciona_pagamento()
            if pagamento is None:
                return
            self.__pagamento_dao.remove(pagamento.codigo)  # ALTERAÇÃO: antes remove(pagamento); o DAO recebe a CHAVE (codigo)
            self.__tela.mostra_mensagem("Pagamento excluído com sucesso")
        except excecoes_pagamento as e:
            self.__tela.mostra_mensagem(str(e))

    def listar(self):
        pagamentos = self.__dados_pagamentos()
        if not pagamentos:
            self.__tela.mostra_mensagem("Nenhum pagamento registrado")
            return
        self.__tela.mostra_lista(pagamentos)

    def abre_tela(self):
        # sem alterações
        opcoes = {1: self.incluir, 2: self.alterar,
                  3: self.excluir, 4: self.listar}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                break
            opcoes[opcao]()