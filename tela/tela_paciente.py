from tela.tela_abstrata import TelaAbstrata


class TelaPaciente(TelaAbstrata):
    COLUNAS = ['Nome', 'CPF', 'Celular', 'Nascimento']

    def mostra_menu(self) -> int:
        return self.menu_crud('Pacientes')

    def pega_dados(self, atual: dict = None):
        valores = None
        if atual:
            valores = {**atual, 'data_de_nascimento': self.fmt_data(atual['data_de_nascimento'])}
        return self.formulario(
            'Paciente',
            [('nome', 'Nome'),
             ('celular', 'Celular com DDD (só números)'),
             ('cpf', 'CPF (só números)'),
             ('data_de_nascimento', 'Nascimento (dd/mm/aaaa)')],
            valores, {'data_de_nascimento': self.conv_data})

    def __linhas(self, lista: list) -> list:
        return [[d['nome'], d['cpf'], d['celular'], self.fmt_data(d['data_de_nascimento'])] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Pacientes cadastrados', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um paciente', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['cpf']
