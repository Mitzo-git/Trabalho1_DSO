from tela.tela_abstrata import TelaAbstrata


class TelaProcedimento(TelaAbstrata):
    COLUNAS = ['Atend. Nº', 'Paciente', 'Data/Hora', 'Proc. Nº', 'Descrição', 'Custo', 'Profissional']

    def mostra_menu(self) -> int:
        return self.menu('Procedimentos', {1: 'Incluir (em um atendimento)', 2: 'Alterar',
                                           3: 'Excluir', 4: 'Listar', 0: 'Voltar'})

    # profissionais = {cpf: texto}
    def pega_dados(self, profissionais: dict, atual: dict = None):
        valores = None
        if atual:
            valores = {**atual, 'custo': f"{atual['custo']:.2f}"}
        return self.formulario(
            'Procedimento',
            [('descricao', 'Descrição do procedimento'),
             ('custo', 'Custo (R$)'),
             ('cpf_profissional', 'Profissional responsável', profissionais)],
            valores, {'custo': self.conv_float})

    def __linhas(self, lista: list) -> list:
        return [[d['numero_atendimento'], d['paciente'], self.fmt_data_hora(d['horario_atendimento']),
                 d['numero'], d['descricao'], self.fmt_dinheiro(d['custo']), d['profissional']]
                for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Procedimentos registrados', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um procedimento', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['numero']
