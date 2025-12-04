import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import List, Tuple
from models.estado_ar import EstadoAr
from config.configuracoes import ConfiguracaoPsicrometrica


class FerramantasPlotagem:
    """Funções auxiliares para plotagem no diagrama psicrométrico"""

    config = ConfiguracaoPsicrometrica()

    @staticmethod
    def adicionar_ponto_estado(ax, estado: EstadoAr,
                               rotulo: str = "", cor: str = 'red',
                               tamanho: int = 100, marcador: str = 'o'):
        """
        Adiciona um ponto de estado ao eixo.

        Args:
            ax: Matplotlib axes
            estado: EstadoAr a plotar
            rotulo: Rótulo do ponto
            cor: Cor do ponto
            tamanho: Tamanho do marcador
            marcador: Tipo de marcador
        """
        if not estado.esta_valido():
            print("⚠️  Estado inválido, ponto não adicionado")
            return

        ax.plot(estado.temperatura, estado.umidade_absoluta,
                marcador, color=cor, markersize=tamanho // 10,
                label=rotulo, zorder=5)

        if rotulo:
            offset_x = 1
            offset_y = 0.0005
            ax.annotate(rotulo,
                        xy=(estado.temperatura, estado.umidade_absoluta),
                        xytext=(offset_x, offset_y),
                        textcoords='offset points',
                        fontsize=9, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.3',
                                  facecolor=cor, alpha=0.3))

    @staticmethod
    def adicionar_trajetoria(ax, estados: List[EstadoAr],
                             rotulo: str = "", cor: str = 'orange',
                             estilo: str = '-', largura: float = 2,
                             com_setas: bool = False):
        """
        Adiciona uma trajetória ao eixo.

        Args:
            ax: Matplotlib axes
            estados: Lista de EstadoAr
            rotulo: Rótulo da trajetória
            cor: Cor da linha
            estilo: Estilo da linha ('-', '--', '-.', ':')
            largura: Largura da linha
            com_setas: Se True, adiciona setas indicando direção
        """
        if not estados or len(estados) < 2:
            print("⚠️  Trajetória insuficiente (mínimo 2 pontos)")
            return

        temps = [e.temperatura for e in estados]
        omegas = [e.umidade_absoluta for e in estados]

        ax.plot(temps, omegas, linestyle=estilo, color=cor,
                linewidth=largura, label=rotulo, alpha=0.7, zorder=3)

        if com_setas and len(estados) > 3:
            intervalo = len(estados) // 3
            for i in range(1, len(estados) - 1, intervalo):
                dx = temps[i + 1] - temps[i]
                dy = omegas[i + 1] - omegas[i]
                ax.arrow(temps[i], omegas[i], dx * 0.5, dy * 0.5,
                         head_width=0.0003, head_length=0.5,
                         fc=cor, ec=cor, alpha=0.5)

    @staticmethod
    def adicionar_linha_constante_ur(ax, UR: float,
                                     calc_props,
                                     T_min: float = 0,
                                     T_max: float = 50,
                                     rotulo: bool = False):
        """
        Adiciona linha de UR constante.

        Args:
            ax: Matplotlib axes
            UR: Valor de UR em %
            calc_props: CalculadoraPropriedades
            T_min, T_max: Faixa de temperatura
            rotulo: Se True, adiciona rótulo
        """
        import numpy as np

        T_range = np.linspace(T_min, T_max, 100)
        omega_vals = []

        for T in T_range:
            try:
                omega = calc_props.razao_umidade_de_UR(T, UR)
                omega_vals.append(omega)
            except:
                omega_vals.append(np.nan)

        ax.plot(T_range, omega_vals, color='blue', alpha=0.3,
                linewidth=0.8, zorder=1)

        if rotulo:
            idx = len(T_range) // 2
            if not np.isnan(omega_vals[idx]):
                ax.text(T_range[idx], omega_vals[idx],
                        f"{UR:.0f}%", fontsize=7, color='blue',
                        alpha=0.6, rotation=-30)

    @staticmethod
    def adicionar_linhas_ur(ax, calc_props, T_min: float = 0,
                            T_max: float = 50, omega_max: float = 0.035):
        """
        Adiciona múltiplas linhas de UR constante.

        Args:
            ax: Matplotlib axes
            calc_props: CalculadoraPropriedades
            T_min, T_max: Faixa de temperatura
            omega_max: Máximo valor de omega para plotar
        """
        ur_values = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
        ur_com_rotulo = [30, 60, 100]

        for ur in ur_values:
            com_rotulo = ur in ur_com_rotulo
            FerramantasPlotagem.adicionar_linha_constante_ur(
                ax, ur, calc_props, T_min, T_max, com_rotulo
            )

    @staticmethod
    def adicionar_linhas_isenthalpica(ax, calc_props,
                                      T_min: float = 0,
                                      T_max: float = 50,
                                      omega_max: float = 0.035,
                                      num_linhas: int = 15):
        """
        Adiciona linhas de entalpia constante (bulbo úmido).

        Args:
            ax: Matplotlib axes
            calc_props: CalculadoraPropriedades
            T_min, T_max: Faixa de temperatura
            omega_max: Máximo omega
            num_linhas: Número de linhas de entalpia
        """
        import numpy as np

        h_values = np.linspace(0, 80, num_linhas)
        T_wb_range = np.linspace(T_min, T_max, 100)

        for h in h_values:
            omega_h = []
            for T in T_wb_range:
                omega = (h - 1.006 * T) / (2501 + 1.86 * T)
                if 0 <= omega <= omega_max:
                    omega_h.append(omega)
                else:
                    omega_h.append(np.nan)

            ax.plot(T_wb_range, omega_h, color='green',
                    alpha=0.2, linewidth=0.5, zorder=1)

    @staticmethod
    def configurar_diagrama(ax, T_min: float = 0, T_max: float = 50,
                            omega_max: float = 0.035):
        """
        Configura aparência geral do diagrama.

        Args:
            ax: Matplotlib axes
            T_min, T_max: Faixa de temperatura
            omega_max: Máximo omega
        """
        ax.set_xlabel('Temperatura de Bulbo Seco (°C)',
                      fontsize=12, fontweight='bold')
        ax.set_ylabel('Razão de Umidade ω (kg H₂O/kg ar seco)',
                      fontsize=12, fontweight='bold')
        ax.set_title('Diagrama Psicrométrico',
                     fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle=':')
        ax.set_xlim(T_min, T_max)
        ax.set_ylim(0, omega_max)

        # Legenda customizada
        blue_line = mpatches.Patch(color='blue', alpha=0.3, label='UR Constante')
        green_line = mpatches.Patch(color='green', alpha=0.2, label='h Constante (Bulbo Úmido)')

        ax.legend(handles=[blue_line, green_line],
                  loc='upper left', fontsize=10)

    @staticmethod
    def adicionar_grade_propriedades(ax, estado: EstadoAr):
        """
        Adiciona grade com propriedades do estado em um canto.

        Args:
            ax: Matplotlib axes
            estado: EstadoAr
        """
        texto = (f"T = {estado.temperatura:.2f}°C\n"
                 f"UR = {estado.umidade_relativa:.2f}%\n"
                 f"ω = {estado.umidade_absoluta:.4f}\n"
                 f"h = {estado.entalpia:.2f} kJ/kg\n"
                 f"Td = {estado.ponto_orvalho:.2f}°C")

        ax.text(0.98, 0.98, texto, transform=ax.transAxes,
                fontsize=9, verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                family='monospace')

    @staticmethod
    def adicionar_legenda_customizada(ax):
        """Adiciona legenda customizada ao diagrama"""
        ax.legend(loc='upper left', fontsize=10,
                  framealpha=0.9, edgecolor='black')