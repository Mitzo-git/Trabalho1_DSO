from datetime import datetime
import FreeSimpleGUI as sg


class TelaAbstrata:
    """Utilitários de interface gráfica reaproveitados por todas as telas."""

    FONTE_TITULO = ('Helvetica', 14, 'bold')

    def __init__(self):
        sg.theme('LightBlue2')

    # ---------- mensagens ----------
    def mostra_mensagem(self, mensagem: str):
        sg.popup(mensagem, title='Aviso')

    # ---------- conversão de textos (levantam ValueError com mensagem amigável) ----------
    @staticmethod
    def conv_data(texto: str):
        try:
            return datetime.strptime(texto, '%d/%m/%Y').date()
        except ValueError:
            raise ValueError('Data inválida. Use o formato dd/mm/aaaa, por exemplo 17/05/2000.')

    @staticmethod
    def conv_hora(texto: str):
        try:
            return datetime.strptime(texto, '%H:%M').time()
        except ValueError:
            raise ValueError('Horário inválido. Use o formato hh:mm, por exemplo 14:30.')

    @staticmethod
    def conv_float(texto: str):
        try:
            return float(texto.replace(',', '.'))
        except ValueError:
            raise ValueError('Valor inválido. Use números, por exemplo 150.50')

    # ---------- formatação para exibição ----------
    @staticmethod
    def fmt_data(data) -> str:
        return data.strftime('%d/%m/%Y')

    @staticmethod
    def fmt_hora(hora) -> str:
        return hora.strftime('%H:%M')

    @staticmethod
    def fmt_data_hora(dt) -> str:
        return dt.strftime('%d/%m/%Y %H:%M')

    @staticmethod
    def fmt_dinheiro(valor) -> str:
        return f'R$ {valor:.2f}'

    # ---------- menu: devolve o número da opção (0 se fechar a janela) ----------
    def menu(self, titulo: str, opcoes: dict) -> int:
        layout = [[sg.Text(titulo, font=('Helvetica', 16, 'bold'))]]
        mapa = {}
        for numero, texto in opcoes.items():
            chave = f'opcao_{numero}'
            mapa[chave] = numero
            layout.append([sg.Button(texto, key=chave, size=(34, 1))])
        window = sg.Window(titulo, layout, element_justification='c')
        evento, _ = window.read()
        window.close()
        return mapa.get(evento, 0)

    def menu_crud(self, titulo: str) -> int:
        return self.menu(titulo, {1: 'Incluir', 2: 'Alterar', 3: 'Excluir', 4: 'Listar', 0: 'Voltar'})

    # ---------- formulário: devolve dict com os dados ou None se cancelar ----------
    # campos: lista de (chave, rótulo) para texto ou (chave, rótulo, {valor: texto}) para lista de opções
    def formulario(self, titulo: str, campos: list, valores: dict = None, conversores: dict = None):
        valores = valores or {}
        conversores = conversores or {}

        for campo in campos:
            if len(campo) > 2 and not campo[2]:
                self.mostra_mensagem(f'Não há nada cadastrado para "{campo[1]}". Faça o cadastro antes de continuar.')
                return None

        layout = [[sg.Text(titulo, font=self.FONTE_TITULO)]]
        for campo in campos:
            chave, rotulo = campo[0], campo[1]
            atual = valores.get(chave)
            if len(campo) > 2:
                entrada = sg.Combo(list(campo[2].values()), default_value=campo[2].get(atual, ''),
                                   key=chave, readonly=True, size=(38, 1))
            else:
                entrada = sg.Input('' if atual is None else str(atual), key=chave, size=(40, 1))
            layout.append([sg.Text(rotulo, size=(26, 1)), entrada])
        layout.append([sg.Button('Salvar', bind_return_key=True), sg.Button('Cancelar')])

        window = sg.Window(titulo, layout, modal=True)
        try:
            while True:
                evento, v = window.read()
                if evento != 'Salvar':
                    return None
                try:
                    return self.__le_campos(campos, v, conversores)
                except ValueError as erro:
                    sg.popup_error(str(erro), title='Dado inválido')
        finally:
            window.close()

    @staticmethod
    def __le_campos(campos: list, v: dict, conversores: dict) -> dict:
        dados = {}
        for campo in campos:
            chave, rotulo = campo[0], campo[1]
            texto = v[chave]
            if len(campo) > 2:
                inverso = {t: k for k, t in campo[2].items()}
                if texto not in inverso:
                    raise ValueError(f'Selecione uma opção em "{rotulo}".')
                dados[chave] = inverso[texto]
            elif chave in conversores:
                dados[chave] = conversores[chave](texto.strip())
            else:
                dados[chave] = texto
        return dados

    # ---------- tabela: se seleciona=True devolve o índice da linha escolhida (ou None) ----------
    def tabela(self, titulo: str, colunas: list, linhas: list, seleciona: bool = False):
        if not linhas:
            self.mostra_mensagem('Nenhum registro encontrado.')
            return None
        linhas = [[str(c) for c in linha] for linha in linhas]
        if seleciona:
            botoes = [sg.Button('Selecionar', bind_return_key=True), sg.Button('Cancelar')]
        else:
            botoes = [sg.Button('Fechar')]
        layout = [[sg.Text(titulo, font=self.FONTE_TITULO)],
                  [sg.Table(linhas, headings=colunas, key='tabela', auto_size_columns=True,
                            justification='left', num_rows=min(max(len(linhas), 3), 15),
                            select_mode=sg.TABLE_SELECT_MODE_BROWSE)],
                  botoes]
        window = sg.Window(titulo, layout, modal=True)
        try:
            while True:
                evento, v = window.read()
                if evento != 'Selecionar':
                    return None
                if v['tabela']:
                    return v['tabela'][0]
                sg.popup_error('Clique em uma linha da tabela para selecioná-la.', title='Atenção')
        finally:
            window.close()
