from tela.tela_abstrata import TelaAbstrata


class TelaSistema(TelaAbstrata):
    def mostra_menu_principal(self) -> int:
        return self.menu('Sistema de Clínicas', {
            1: 'Pacientes',
            2: 'Profissionais de saúde',
            3: 'Clínicas',
            4: 'Tipos de atendimento',
            5: 'Atendimentos',
            6: 'Procedimentos',
            7: 'Pagamentos',
            8: 'Relatórios',
            0: 'Sair',
        })
