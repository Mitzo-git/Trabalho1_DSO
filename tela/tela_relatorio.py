from tela.tela_abstrata import TelaAbstrata


class TelaRelatorio(TelaAbstrata):
    def mostra_menu(self) -> int:
        return self.menu('Relatórios', {
            1: 'Clínicas com maior número de atendimentos',
            2: 'Atendimentos mais caros e mais baratos',
            3: 'Procedimentos mais realizados',
            4: 'Procedimentos mais caros e mais baratos',
            0: 'Voltar',
        })

    def mostra_ranking_clinicas(self, itens: list):
        linhas = [[i['posicao'], i['clinica'], i['cidade'], i['atendimentos']] for i in itens]
        self.tabela('CLÍNICAS COM MAIS ATENDIMENTOS', ['Pos.', 'Clínica', 'Cidade', 'Atendimentos'], linhas)

    def mostra_ranking_atendimentos(self, titulo: str, itens: list):
        linhas = [[i['posicao'], i['clinica'], i['paciente'], i['profissional'], i['tipo'],
                   self.fmt_data_hora(i['horario_inicio']), self.fmt_dinheiro(i['valor'])] for i in itens]
        self.tabela(titulo, ['Pos.', 'Clínica', 'Paciente', 'Profissional', 'Tipo', 'Início', 'Valor'], linhas)

    def mostra_ranking_procedimentos_realizados(self, itens: list):
        linhas = [[i['posicao'], i['descricao'], i['quantidade']] for i in itens]
        self.tabela('PROCEDIMENTOS MAIS REALIZADOS', ['Pos.', 'Descrição', 'Realizações'], linhas)

    def mostra_ranking_procedimentos_valor(self, titulo: str, itens: list):
        linhas = [[i['posicao'], i['descricao'], i['profissional'], self.fmt_dinheiro(i['custo'])] for i in itens]
        self.tabela(titulo, ['Pos.', 'Descrição', 'Profissional', 'Custo'], linhas)
