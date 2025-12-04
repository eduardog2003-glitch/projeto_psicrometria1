from dataclasses import dataclass
from typing import Optional


@dataclass
class EstadoAr:
    """
    Representa um estado termodinâmico completo do ar úmido.

    Atributos:
        temperatura: Temperatura de bulbo seco em °C
        umidade_relativa: Umidade relativa em % (0-100)
        umidade_absoluta: Razão de umidade ω em kg H₂O/kg ar seco
        entalpia: Entalpia do ar úmido em kJ/kg ar seco
        ponto_orvalho: Ponto de orvalho em °C
    """

    temperatura: float  # °C
    umidade_relativa: Optional[float] = None  # %
    umidade_absoluta: Optional[float] = None  # kg H₂O/kg ar seco
    entalpia: Optional[float] = None  # kJ/kg ar seco
    ponto_orvalho: Optional[float] = None  # °C

    def __str__(self) -> str:
        """Representação legível do estado"""
        return (
            f"Estado do Ar:\n"
            f"  T = {self.temperatura:.2f}°C\n"
            f"  UR = {self.umidade_relativa:.2f}%\n"
            f"  ω = {self.umidade_absoluta:.6f} kg H₂O/kg ar\n"
            f"  h = {self.entalpia:.2f} kJ/kg ar\n"
            f"  Td = {self.ponto_orvalho:.2f}°C"
        )

    def __repr__(self) -> str:
        """Representação técnica do estado"""
        return (
            f"EstadoAr(T={self.temperatura:.2f}, "
            f"UR={self.umidade_relativa:.2f}, "
            f"ω={self.umidade_absoluta:.6f}, "
            f"h={self.entalpia:.2f}, "
            f"Td={self.ponto_orvalho:.2f})"
        )

    def resumo(self) -> str:
        """Retorna resumo conciso do estado"""
        return (
            f"T={self.temperatura:.1f}°C | "
            f"UR={self.umidade_relativa:.1f}% | "
            f"ω={self.umidade_absoluta:.4f}"
        )

    def para_dicionario(self) -> dict:
        """Converte estado para dicionário"""
        return {
            'temperatura': self.temperatura,
            'umidade_relativa': self.umidade_relativa,
            'umidade_absoluta': self.umidade_absoluta,
            'entalpia': self.entalpia,
            'ponto_orvalho': self.ponto_orvalho
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> 'EstadoAr':
        """Cria EstadoAr a partir de dicionário"""
        return cls(
            temperatura=dados.get('temperatura'),
            umidade_relativa=dados.get('umidade_relativa'),
            umidade_absoluta=dados.get('umidade_absoluta'),
            entalpia=dados.get('entalpia'),
            ponto_orvalho=dados.get('ponto_orvalho')
        )

    def copiar(self) -> 'EstadoAr':
        """Cria uma cópia do estado"""
        return EstadoAr(
            temperatura=self.temperatura,
            umidade_relativa=self.umidade_relativa,
            umidade_absoluta=self.umidade_absoluta,
            entalpia=self.entalpia,
            ponto_orvalho=self.ponto_orvalho
        )

    def esta_valido(self) -> bool:
        """Verifica se o estado contém todos os valores necessários"""
        return all([
            self.temperatura is not None,
            self.umidade_relativa is not None,
            self.umidade_absoluta is not None,
            self.entalpia is not None,
            self.ponto_orvalho is not None
        ])