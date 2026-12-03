from entidade.clinica import Clinica
from persistencia.dao import DAO


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__('clinica.pkl')  # define o arquivo na classe pai

    @staticmethod
    def __chave(nome: str) -> str:
        return nome.strip().lower()

    # inclusão (também serve para alteração, pois substitui se a chave já existe)
    def add(self, clinica: Clinica):
        if isinstance(clinica, Clinica) and isinstance(clinica.nome, str):
            super().add(self.__chave(clinica.nome), clinica)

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