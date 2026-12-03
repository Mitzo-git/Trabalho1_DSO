from entidade.paciente import Paciente
from persistencia.dao import DAO

class ProfissionalDAO(DAO):
    def __init__(self):
        super().__init__('profissional.pkl') #define na classe pai (de acesso de data) o o nome do arquivo

    #inclusão
    def add(self, profissional: Profissional):
        if isinstance(prof, Paciente) and isinstance(paciente.cpf, str):
            super().add(paciente.cpf, paciente)

    #alteração (a alteração já utiliza o metodo do add para facilitar)
    def update(self, paciente: Paciente):
        if isinstance(paciente, Paciente) and isinstance(paciente.cpf, str):
            if super().get(paciente.cpf) is not None:
                super().add(paciente.cpf, paciente)

    #busca
    def get (self, cpf: str):
        if isinstance (cpf, str):
            return super().get(cpf)

    #exclusao
    def remove (self, cpf:str):
        if isinstance (cpf, str):
            return super().remove(cpf)

    #listagem
    def get_all(self):
        return super().get_all()