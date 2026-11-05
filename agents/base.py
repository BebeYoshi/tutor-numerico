from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from core.models import SessaoProblema

@dataclass
class AgentResponse:
    """Resposta padronizada que qualquer agente retorna para o orquestrador."""
    agente: str
    severidade: str  # "critical", "warning", "info"
    mensagem: str
    sugestao: Optional[str] = None
    iteracao_alvo: Optional[int] = None

class BaseAgent(ABC):
    """Molde que todos os agentes devem herdar."""
    
    @property
    @abstractmethod
    def nome(self) -> str:
        pass

    @abstractmethod
    def analisar(self, sessao: SessaoProblema) -> List[AgentResponse]:
        """Recebe a sessão completa do aluno e retorna alertas/diagnósticos."""
        pass