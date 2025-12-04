# ============================================================================
# MÓDULO: Validações e Tratamento de Erros
# Arquivo: utils/validacoes.py
# ============================================================================

from typing import Union, Tuple, Optional
from config.configuracoes import ConfiguracaoPsicrometrica


class ErroValidacao(Exception):
    """Exceção customizada para erros de validação"""
    pass


class ValidadorEntradas:
    """Classe com métodos estáticos para validação de entradas"""

    config = ConfiguracaoPsicrometrica()

    @staticmethod
    def validar_temperatura(T: float, nome: str = "Temperatura") -> float:
        """
        Valida e retorna a temperatura

        Args:
            T: Valor de temperatura em °C
            nome: Nome da variável para mensagem de erro

        Returns:
            float: Temperatura validada

        Raises:
            ErroValidacao: Se temperatura fora da faixa permitida
        """
        if not isinstance(T, (int, float)):
            raise ErroValidacao(f"{nome} deve ser numérica. Recebido: {type(T)}")

        if T < ValidadorEntradas.config.T_MIN or T > ValidadorEntradas.config.T_MAX:
            raise ErroValidacao(
                f"{nome} {T}°C fora da faixa "
                f"[{ValidadorEntradas.config.T_MIN}, {ValidadorEntradas.config.T_MAX}]°C"
            )

        return float(T)

    @staticmethod
    def validar_umidade_relativa(UR: float, nome: str = "UR") -> float:
        """
        Valida e retorna a umidade relativa

        Args:
            UR: Umidade relativa em % (0-100)
            nome: Nome da variável

        Returns:
            float: UR validada (clipped entre 0 e 100)

        Raises:
            ErroValidacao: Se UR não é numérica
        """
        if not isinstance(UR, (int, float)):
            raise ErroValidacao(f"{nome} deve ser numérica. Recebido: {type(UR)}")

        UR_clipped = max(ValidadorEntradas.config.UR_MIN,
                         min(UR, ValidadorEntradas.config.UR_MAX))

        if UR != UR_clipped:
            print(f"Aviso: {nome} {UR}% ajustada para {UR_clipped}%")

        return float(UR_clipped)

    @staticmethod
    def validar_umidade_absoluta(omega: float, nome: str = "ω") -> float:
        """
        Valida e retorna a razão de umidade

        Args:
            omega: Razão de umidade em kg H₂O/kg ar seco
            nome: Nome da variável

        Returns:
            float: ω validada

        Raises:
            ErroValidacao: Se ω fora da faixa permitida
        """
        if not isinstance(omega, (int, float)):
            raise ErroValidacao(f"{nome} deve ser numérica. Recebido: {type(omega)}")

        if omega < 0 or omega > ValidadorEntradas.config.OMEGA_MAX:
            raise ErroValidacao(
                f"{nome} {omega} fora da faixa "
                f"[0, {ValidadorEntradas.config.OMEGA_MAX}]"
            )

        return float(omega)

    @staticmethod
    def validar_pressao(P: float) -> float:
        """Valida pressão atmosférica"""
        if not isinstance(P, (int, float)):
            raise ErroValidacao(f"Pressão deve ser numérica. Recebido: {type(P)}")

        if P <= 0:
            raise ErroValidacao(f"Pressão deve ser positiva. Recebido: {P}")

        return float(P)

    @staticmethod
    def validar_massa(massa: float, nome: str = "Massa") -> float:
        """Valida massa (deve ser positiva)"""
        if not isinstance(massa, (int, float)):
            raise ErroValidacao(f"{nome} deve ser numérica. Recebido: {type(massa)}")

        if massa <= 0:
            raise ErroValidacao(f"{nome} deve ser positiva. Recebido: {massa}")

        return float(massa)

    @staticmethod
    def validar_parametros_entrada(T: float,
                                   UR: float = None,
                                   omega: float = None) -> Tuple[float, Optional[float], Optional[float]]:
        """
        Valida parâmetros de entrada para criação de estado

        Args:
            T: Temperatura em °C
            UR: Umidade relativa em % (opcional)
            omega: Razão de umidade (opcional)

        Returns:
            Tuple: (T validada, UR ou omega validada)

        Raises:
            ErroValidacao: Se parâmetros inválidos
        """
        T = ValidadorEntradas.validar_temperatura(T)

        if UR is not None and omega is not None:
            raise ErroValidacao("Forneça apenas UR ou omega, não ambos")

        if UR is None and omega is None:
            raise ErroValidacao("Forneça UR ou omega")

        if UR is not None:
            UR = ValidadorEntradas.validar_umidade_relativa(UR)
            return T, UR, None
        else:
            omega = ValidadorEntradas.validar_umidade_absoluta(omega)
            return T, None, omega


class GerenciadorErros:
    """Gerenciador centralizado de erros e avisos"""

    _avisos = []
    _erros = []

    @classmethod
    def adicionar_aviso(cls, mensagem: str):
        """Adiciona aviso à lista"""
        cls._avisos.append(mensagem)
        print(f"⚠️  Aviso: {mensagem}")

    @classmethod
    def adicionar_erro(cls, mensagem: str):
        """Adiciona erro à lista"""
        cls._erros.append(mensagem)
        print(f"❌ Erro: {mensagem}")

    @classmethod
    def obter_avisos(cls):
        """Retorna lista de avisos"""
        return cls._avisos.copy()

    @classmethod
    def obter_erros(cls):
        """Retorna lista de erros"""
        return cls._erros.copy()

    @classmethod
    def limpar_historico(cls):
        """Limpa histórico de avisos e erros"""
        cls._avisos.clear()
        cls._erros.clear()

    @classmethod
    def relatorio(cls) -> str:
        """Gera relatório de avisos e erros"""
        relatorio = "RELATÓRIO DE VALIDAÇÃO\n"
        relatorio += "=" * 50 + "\n"
        relatorio += f"Avisos: {len(cls._avisos)}\n"
        relatorio += f"Erros: {len(cls._erros)}\n"
        return relatorio