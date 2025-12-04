import numpy as np
from typing import List
from models.estado_ar import EstadoAr
from core.propriedades import CalculadoraPropriedades
from utils.validacoes import ValidadorEntradas, ErroValidacao


class ProcessosPsicrometricos:
    """
    Implementa processos psicrométricos:
    - Trajetória sensível (ω constante)
    - Trajetória saturada (UR = 100%)
    - Mistura de correntes
    - Resfriamento com desumidificação
    """

    def __init__(self, calc_props: CalculadoraPropriedades):
        """
        Inicializa processador com calculadora de propriedades

        Args:
            calc_props: Instância de CalculadoraPropriedades
        """
        self.calc = calc_props

    # ========== TRAJETÓRIA SENSÍVEL ==========

    def trajetoria_sensivel(self, estado_inicial: EstadoAr,
                            T_final: float) -> EstadoAr:
        """
        Processo sensível: ω (razão de umidade) constante.
        Aquecimento ou resfriamento sem mudança de umidade.

        No diagrama psicrométrico: linha diagonal descendente (para baixa UR)

        Args:
            estado_inicial: EstadoAr inicial
            T_final: Temperatura final em °C

        Returns:
            EstadoAr: Estado final após trajetória sensível
        """
        if not estado_inicial.esta_valido():
            raise ErroValidacao("Estado inicial inválido ou incompleto")

        T_final = ValidadorEntradas.validar_temperatura(T_final)
        omega = estado_inicial.umidade_absoluta

        return self._criar_estado(T_final, omega=omega)

    def gerar_trajetoria_sensivel(self, estado_inicial: EstadoAr,
                                  T_final: float,
                                  num_pontos: int = 20) -> List[EstadoAr]:
        """
        Gera lista de estados interpolados na trajetória sensível.

        Args:
            estado_inicial: EstadoAr inicial
            T_final: Temperatura final em °C
            num_pontos: Número de pontos para interpolar

        Returns:
            List[EstadoAr]: Lista com estados interpolados
        """
        T_inicial = estado_inicial.temperatura
        T_range = np.linspace(T_inicial, T_final, num_pontos)

        trajetoria = []
        for T in T_range:
            estado = self.trajetoria_sensivel(estado_inicial, T)
            trajetoria.append(estado)

        return trajetoria

    # ========== MISTURA DE CORRENTES ==========

    def mistura_correntes(self, estado1: EstadoAr, estado2: EstadoAr,
                          massa1: float, massa2: float) -> EstadoAr:
        """
        Mistura de duas correntes de ar úmido.

        Balanço de massa e energia:
        - T_mix = (m1×T1 + m2×T2) / (m1 + m2)
        - ω_mix = (m1×ω1 + m2×ω2) / (m1 + m2)
        - h_mix = (m1×h1 + m2×h2) / (m1 + m2)

        Args:
            estado1, estado2: EstadoAr das correntes 1 e 2
            massa1, massa2: Massas de ar seco em kg

        Returns:
            EstadoAr: Estado da mistura
        """
        if not (estado1.esta_valido() and estado2.esta_valido()):
            raise ErroValidacao("Um ou ambos estados são inválidos")

        massa1 = ValidadorEntradas.validar_massa(massa1, "Massa 1")
        massa2 = ValidadorEntradas.validar_massa(massa2, "Massa 2")

        massa_total = massa1 + massa2

        # Balanço de temperatura e umidade
        T_mix = (estado1.temperatura * massa1 + estado2.temperatura * massa2) / massa_total
        omega_mix = (estado1.umidade_absoluta * massa1 + estado2.umidade_absoluta * massa2) / massa_total
        h_mix = (estado1.entalpia * massa1 + estado2.entalpia * massa2) / massa_total

        estado_mix = self._criar_estado(T_mix, omega=omega_mix)

        return estado_mix

    def gerar_trajetoria_mistura(self, estado1: EstadoAr, estado2: EstadoAr,
                                 massa_total: float,
                                 num_pontos: int = 20) -> List[EstadoAr]:
        """
        Gera trajetória de mistura variando proporção entre duas correntes.

        Args:
            estado1, estado2: EstadoAr das correntes
            massa_total: Massa total constante
            num_pontos: Número de pontos para interpolar

        Returns:
            List[EstadoAr]: Trajetória da mistura
        """
        proporcoes = np.linspace(0, 1, num_pontos)
        trajetoria = []

        for prop in proporcoes:
            m1 = massa_total * prop
            m2 = massa_total * (1 - prop)

            if m1 > 0 and m2 > 0:
                estado = self.mistura_correntes(estado1, estado2, m1, m2)
                trajetoria.append(estado)

        return trajetoria

    # ========== RESFRIAMENTO COM DESUMIDIFICAÇÃO ==========

    def resfriar_com_desumidificacao(self, estado_inicial: EstadoAr,
                                     T_final: float) -> tuple:
        """
        Resfriamento com possível desumidificação.

        Processo em duas etapas:
        1. Resfriamento sensível até UR = 100% (ponto de orvalho)
        2. Resfriamento saturado (UR = 100%) até T_final

        Args:
            estado_inicial: EstadoAr inicial
            T_final: Temperatura final em °C

        Returns:
            tuple: (estado_final, ponto_saturacao, descricao)
        """
        if not estado_inicial.esta_valido():
            raise ErroValidacao("Estado inicial inválido")

        T_final = ValidadorEntradas.validar_temperatura(T_final)

        # Ponto de saturação (Td = T)
        T_ponto_sat = estado_inicial.ponto_orvalho

        if T_final >= T_ponto_sat:
            # Não há mudança de fase, apenas resfriamento sensível
            estado_final = self.trajetoria_sensivel(estado_inicial, T_final)
            descricao = "Resfriamento sensível (sem desumidificação)"
            return estado_final, None, descricao
        else:
            # Com desumidificação
            estado_sat = self.trajetoria_sensivel(estado_inicial, T_ponto_sat)

            # Depois resfriamento saturado
            omega_final = self.calc.razao_umidade_de_ponto_orvalho(T_final)
            estado_final = self._criar_estado(T_final, omega=omega_final)

            descricao = f"Resfriamento com desumidificação (até {T_ponto_sat:.1f}°C, depois saturado)"
            return estado_final, estado_sat, descricao

    # ========== AQUECIMENTO ISOCÓRICO ==========

    def aquecimento_isocórico(self, estado_inicial: EstadoAr,
                              T_final: float) -> EstadoAr:
        """
        Aquecimento isobárico com volume específico constante.
        Equivalente a trajetória sensível no diagrama psicrométrico.

        Args:
            estado_inicial: EstadoAr inicial
            T_final: Temperatura final em °C

        Returns:
            EstadoAr: Estado final
        """
        return self.trajetoria_sensivel(estado_inicial, T_final)

    # ========== SATURAÇÃO ADIABÁTICA ==========

    def saturacao_adiabatica(self, estado_inicial: EstadoAr) -> EstadoAr:
        """
        Processo de saturação adiabática (temperatura de bulbo úmido).

        Neste processo, o ar atinge UR = 100% com entalpia constante.

        Args:
            estado_inicial: EstadoAr inicial

        Returns:
            EstadoAr: Estado saturado com mesma entalpia
        """
        if not estado_inicial.esta_valido():
            raise ErroValidacao("Estado inicial inválido")

        h_const = estado_inicial.entalpia

        # Busca temperatura de bulbo úmido que mantém h constante
        # Iteração numérica
        T_wb = self._encontrar_temperatura_bulbo_umido(h_const)
        omega_sat = self.calc.razao_umidade_de_ponto_orvalho(T_wb)

        estado_sat = self._criar_estado(T_wb, omega=omega_sat)

        return estado_sat

    # ========== MÉTODOS AUXILIARES PRIVADOS ==========

    def _criar_estado(self, T: float, UR: float = None,
                      omega: float = None) -> EstadoAr:
        """
        Cria um EstadoAr completo a partir dos parâmetros fornecidos.

        Args:
            T: Temperatura em °C
            UR: Umidade relativa em %
            omega: Razão de umidade

        Returns:
            EstadoAr: Estado completo
        """
        T = ValidadorEntradas.validar_temperatura(T)

        if UR is not None:
            UR = ValidadorEntradas.validar_umidade_relativa(UR)
            omega = self.calc.razao_umidade_de_UR(T, UR)
        elif omega is not None:
            omega = ValidadorEntradas.validar_umidade_absoluta(omega)
            UR = self.calc.umidade_relativa_de_omega(T, omega)
        else:
            raise ErroValidacao("Forneça UR ou omega")

        Pv = self.calc.pressao_vapor_real(T, UR)
        entalpia = self.calc.entalpia_ar_umido(T, omega)
        Td = self.calc.ponto_orvalho_tetens(Pv)

        return EstadoAr(
            temperatura=T,
            umidade_relativa=UR,
            umidade_absoluta=omega,
            entalpia=entalpia,
            ponto_orvalho=Td
        )

    def _encontrar_temperatura_bulbo_umido(self, h_target: float,
                                           tolerancia: float = 1e-4) -> float:
        """
        Encontra temperatura de bulbo úmido por iteração numérica.
        Busca a temperatura onde UR=100% e h=h_target.

        Args:
            h_target: Entalpia alvo
            tolerancia: Tolerância de convergência

        Returns:
            float: Temperatura de bulbo úmido em °C
        """
        # Busca binária
        T_min = -50
        T_max = 50

        for _ in range(100):
            T_mid = (T_min + T_max) / 2
            omega_sat = self.calc.razao_umidade_de_ponto_orvalho(T_mid)
            h_mid = self.calc.entalpia_ar_umido(T_mid, omega_sat)

            if abs(h_mid - h_target) < tolerancia:
                return T_mid

            if h_mid < h_target:
                T_min = T_mid
            else:
                T_max = T_mid

        return (T_min + T_max) / 2

    def resumo_processo(self, estado1: EstadoAr, estado2: EstadoAr,
                        nome_processo: str = "Processo") -> str:
        """
        Gera resumo de um processo entre dois estados.

        Args:
            estado1, estado2: EstadoAr inicial e final
            nome_processo: Nome do processo

        Returns:
            str: Resumo formatado
        """
        dT = estado2.temperatura - estado1.temperatura
        domega = estado2.umidade_absoluta - estado1.umidade_absoluta
        dh = estado2.entalpia - estado1.entalpia

        resumo = f"\n{'=' * 60}\n"
        resumo += f"{nome_processo.upper()}\n"
        resumo += f"{'=' * 60}\n"
        resumo += f"ΔT      = {dT:+.2f}°C\n"
        resumo += f"Δω      = {domega:+.6f} kg H₂O/kg ar\n"
        resumo += f"Δh      = {dh:+.2f} kJ/kg ar\n"
        resumo += f"\nEstado Final: {estado2.resumo()}\n"

        return resumo