from tela.tela_abstrata import TelaAbstrata


class TelaPagamento(TelaAbstrata):
    COLUNAS = ['Nº', 'Data', 'Forma', 'Paciente', 'Atendimento', 'Pago', 'Restante do atendimento']

    def mostra_menu(self) -> int:
        return self.menu_crud('Pagamentos')

    def pega_dados(self):
        opcao = self.menu('Forma de pagamento', {1: 'Dinheiro', 2: 'PIX', 3: 'Cartão de crédito', 0: 'Cancelar'})
        if opcao == 0:
            return None

        campos = [('data', 'Data do pagamento (dd/mm/aaaa)'), ('valor_pago', 'Valor pago (R$)')]
        if opcao == 2:
            campos.append(('cpf_pagador', 'CPF do pagador (só números)'))
        elif opcao == 3:
            campos.append(('numero_cartao', 'Número do cartão (só números)'))
            campos.append(('bandeira', 'Bandeira'))

        dados = self.formulario('Pagamento', campos, None,
                                {'data': self.conv_data, 'valor_pago': self.conv_float})
        if dados is None:
            return None
        dados['forma'] = {1: 'dinheiro', 2: 'pix', 3: 'cartao'}[opcao]
        return dados

    def mostra_resumo(self, dados: dict):
        self.mostra_mensagem(
            f"Total (atendimento + procedimentos): {self.fmt_dinheiro(dados['valor_total'])}\n"
            f"Já pago: {self.fmt_dinheiro(dados['valor_pago'])}\n"
            f"Restante: {self.fmt_dinheiro(dados['valor_restante'])}")

    def __linhas(self, lista: list) -> list:
        return [[d['numero'], self.fmt_data(d['data']), d['forma'], d['paciente'],
                 self.fmt_data_hora(d['horario_atendimento']), self.fmt_dinheiro(d['valor_pago']),
                 self.fmt_dinheiro(d['valor_restante'])] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Pagamentos registrados', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um pagamento', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['numero']
