from entidade.atendimento import Atendimento
from persistencia.dao import DAO


class AtendimentoDAO(DAO):
    def __init__(self):
        super().__init__('atendimento.pkl')  # define o arquivo na classe pai

    # inclusão
    def add(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento) and isinstance(atendimento.codigo, int):  # chave = codigo (int)
            super().add(atendimento.codigo, atendimento)

    # alteração: o codigo nunca muda, então update (só regrava se existir) funciona
    def update(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento) and isinstance(atendimento.codigo, int):
            if super().get(atendimento.codigo) is not None:
                super().add(atendimento.codigo, atendimento)

    # busca
    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)

    # exclusão
    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)

    # listagem
    def get_all(self):
        return super().get_all()