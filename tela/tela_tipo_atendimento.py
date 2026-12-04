from tela.tela_abstrata import TelaAbstrata


class TelaTipoAtendimento(TelaAbstrata):
    COLUNAS = ['Tipo de atendimento']

    def mostra_menu(self) -> int:
        return self.menu_crud('Tipos de atendimento')

    def pega_dados(self, atual: dict = None):
        return self.formulario('Tipo de atendimento',
                               [('nome', 'Nome (ex.: consulta, exame, retorno)')], atual)

    def __linhas(self, lista: list) -> list:
        return [[d['nome']] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Tipos de atendimento cadastrados', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um tipo', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['nome']
