from dataclasses import dataclass, field
from typing import Callable, List, Dict, Any

@dataclass
class SessaoProblema:
    """
    Contrato de dados que representa a sessão inteira de um aluno.
    É isso que será entregue aos agentes para análise.
    """
    funcao_str: str
    funcao: Callable[[float], float]
    a_inicial: float
    b_inicial: float
    tolerancia: float
    passos: List[Dict[str, Any]] = field(default_factory=list)
    historico_calculadora: List[Dict[str, Any]] = field(default_factory=list)
    
    def adicionar_passo(self, passo: Dict[str, Any]):
        self.passos.append(passo)