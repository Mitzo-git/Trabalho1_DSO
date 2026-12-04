from datetime import datetime
from tela.tela_abstrata import TelaAbstrata


class TelaAtendimento(TelaAbstrata):
    COLUNAS = ['Nº', 'Início', 'Fim', 'Clínica', 'Paciente', 'Profissional', 'Tipo', 'Valor']

    def mostra_menu(self) -> int:
        return self.menu_crud('Atendimentos')

    # opcoes = {"pacientes": {cpf: texto}, "profissionais": {cpf: texto},
    #           "clinicas": {nome: texto}, "tipos": {nome: texto}}
    def pega_dados(self, opcoes: dict, atual: dict = None):
        valores = None
        if atual:
            valores = {**atual,
                       'data': self.fmt_data(atual['horario_inicio']),
                       'hora_inicio': self.fmt_hora(atual['horario_inicio']),
                       'hora_fim': self.fmt_hora(atual['horario_fim']),
                       'valor': f"{atual['valor']:.2f}"}
        dados = self.formulario(
            'Atendimento',
            [('cpf_paciente', 'Paciente', opcoes['pacientes']),
             ('cpf_profissional', 'Profissional', opcoes['profissionais']),
             ('nome_clinica', 'Clínica', opcoes['clinicas']),
             ('nome_tipo', 'Tipo de atendimento', opcoes['tipos']),
             ('data', 'Data (dd/mm/aaaa)'),
             ('hora_inicio', 'Início (hh:mm)'),
             ('hora_fim', 'Fim (hh:mm)'),
             ('valor', 'Valor (R$)')],
            valores,
            {'data': self.conv_data, 'hora_inicio': self.conv_hora,
             'hora_fim': self.conv_hora, 'valor': self.conv_float})
        if dados is None:
            return None
        return {
            'cpf_paciente': dados['cpf_paciente'],
            'cpf_profissional': dados['cpf_profissional'],
            'nome_clinica': dados['nome_clinica'],
            'nome_tipo': dados['nome_tipo'],
            'horario_inicio': datetime.combine(dados['data'], dados['hora_inicio']),
            'horario_fim': datetime.combine(dados['data'], dados['hora_fim']),
            'valor': dados['valor'],
        }

    def __linhas(self, lista: list) -> list:
        return [[d['numero'], self.fmt_data_hora(d['horario_inicio']), self.fmt_hora(d['horario_fim']),
                 d['clinica'], d['paciente'], d['profissional'], d['tipo'],
                 self.fmt_dinheiro(d['valor'])] for d in lista]

    def mostra_lista(self, lista: list):
        self.tabela('Atendimentos', self.COLUNAS, self.__linhas(lista))

    def seleciona(self, lista: list):
        i = self.tabela('Selecione um atendimento', self.COLUNAS, self.__linhas(lista), seleciona=True)
        return None if i is None else lista[i]['numero']
