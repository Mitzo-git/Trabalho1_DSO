from entidade.tipo_atendimento import TipoAtendimento
from persistencia.dao import DAO


class TipoAtendimentoDAO(DAO):
    def __init__(self):
        super().__init__('tipo_atendimento.pkl')  # define o arquivo na classe pai

    @staticmethod
    def __chave(nome: str) -> str:
        return nome.strip().lower()  # chave normalizada, igual ao pega_tipo_por_nome

    # inclusão (também serve para alteração: substitui se a chave já existe)
    def add(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento) and isinstance(tipo.nome, str):
            super().add(self.__chave(tipo.nome), tipo)

    # busca
    def get(self, nome: str):
        if isinstance(nome, str):
            return super().get(self.__chave(nome))

    # exclusão
    def remove(self, nome: str):
        if isinstance(nome, str):
            super().remove(self.__chave(nome))

    # listagem
    def get_all(self):
        return super().get_all()