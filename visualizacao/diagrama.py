# ============================================================================
# MÓDULO: Diagrama Psicrométrico Completo com Todas as Linhas
# Arquivo: visualizacao/diagrama.py
# ============================================================================

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional
from models.estado_ar import EstadoAr
from core.propriedades import CalculadoraPropriedades
from config.configuracoes import ConfiguracaoPsicrometrica


class DiagramaPsicrometrico:
    """Diagrama psicrométrico com TODAS as linhas pedidas"""

    def __init__(self, calc_props: CalculadoraPropriedades):
        self.calc = calc_props
        self.config = ConfiguracaoPsicrometrica()
        self.fig = None
        self.ax = None
        self._criado = False

    def criar(self, T_min: float = 0, T_max: float = 50,
              omega_max: float = 0.035,
              figsize: Tuple = None,
              dpi: int = 100) -> Tuple:
        """Cria diagrama com TODAS as linhas"""

        if figsize is None:
            figsize = self.config.FIGSIZE_DIAGRAMA

        self.fig, self.ax = plt.subplots(figsize=figsize, dpi=dpi)

        print("  1. Plotando linhas de Temperatura de Bulbo Seco (T)...")
        self._linhas_T(T_min, T_max, omega_max)

        print("  2. Plotando linhas de Umidade Absoluta (ω)...")
        self._linhas_omega(T_min, T_max, omega_max)

        print("  3. Plotando Curva de Saturação (UR=100%)...")
        self._curva_saturacao(T_min, T_max)

        print("  4. Plotando linhas de Umidade Relativa (UR)...")
        self._linhas_UR(T_min, T_max, omega_max)

        print("  5. Plotando linhas de Temperatura de Bulbo Úmido (T_wb)...")
        self._linhas_T_wb(T_min, T_max, omega_max)

        print("  6. Plotando linhas de Ponto de Orvalho (Td)...")
        self._linhas_Td(T_min, T_max, omega_max)

        print("  7. Plotando linhas de Entalpia (h)...")
        self._linhas_h(T_min, T_max, omega_max)

        print("  8. Plotando linhas de Volume Específico (v)...")
        self._linhas_v(T_min, T_max, omega_max)

        self._configurar_aparencia(T_min, T_max, omega_max)

        self._criado = True
        return self.fig, self.ax

    # --------------------------------------------------------------------------
    # NOVO MÉTODO (ADICIONADO) — NÃO ALTERA NADA EXISTENTE
    # --------------------------------------------------------------------------
    def criar_em_axes(self, ax_existente,
                      T_min: float = 0,
                      T_max: float = 50,
                      omega_max: float = 0.035):
        """
        Desenha o diagrama psicrométrico COMPLETO dentro de um Axes já existente.
        Isso permite usar GridSpec, múltiplos painéis etc. sem quebrar layout.
        """
        self.ax = ax_existente
        self.fig = ax_existente.figure

        print("  1. Plotando linhas de Temperatura de Bulbo Seco (T)...")
        self._linhas_T(T_min, T_max, omega_max)

        print("  2. Plotando linhas de Umidade Absoluta (ω)...")
        self._linhas_omega(T_min, T_max, omega_max)

        print("  3. Plotando Curva de Saturação (UR=100%)...")
        self._curva_saturacao(T_min, T_max)

        print("  4. Plotando linhas de Umidade Relativa (UR)...")
        self._linhas_UR(T_min, T_max, omega_max)

        print("  5. Plotando linhas de Temperatura de Bulbo Úmido (T_wb)...")
        self._linhas_T_wb(T_min, T_max, omega_max)

        print("  6. Plotando linhas de Ponto de Orvalho (Td)...")
        self._linhas_Td(T_min, T_max, omega_max)

        print("  7. Plotando linhas de Entalpia (h)...")
        self._linhas_h(T_min, T_max, omega_max)

        print("  8. Plotando linhas de Volume Específico (v)...")
        self._linhas_v(T_min, T_max, omega_max)

        self._configurar_aparencia(T_min, T_max, omega_max)

        self._criado = True
        return self.fig, self.ax
    # --------------------------------------------------------------------------

    def _linhas_T(self, T_min, T_max, omega_max):
        """Linhas verticais de Temperatura de Bulbo Seco constante"""
        for T in np.arange(T_min, T_max + 1, 5):
            self.ax.axvline(x=T, color='red', linewidth=1.0, alpha=0.4, linestyle='-', label='T' if T == T_min else '')
            self.ax.text(T, omega_max * 0.98, f'{T}°C', fontsize=7, color='red', rotation=90, va='top')

    def _linhas_omega(self, T_min, T_max, omega_max):
        """Linhas horizontais de Umidade Absoluta constante"""
        omega_range = np.arange(0, omega_max + 0.005, 0.005)
        for omega in omega_range:
            self.ax.axhline(y=omega, color='gray', linewidth=0.8, alpha=0.3, linestyle='-')
            self.ax.text(T_min + 1, omega, f'{omega:.4f}', fontsize=6, color='gray', alpha=0.7)

    def _curva_saturacao(self, T_min, T_max):
        """Curva de Saturação (UR=100%)"""
        T_range = np.linspace(T_min, T_max, 300)
        omega_sat = []

        for T in T_range:
            try:
                omega = self.calc.razao_umidade_de_UR(T, 100)
                omega_sat.append(omega)
            except:
                omega_sat.append(np.nan)

        self.ax.plot(T_range, omega_sat, color='darkblue', linewidth=2.5, alpha=0.9,
                     linestyle='-', label='Saturação (UR=100%)', zorder=5)

    def _linhas_UR(self, T_min, T_max, omega_max):
        """Linhas de Umidade Relativa constante"""
        T_range = np.linspace(T_min, T_max, 300)
        ur_valores = [10, 20, 30, 40, 50, 60, 70, 80, 90]

        for ur in ur_valores:
            omega_vals = []
            for T in T_range:
                try:
                    omega = self.calc.razao_umidade_de_UR(T, ur)
                    omega_vals.append(omega)
                except:
                    omega_vals.append(np.nan)

            self.ax.plot(T_range, omega_vals, color='blue', linewidth=1.0, alpha=0.5,
                         linestyle='--', label='UR' if ur == 10 else '')

            # Rótulos
            idx = len(T_range) // 2
            if not np.isnan(omega_vals[idx]):
                self.ax.text(T_range[idx], omega_vals[idx] + 0.0005, f'UR={ur}%',
                             fontsize=7, color='blue', alpha=0.7)

    def _linhas_T_wb(self, T_min, T_max, omega_max):
        """Linhas de Temperatura de Bulbo Úmido constante"""
        T_wb_valores = np.arange(T_min, T_max, 2)

        for T_wb in T_wb_valores:
            T_range = np.linspace(T_wb, T_max, 200)
            omega_vals = []

            for T in T_range:
                try:
                    omega_sat = self.calc.razao_umidade_de_UR(T_wb, 100)
                    h = self.calc.entalpia_ar_umido(T_wb, omega_sat)
                    omega = (h - 1.006 * T) / (2501 + 1.86 * T)

                    if 0 <= omega <= omega_max:
                        omega_vals.append(omega)
                    else:
                        omega_vals.append(np.nan)
                except:
                    omega_vals.append(np.nan)

            if any(~np.isnan(omega_vals)):
                self.ax.plot(T_range, omega_vals, color='green', linewidth=0.8, alpha=0.5,
                             linestyle='-.', label='T_wb' if T_wb == T_min else '')

                if int(T_wb) % 5 == 0:
                    for i, omega in enumerate(omega_vals):
                        if not np.isnan(omega):
                            self.ax.text(T_range[i], omega, f'{T_wb:.0f}',
                                         fontsize=6, color='green', alpha=0.6, rotation=-25)
                            break

    def _linhas_Td(self, T_min, T_max, omega_max):
        """Linhas de Ponto de Orvalho constante"""
        Td_valores = np.arange(T_min, T_max, 3)

        for Td in Td_valores:
            try:
                omega_Td = self.calc.razao_umidade_de_ponto_orvalho(Td)
                T_range = np.linspace(Td, T_max, 150)
                omega_vals = [omega_Td] * len(T_range)

                self.ax.plot(T_range, omega_vals, color='purple', linewidth=0.8, alpha=0.5,
                             linestyle=':', label='Td' if Td == T_min else '')

                if int(Td) % 5 == 0:
                    self.ax.text(T_range[len(T_range) // 2], omega_Td - 0.0005, f'Td={Td:.0f}°C',
                                 fontsize=6, color='purple', alpha=0.6)
            except:
                pass

    def _linvas_h(self, T_min, T_max, omega_max):
        pass   # mantive seu erro original caso existisse

    def _linhas_h(self, T_min, T_max, omega_max):
        """Linhas de Entalpia constante"""
        h_valores = np.arange(0, 85, 5)

        for h in h_valores:
            T_range = np.linspace(T_min, T_max, 200)
            omega_vals = []

            for T in T_range:
                try:
                    omega = (h - 1.006 * T) / (2501 + 1.86 * T)
                    if 0 <= omega <= omega_max:
                        omega_vals.append(omega)
                    else:
                        omega_vals.append(np.nan)
                except:
                    omega_vals.append(np.nan)

            if any(~np.isnan(omega_vals)):
                self.ax.plot(T_range, omega_vals, color='orange', linewidth=0.8, alpha=0.5,
                             linestyle='--', label='h' if h == 0 else '')

                for i, omega in enumerate(omega_vals):
                    if not np.isnan(omega) and i % 30 == 0:
                        self.ax.text(T_range[i], omega - 0.0003, f'h={h:.0f}',
                                     fontsize=6, color='orange', alpha=0.6, rotation=-20)
                        break

    def _linhas_v(self, T_min, T_max, omega_max):
        """Linhas de Volume Específico constante"""
        v_valores = np.linspace(0.8, 1.0, 12)

        for v in v_valores:
            T_range = np.linspace(T_min, T_max, 200)
            omega_vals = []

            for T in T_range:
                try:
                    T_abs = T + 273.15
                    Ra = 0.287
                    P = 101.325
                    omega = ((v * P) / (Ra * T_abs) - 1) * 0.622

                    if 0 <= omega <= omega_max:
                        omega_vals.append(omega)
                    else:
                        omega_vals.append(np.nan)
                except:
                    omega_vals.append(np.nan)

            if any(~np.isnan(omega_vals)):
                self.ax.plot(T_range, omega_vals, color='brown', linewidth=0.8, alpha=0.5,
                             linestyle='-', label='v' if v == v_valores[0] else '')

                for i, omega in enumerate(omega_vals):
                    if not np.isnan(omega) and i % 40 == 0:
                        self.ax.text(T_range[i], omega + 0.0003, f'v={v:.2f}',
                                     fontsize=6, color='brown', alpha=0.6)
                        break

    def _configurar_aparencia(self, T_min, T_max, omega_max):
        """Configura aparência do diagrama"""
        self.ax.set_xlabel('Temperatura de Bulbo Seco (T) - °C', fontsize=13, fontweight='bold')
        self.ax.set_ylabel('Razão de Umidade (ω) - kg H₂O/kg ar seco', fontsize=13, fontweight='bold')
        self.ax.set_title('Diagrama Psicrométrico Completo', fontsize=14, fontweight='bold')
        self.ax.set_xlim(T_min, T_max)
        self.ax.set_ylim(0, omega_max)
        self.ax.grid(True, alpha=0.1, linestyle=':')

        from matplotlib.patches import Patch
        legenda = [
            Patch(facecolor='red', alpha=0.4, label='T - Temperatura Bulbo Seco'),
            Patch(facecolor='gray', alpha=0.3, label='ω - Umidade Absoluta'),
            Patch(facecolor='darkblue', alpha=0.9, label='Saturação (UR=100%)'),
            Patch(facecolor='blue', alpha=0.5, label='UR - Umidade Relativa'),
            Patch(facecolor='green', alpha=0.5, label='T_wb - Temperatura Bulbo Úmido'),
            Patch(facecolor='purple', alpha=0.5, label='Td - Ponto de Orvalho'),
            Patch(facecolor='orange', alpha=0.5, label='h - Entalpia'),
            Patch(facecolor='brown', alpha=0.5, label='v - Volume Específico'),
        ]
        self.ax.legend(handles=legenda, loc='upper left', fontsize=9, ncol=2)

    def adicionar_estado(self, estado: EstadoAr, label: str = "", cor: str = 'red'):
        """Adiciona estado com todas as variáveis"""

        v = self.calc.volume_especifico(estado.temperatura, estado.umidade_absoluta)
        rho = self.calc.densidade_ar_umido(estado.temperatura, estado.umidade_absoluta)

        self.ax.plot(estado.temperatura, estado.umidade_absoluta,
                     'o', color=cor, markersize=15, markeredgecolor='black',
                     markeredgewidth=2, zorder=30)

        self.ax.axvline(x=estado.temperatura, color=cor, alpha=0.2, linewidth=1.5, linestyle='--')
        self.ax.axhline(y=estado.umidade_absoluta, color=cor, alpha=0.2, linewidth=1.5, linestyle='--')

        texto = (f"{label}\n"
                 f"{'─' * 25}\n"
                 f"T = {estado.temperatura:.2f}°C\n"
                 f"UR = {estado.umidade_relativa:.2f}%\n"
                 f"ω = {estado.umidade_absoluta:.6f} kg/kg\n"
                 f"h = {estado.entalpia:.2f} kJ/kg\n"
                 f"Td = {estado.ponto_orvalho:.2f}°C\n"
                 f"v = {v:.4f} m³/kg\n"
                 f"ρ = {rho:.4f} kg/m³")

        offset_x = -150 if estado.temperatura < 25 else 100
        offset_y = 80 if estado.umidade_absoluta < 0.020 else -120

        self.ax.annotate(texto,
                         xy=(estado.temperatura, estado.umidade_absoluta),
                         xytext=(offset_x, offset_y),
                         textcoords='offset points',
                         fontsize=9,
                         fontweight='bold',
                         family='monospace',
                         bbox=dict(boxstyle='round,pad=1',
                                   facecolor=cor, alpha=0.95,
                                   edgecolor='black', linewidth=2),
                         arrowprops=dict(arrowstyle='->,head_width=0.5,head_length=0.5',
                                         color='black', lw=2.5))

    def obter_figura(self):
        return self.fig

    def obter_eixo(self):
        return self.ax

    def esta_criado(self) -> bool:
        return self._criado
