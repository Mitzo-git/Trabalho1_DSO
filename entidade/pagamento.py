class Pagamento(ABC):
    @abstractmethod
    def __init__(self, data: date, valor_total: float, valor_pago: float,
                 atendimento: Atendimento, paciente: Paciente):
        self.__codigo = None
        self.__data = data
        self.__valor_total = valor_total
        self.__valor_pago = valor_pago
        self.__atendimento = atendimento
        self.__paciente = paciente

    # ---------- código (chave) ----------
    @property
    def codigo(self):
        return self.__codigo

    def define_codigo(self, codigo: int):  # método novo; só aceita definir uma vez, porque a chave não pode mudar
        if self.__codigo is not None:
            raise DadoInvalidoException('O código do pagamento já foi definido')
        self.__codigo = codigo