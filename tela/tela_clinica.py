from tela.tela_abstrata import TelaAbstrata


class TelaClinica(TelaAbstrata):
    COLUNAS = ['Nome', 'Cidade', 'Funcionamento', 'Atendimentos', 'Descrição']

    def mostra_menu(self) -> int:
        return self.menu_crud('Clínicas')

    def pega_dados(self, atual: dict = None):
        valores = None
        if atual:
            valores = {**atual,
                       'horario_abertura': self.fmt_hora(atual['horario_abertura']),
                       'horario_fechamento': self.fmt_hora(atual['horario_fechamento'])}
        return self.formulario(
            'Clínica',
            [('nome', 'Nome da clínica'),
             ('cidade', 'Cidade'),
             ('descricao', 'Descrição'),
             ('horario_abertura', 'Horário de abertura (hh:mm)'),
             ('horario_fechamento', 'Horário de fechamento (hh:mm)')],
            valores,
            {'horario_abertura': self.conv_hora, 'horario_fechamento': self.conv_hora})

    def __linhas(self, lista: list) -> list:
        return [[d['nome'], d['cidade'],
                 f"{self.fmt_hora(d['horario_abertura'])} às {self.fmt_hora(d['horario_fechamento'])}",
                 d['total_atendimentos'], d['descricao']] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Clínicas cadastradas', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione uma clínica', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['nome']
