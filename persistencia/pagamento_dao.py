from entidade.pagamento import Pagamento
from persistencia.dao import DAO


class PagamentoDAO(DAO):
    def __init__(self):
        super().__init__('pagamento.pkl')  # define o arquivo na classe pai

    # inclusão (também serve para alteração: substitui se o codigo já existe)
    def add(self, pagamento: Pagamento):
        if isinstance(pagamento, Pagamento) and isinstance(pagamento.codigo, int):  # chave = codigo (int); aceita as subclasses
            super().add(pagamento.codigo, pagamento)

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