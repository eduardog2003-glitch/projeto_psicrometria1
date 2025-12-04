import numpy as np
from config.configuracoes import ConfiguracaoPsicrometrica
from utils.validacoes import ValidadorEntradas, ErroValidacao


class CalculadoraPropriedades:
    """
    Realiza todos os cálculos de propriedades termodinâmicas do ar úmido.

    Métodos:
        - Pressão de saturação (Tetens)
        - Ponto de orvalho (inverso de Tetens)
        - Pressão de vapor real
        - Razão de umidade
        - Umidade relativa
        - Entalpia do ar úmido
    """

    def __init__(self, pressao_atm: float = None):
        """
        Inicializa a calculadora

        Args:
            pressao_atm: Pressão atmosférica em kPa (padrão: 101.325)
        """
        if pressao_atm is None:
            pressao_atm = ConfiguracaoPsicrometrica.PRESSAO_PADRAO

        self.P = ValidadorEntradas.validar_pressao(pressao_atm)
        self.config = ConfiguracaoPsicrometrica()

    # ========== PRESSÃO DE SATURAÇÃO ==========

    def pressao_saturacao_tetens(self, T: float) -> float:
        """
        Calcula pressão de vapor saturado usando fórmula de Tetens (Wagner).

        Válida para: -50°C < T < 50°C

        Args:
            T: Temperatura em °C

        Returns:
            float: Pressão de vapor saturado em kPa
        """
        T = ValidadorEntradas.validar_temperatura(T)

        a = self.config.A_TETENS
        b = self.config.B_TETENS
        c = self.config.C_TETENS

        expoente = (a * T) / (b + T)
        Psat = c * np.exp(expoente)

        return float(Psat)

    # ========== PONTO DE ORVALHO ==========

    def ponto_orvalho_tetens(self, Pv: float) -> float:
        """
        Calcula ponto de orvalho (inverso da fórmula de Tetens).

        Args:
            Pv: Pressão de vapor em kPa

        Returns:
            float: Ponto de orvalho em °C
        """
        if Pv <= 0:
            raise ErroValidacao(f"Pressão de vapor deve ser positiva. Recebido: {Pv}")

        a = self.config.A_TETENS
        b = self.config.B_TETENS
        c = self.config.C_TETENS

        razao = Pv / c
        if razao <= 0:
            raise ErroValidacao(f"Razão Pv/c inválida: {razao}")

        ln_razao = np.log(razao)
        numerador = b * ln_razao
        denominador = a - ln_razao

        if denominador == 0:
            raise ErroValidacao("Denominador nulo no cálculo de ponto de orvalho")

        Td = numerador / denominador

        return float(Td)

    # ========== PRESSÃO DE VAPOR ==========

    def pressao_vapor_real(self, T: float, UR: float) -> float:
        """
        Calcula pressão de vapor real a partir de temperatura e umidade relativa.

        Pv = (UR/100) × Psat

        Args:
            T: Temperatura em °C
            UR: Umidade relativa em % (0-100)

        Returns:
            float: Pressão de vapor real em kPa
        """
        T = ValidadorEntradas.validar_temperatura(T)
        UR = ValidadorEntradas.validar_umidade_relativa(UR)

        Psat = self.pressao_saturacao_tetens(T)
        Pv = (UR / 100) * Psat

        return float(Pv)

    # ========== RAZÃO DE UMIDADE ==========

    def razao_umidade_de_UR(self, T: float, UR: float) -> float:
        """
        Calcula razão de umidade (ω) a partir de temperatura e umidade relativa.

        ω = 0.622 × (Pv / (P - Pv))

        Args:
            T: Temperatura em °C
            UR: Umidade relativa em % (0-100)

        Returns:
            float: Razão de umidade em kg H₂O / kg ar seco
        """
        T = ValidadorEntradas.validar_temperatura(T)
        UR = ValidadorEntradas.validar_umidade_relativa(UR)

        Pv = self.pressao_vapor_real(T, UR)
        Ps = self.P - Pv

        if Ps <= 0:
            raise ErroValidacao(f"Pressão do ar seco negativa: {Ps}")

        omega = self.config.EPSILON * (Pv / Ps)

        return float(omega)

    def razao_umidade_de_ponto_orvalho(self, Td: float) -> float:
        """
        Calcula razão de umidade a partir do ponto de orvalho.

        No ponto de orvalho, UR = 100%, então:
        ω = 0.622 × (Psat(Td) / (P - Psat(Td)))

        Args:
            Td: Ponto de orvalho em °C

        Returns:
            float: Razão de umidade em kg H₂O / kg ar seco
        """
        Td = ValidadorEntradas.validar_temperatura(Td)

        Psat_d = self.pressao_saturacao_tetens(Td)
        Ps = self.P - Psat_d

        if Ps <= 0:
            raise ErroValidacao(f"Pressão do ar seco negativa: {Ps}")

        omega = self.config.EPSILON * (Psat_d / Ps)

        return float(omega)

    # ========== UMIDADE RELATIVA ==========

    def umidade_relativa_de_omega(self, T: float, omega: float) -> float:
        """
        Calcula umidade relativa a partir de temperatura e razão de umidade.

        Args:
            T: Temperatura em °C
            omega: Razão de umidade em kg H₂O / kg ar seco

        Returns:
            float: Umidade relativa em % (0-100, clipped)
        """
        T = ValidadorEntradas.validar_temperatura(T)
        omega = ValidadorEntradas.validar_umidade_absoluta(omega)

        Ps = self.P - (omega * self.P) / (self.config.EPSILON + omega)
        Pv = (omega * Ps) / self.config.EPSILON
        Psat = self.pressao_saturacao_tetens(T)

        if Psat == 0:
            raise ErroValidacao("Pressão de saturação nula")

        UR = 100 * (Pv / Psat)
        UR = np.clip(UR, 0, 100)

        return float(UR)

    # ========== ENTALPIA ==========

    def entalpia_ar_umido(self, T: float, omega: float) -> float:
        """
        Calcula entalpia do ar úmido (aproximação linear).

        h = cp_ar × T + ω × (Hlv_ref + cp_vapor × T)
        h ≈ 1.006×T + ω×(2501 + 1.86×T)

        Args:
            T: Temperatura em °C
            omega: Razão de umidade

        Returns:
            float: Entalpia em kJ/kg de ar seco
        """
        T = ValidadorEntradas.validar_temperatura(T)
        omega = ValidadorEntradas.validar_umidade_absoluta(omega)

        h = (self.config.CP_AR_SECO * T +
             omega * (self.config.H_LV_REF + self.config.CP_VAPOR * T))

        return float(h)

    # ========== VOLUME ESPECÍFICO ==========

    def volume_especifico(self, T: float, omega: float) -> float:
        """
        Calcula volume específico do ar úmido.

        v = (Ra × (T + 273.15) / P) × (1 + omega / 0.622)

        Args:
            T: Temperatura em °C
            omega: Razão de umidade

        Returns:
            float: Volume específico em m³/kg ar seco
        """
        T = ValidadorEntradas.validar_temperatura(T)
        omega = ValidadorEntradas.validar_umidade_absoluta(omega)

        T_abs = T + 273.15
        v = (self.config.RA * T_abs / self.P) * (1 + omega / self.config.EPSILON)

        return float(v)

    # ========== DENSIDADE ==========

    def densidade_ar_umido(self, T: float, omega: float) -> float:
        """
        Calcula densidade do ar úmido.

        ρ = 1 / v

        Args:
            T: Temperatura em °C
            omega: Razão de umidade

        Returns:
            float: Densidade em kg/m³
        """
        v = self.volume_especifico(T, omega)

        if v <= 0:
            raise ErroValidacao(f"Volume específico inválido: {v}")

        rho = 1 / v

        return float(rho)

    # ========== MÉTODOS AUXILIARES ==========

    def obter_pressao(self) -> float:
        """Retorna pressão atmosférica configurada"""
        return self.P

    def definir_pressao(self, P: float):
        """Define nova pressão atmosférica"""
        self.P = ValidadorEntradas.validar_pressao(P)

    def resumo_configuracao(self) -> str:
        """Retorna resumo da configuração"""
        return f"Calculadora Psicrométrica | P = {self.P} kPa"