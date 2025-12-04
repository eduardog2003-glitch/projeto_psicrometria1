from typing import List, Dict, Optional
from models.estado_ar import EstadoAr
from core.propriedades import CalculadoraPropriedades
from core.processos import ProcessosPsicrometricos
from utils.validacoes import ValidadorEntradas, ErroValidacao


class GerenciadorEstados:
    """
    Coordena criação, manipulação e análise de estados psicrométricos.
    Interface unificada para propriedades e processos.
    """

    def __init__(self, pressao_atm: float = None):
        """
        Inicializa o gerenciador

        Args:
            pressao_atm: Pressão atmosférica em kPa (opcional)
        """
        self.calc_props = CalculadoraPropriedades(pressao_atm)
        self.processos = ProcessosPsicrometricos(self.calc_props)
        self.estados_armazenados: Dict[str, EstadoAr] = {}

    # ========== CRIAÇÃO DE ESTADOS ==========

    def criar_estado(self, T: float, UR: float = None,
                     omega: float = None, nome: str = None) -> EstadoAr:
        """
        Cria um novo estado psicrométrico completo.

        Args:
            T: Temperatura em °C
            UR: Umidade relativa em % (fornecer UR ou omega)
            omega: Razão de umidade (fornecer UR ou omega)
            nome: Nome identificador do estado (opcional)

        Returns:
            EstadoAr: Estado completo
        """
        T, UR_val, omega_val = ValidadorEntradas.validar_parametros_entrada(T, UR, omega)

        if UR_val is not None:
            omega = self.calc_props.razao_umidade_de_UR(T, UR_val)
        else:
            UR_val = self.calc_props.umidade_relativa_de_omega(T, omega_val)

        Pv = self.calc_props.pressao_vapor_real(T, UR_val)
        entalpia = self.calc_props.entalpia_ar_umido(T, omega)
        Td = self.calc_props.ponto_orvalho_tetens(Pv)

        estado = EstadoAr(
            temperatura=T,
            umidade_relativa=UR_val,
            umidade_absoluta=omega,
            entalpia=entalpia,
            ponto_orvalho=Td
        )

        if nome:
            self.armazenar_estado(nome, estado)

        return estado

    def criar_estado_de_bulbo_umido(self, T: float, T_wb: float,
                                    nome: str = None) -> EstadoAr:
        """
        Cria estado a partir de temperatura de bulbo seco e bulbo úmido.

        Args:
            T: Temperatura de bulbo seco em °C
            T_wb: Temperatura de bulbo úmido em °C
            nome: Nome identificador (opcional)

        Returns:
            EstadoAr: Estado calculado
        """
        T = ValidadorEntradas.validar_temperatura(T)
        T_wb = ValidadorEntradas.validar_temperatura(T_wb)

        if T_wb > T:
            raise ErroValidacao("Temperatura de bulbo úmido não pode ser maior que bulbo seco")

        # Entalpia do estado saturado a T_wb é constante
        omega_sat = self.calc_props.razao_umidade_de_ponto_orvalho(T_wb)
        h_wb = self.calc_props.entalpia_ar_umido(T_wb, omega_sat)

        # Encontra ω que mantém h=h_wb na temperatura T
        omega = self._encontrar_omega_de_entalpia_constante(T, h_wb)

        estado = self.criar_estado(T, omega=omega, nome=nome)

        return estado

    def criar_estado_de_ponto_orvalho(self, T: float, Td: float,
                                      nome: str = None) -> EstadoAr:
        """
        Cria estado a partir de temperatura de bulbo seco e ponto de orvalho.

        Args:
            T: Temperatura de bulbo seco em °C
            Td: Ponto de orvalho em °C
            nome: Nome identificador (opcional)

        Returns:
            EstadoAr: Estado calculado
        """
        T = ValidadorEntradas.validar_temperatura(T)
        Td = ValidadorEntradas.validar_temperatura(Td)

        if Td > T:
            raise ErroValidacao("Ponto de orvalho não pode ser maior que temperatura")

        omega = self.calc_props.razao_umidade_de_ponto_orvalho(Td)
        estado = self.criar_estado(T, omega=omega, nome=nome)

        return estado

    # ========== ARMAZENAMENTO E RECUPERAÇÃO ==========

    def armazenar_estado(self, nome: str, estado: EstadoAr):
        """
        Armazena um estado com nome identificador.

        Args:
            nome: Nome único do estado
            estado: EstadoAr a armazenar
        """
        if not estado.esta_valido():
            raise ErroValidacao("Estado inválido não pode ser armazenado")

        self.estados_armazenados[nome] = estado
        print(f"✓ Estado '{nome}' armazenado")

    def recuperar_estado(self, nome: str) -> EstadoAr:
        """
        Recupera um estado armazenado.

        Args:
            nome: Nome do estado

        Returns:
            EstadoAr: Estado armazenado
        """
        if nome not in self.estados_armazenados:
            raise ErroValidacao(f"Estado '{nome}' não encontrado")

        return self.estados_armazenados[nome]

    def listar_estados(self) -> Dict[str, EstadoAr]:
        """Retorna dicionário de todos os estados armazenados"""
        return self.estados_armazenados.copy()

    def limpar_estados(self):
        """Remove todos os estados armazenados"""
        self.estados_armazenados.clear()
        print("✓ Todos os estados foram removidos")

    # ========== OPERAÇÕES COM ESTADOS ==========

    def imprimir_estado(self, estado: EstadoAr, titulo: str = ""):
        """Imprime estado de forma formatada"""
        if titulo:
            print(f"\n{'=' * 60}")
            print(f"{titulo}")
            print(f"{'=' * 60}")
        print(estado)

    def comparar_estados(self, estado1: EstadoAr, estado2: EstadoAr,
                         nome1: str = "Estado 1",
                         nome2: str = "Estado 2") -> str:
        """
        Compara dois estados e retorna análise.

        Args:
            estado1, estado2: Estados a comparar
            nome1, nome2: Nomes dos estados

        Returns:
            str: Análise formatada das diferenças
        """
        if not (estado1.esta_valido() and estado2.esta_valido()):
            raise ErroValidacao("Um ou ambos estados são inválidos")

        analise = f"\n{'=' * 60}\n"
        analise += f"COMPARAÇÃO: {nome1} vs {nome2}\n"
        analise += f"{'=' * 60}\n"

        props = [
            ('Temperatura (°C)', estado1.temperatura, estado2.temperatura),
            ('Umidade Relativa (%)', estado1.umidade_relativa, estado2.umidade_relativa),
            ('Razão de Umidade', estado1.umidade_absoluta, estado2.umidade_absoluta),
            ('Entalpia (kJ/kg)', estado1.entalpia, estado2.entalpia),
            ('Ponto de Orvalho (°C)', estado1.ponto_orvalho, estado2.ponto_orvalho),
        ]

        for prop_nome, val1, val2 in props:
            diff = val2 - val1
            pct_change = (diff / val1 * 100) if val1 != 0 else 0
            analise += f"{prop_nome:25} {val1:12.4f} → {val2:12.4f}  (Δ {diff:+.4f}, {pct_change:+.2f}%)\n"

        return analise

    # ========== PROPRIEDADES ADICIONAIS ==========

    def calcular_volume_especifico(self, estado: EstadoAr) -> float:
        """Calcula volume específico do estado"""
        return self.calc_props.volume_especifico(
            estado.temperatura,
            estado.umidade_absoluta
        )

    def calcular_densidade(self, estado: EstadoAr) -> float:
        """Calcula densidade do estado"""
        return self.calc_props.densidade_ar_umido(
            estado.temperatura,
            estado.umidade_absoluta
        )

    def obter_pressao_atmosferica(self) -> float:
        """Retorna pressão atmosférica configurada"""
        return self.calc_props.obter_pressao()

    def definir_pressao_atmosferica(self, P: float):
        """Define nova pressão atmosférica"""
        self.calc_props.definir_pressao(P)
        print(f"✓ Pressão atmosférica definida para {P} kPa")

    # ========== ACESSOS AOS PROCESSOS ==========

    def trajetoria_sensivel(self, estado_inicial: EstadoAr,
                            T_final: float) -> EstadoAr:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.trajetoria_sensivel(estado_inicial, T_final)

    def gerar_trajetoria_sensivel(self, estado_inicial: EstadoAr,
                                  T_final: float,
                                  num_pontos: int = 20) -> List[EstadoAr]:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.gerar_trajetoria_sensivel(estado_inicial, T_final, num_pontos)

    def mistura_correntes(self, estado1: EstadoAr, estado2: EstadoAr,
                          massa1: float, massa2: float) -> EstadoAr:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.mistura_correntes(estado1, estado2, massa1, massa2)

    def gerar_trajetoria_mistura(self, estado1: EstadoAr, estado2: EstadoAr,
                                 massa_total: float,
                                 num_pontos: int = 20) -> List[EstadoAr]:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.gerar_trajetoria_mistura(
            estado1, estado2, massa_total, num_pontos
        )

    def resfriar_com_desumidificacao(self, estado_inicial: EstadoAr,
                                     T_final: float) -> tuple:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.resfriar_com_desumidificacao(estado_inicial, T_final)

    def saturacao_adiabatica(self, estado_inicial: EstadoAr) -> EstadoAr:
        """Delega para ProcessosPsicrometricos"""
        return self.processos.saturacao_adiabatica(estado_inicial)

    # ========== MÉTODOS AUXILIARES PRIVADOS ==========

    def _encontrar_omega_de_entalpia_constante(self, T: float,
                                               h_target: float,
                                               tolerancia: float = 1e-4) -> float:
        """
        Encontra razão de umidade que mantém entalpia constante.

        Args:
            T: Temperatura em °C
            h_target: Entalpia alvo
            tolerancia: Tolerância de convergência

        Returns:
            float: Razão de umidade ω
        """
        omega_min = 0
        omega_max = 0.05

        for _ in range(100):
            omega_mid = (omega_min + omega_max) / 2
            h_mid = self.calc_props.entalpia_ar_umido(T, omega_mid)

            if abs(h_mid - h_target) < tolerancia:
                return omega_mid

            if h_mid < h_target:
                omega_min = omega_mid
            else:
                omega_max = omega_mid

        return (omega_min + omega_max) / 2

    # ========== RESUMO E INFORMAÇÕES ==========

    def resumo(self) -> str:
        """Retorna resumo da configuração atual"""
        resumo = f"\n{'=' * 60}\n"
        resumo += "GERENCIADOR DE ESTADOS PSICROMÉTRICOS\n"
        resumo += f"{'=' * 60}\n"
        resumo += f"Pressão atmosférica: {self.obter_pressao_atmosferica()} kPa\n"
        resumo += f"Estados armazenados: {len(self.estados_armazenados)}\n"

        if self.estados_armazenados:
            resumo += "\nEstados:\n"
            for nome, estado in self.estados_armazenados.items():
                resumo += f"  • {nome}: {estado.resumo()}\n"

        return resumo