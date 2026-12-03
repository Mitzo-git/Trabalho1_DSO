import pickle
from abc import ABC

class DAO(ABC):
    def __init__(self, datasource= ''):
        self.__datasource = datasource
        self.__cache= {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()
    def __dump(self):
        pickle.dump(self.__cache, open(self.__datasource,'wb'))

    def __load(self):
       self.__cache= pickle.load(open(self.__datasource,'rb'))

    def add(self, key, obj):
        self.__cache[key] = obj #coloca o objeto no dicionário em memória, se essa chave já existe o objeto antigo é substituído
        self.__dump() #grava o dicionário inteiro no arquivo -> gera a persistencia

    def get(self,key):
        try: #tenta executar os comando
            return self.__cache[key] #busca no dicionario do cache pela chave e devolve o objeto
        except KeyError: #se a chave nao existir
            pass #função termina e retorna None

    def remove(self, key):
        try: #tenta executar
            self.__cache.pop(key) #remove a chave do dicionario - se existir - se não lança key error
            self.__dump() #só vai funcionar se o comando anterior rodar, daí o arquivo é gravado
        except KeyError:
            pass #se a chave não existia só passa

    def get_all(self):
        return self.__cache.values() #lista todos os valores do dicionario