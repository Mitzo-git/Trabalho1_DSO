from entidade.profissional_da_saude import ProfissionalDaSaude   # ALTERAÇÃO: nome real da classe
from persistencia.dao import D
from entidade.profissional_da_saude import ProfissionalDaSaude
from persistencia.dao import DAO

class ProfissionalDAO(DAO):
    def __init__(self):
        # define na classe pai (DAO) o nome do arquivo
        super().__init__('profissional.pkl')

    #inclusão
    def add(self, profissional: ProfissionalDaSaude):
        if isinstance(profissional, ProfissionalDaSaude) and isinstance(profissional.cpf, str):
            super().add(profissional.cpf, profissional)

    #alteração (reutiliza o add do pai, que substitui quando a chave já existe)
    def update(self, profissional: ProfissionalDaSaude):
        if isinstance(profissional, ProfissionalDaSaude) and isinstance(profissional.cpf, str):
            if super().get(profissional.cpf) is not None:   #só altera se já existir
                super().add(profissional.cpf, profissional)

    #busca
    def get(self, cpf: str):
        if isinstance(cpf, str):
            return super().get(cpf)

    #exclusão
    def remove(self, cpf: str):
        if isinstance(cpf, str):
            super().remove(cpf)

    # listagem
    def get_all(self):
        return super().get_all()