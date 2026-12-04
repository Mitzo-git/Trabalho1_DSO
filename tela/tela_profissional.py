from tela.tela_abstrata import TelaAbstrata


class TelaProfissional(TelaAbstrata):
    COLUNAS = ['Nome', 'CPF', 'Celular', 'Especialidade', 'Registro']

    def mostra_menu(self) -> int:
        return self.menu_crud('Profissionais de saúde')

    def pega_dados(self, atual: dict = None):
        return self.formulario(
            'Profissional de saúde',
            [('nome', 'Nome'),
             ('celular', 'Celular com DDD (só números)'),
             ('cpf', 'CPF (só números)'),
             ('especialidade', 'Especialidade'),
             ('registro', 'Registro profissional')],
            atual)

    def __linhas(self, lista: list) -> list:
        return [[d['nome'], d['cpf'], d['celular'], d['especialidade'], d['registro']] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Profissionais cadastrados', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um profissional', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['cpf']
