#!/usr/bin/env python3
# ============================================================================
# ARQUIVO PRINCIPAL: main.py
# Diagrama Psicrométrico com melhorias visuais para apresentação
# ============================================================================

import sys
import matplotlib.pyplot as plt
from core.gerenciador import GerenciadorEstados


class AplicacaoPsicrometrica:
    """Aplicação principal com diagrama melhorado para apresentação"""

    def __init__(self, pressao_atm: float = 101.325):
        print("\n" + "=" * 80)
        print(" " * 20 + "ANALISADOR PSICROMÉTRICO MODULAR")
        print(" " * 15 + "COM APRESENTAÇÃO DE PROCESSOS PSICROMÉTRICOS")
        print("=" * 80 + "\n")

        self.gerenciador = GerenciadorEstados(pressao_atm)

        # Figura GRANDE para apresentação
        self.fig_global = plt.figure(figsize=(18, 10), dpi=100)
        self.fig_global.suptitle('Diagrama Psicrométrico - Análise de Processos',
                                 fontsize=16, fontweight='bold', y=0.98)

        # Eixo para o diagrama (maior, centro-direita)
        self.ax_diagrama = self.fig_global.add_axes([0.38, 0.08, 0.60, 0.88])

        # Eixo para informações (esquerda)
        self.ax_info = self.fig_global.add_axes([0.02, 0.08, 0.35, 0.88])
        self.ax_info.axis('off')

        # Plotar diagrama base com cores melhoradas
        self._plotar_diagrama_base()

        # Contadores
        self.contador_estados = 0
        self.contador_trajetorias = 0
        self.contador_misturas = 0

        # Cores para cada tipo de processo
        self.cores_estados = ['#FFD700', '#FFA500', '#FF69B4']  # Amarelo, Laranja, Rosa
        self.cores_trajetorias = ['#00CED1', '#32CD32', '#FF4500']  # Turquesa, Verde Limão, Laranja Vermelho

        self.fig_global.canvas.draw_idle()
        plt.pause(0.001)

    def _plotar_diagrama_base(self):
        """Plota todas as linhas do diagrama com cores e estilos melhorados"""
        T_min, T_max, omega_max = 0, 50, 0.035

        print("  Plotando diagrama psicrométrico...")

        import numpy as np

        # 1. LINHAS DE TEMPERATURA (Verticais) - Vermelho claro
        for T in np.arange(T_min, T_max + 1, 5):
            self.ax_diagrama.axvline(x=T, color='#FF6B6B', linewidth=1.2, alpha=0.5, linestyle='-',
                                     label='T (Bulbo Seco)' if T == 0 else '')

        # 2. LINHAS DE UMIDADE ABSOLUTA (Horizontais) - Cinza médio
        omega_range = np.arange(0, omega_max + 0.005, 0.005)
        for omega in omega_range:
            self.ax_diagrama.axhline(y=omega, color='#808080', linewidth=1, alpha=0.3, linestyle='-',
                                     label='ω (Umidade Absoluta)' if omega == 0 else '')

        # 3. CURVA DE SATURAÇÃO - Azul escuro, GROSSA
        T_range = np.linspace(T_min, T_max, 400)
        omega_sat = []
        for T in T_range:
            try:
                omega = self.gerenciador.calc_props.razao_umidade_de_UR(T, 100)
                omega_sat.append(omega)
            except:
                omega_sat.append(np.nan)

        self.ax_diagrama.plot(T_range, omega_sat, color='#0000FF', linewidth=3.5, alpha=0.95,
                              linestyle='-', label='UR=100% (Saturação)', zorder=10)

        # 4. LINHAS DE UMIDADE RELATIVA - Azul claro
        ur_valores = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        for ur in ur_valores:
            omega_vals = []
            for T in T_range:
                try:
                    omega = self.gerenciador.calc_props.razao_umidade_de_UR(T, ur)
                    omega_vals.append(omega)
                except:
                    omega_vals.append(np.nan)

            self.ax_diagrama.plot(T_range, omega_vals, color='#4169E1', linewidth=1.0, alpha=0.5, linestyle='--',
                                  label='UR Constante' if ur == 20 else '')

            # Rótulos de UR
            idx = len(T_range) // 2
            if not np.isnan(omega_vals[idx]) and ur % 20 == 0:
                self.ax_diagrama.text(T_range[idx] + 1, omega_vals[idx], f'{ur}%',
                                      fontsize=9, color='#4169E1', fontweight='bold')

        # 5. LINHAS DE TEMPERATURA DE BULBO ÚMIDO - Verde
        T_wb_valores = np.arange(T_min, T_max, 2.5)
        for T_wb in T_wb_valores:
            T_range_wb = np.linspace(T_wb, T_max, 200)
            omega_vals = []

            for T in T_range_wb:
                try:
                    omega_sat = self.gerenciador.calc_props.razao_umidade_de_UR(T_wb, 100)
                    h = self.gerenciador.calc_props.entalpia_ar_umido(T_wb, omega_sat)
                    omega = (h - 1.006 * T) / (2501 + 1.86 * T)

                    if 0 <= omega <= omega_max:
                        omega_vals.append(omega)
                    else:
                        omega_vals.append(np.nan)
                except:
                    omega_vals.append(np.nan)

            if any(~np.isnan(omega_vals)):
                self.ax_diagrama.plot(T_range_wb, omega_vals, color='#228B22', linewidth=0.9, alpha=0.5, linestyle='-.',
                                      label='T_wb (Bulbo Úmido)' if T_wb == T_min else '')

        # 6. LINHAS DE PONTO DE ORVALHO - Roxo
        Td_valores = np.arange(T_min, T_max, 5)
        for Td in Td_valores:
            try:
                omega_Td = self.gerenciador.calc_props.razao_umidade_de_ponto_orvalho(Td)
                T_range_td = np.linspace(Td, T_max, 150)
                omega_vals = [omega_Td] * len(T_range_td)

                self.ax_diagrama.plot(T_range_td, omega_vals, color='#9370DB', linewidth=0.9, alpha=0.5, linestyle=':',
                                      label='Td (Ponto Orvalho)' if Td == T_min else '')
            except:
                pass

        # 7. LINHAS DE ENTALPIA - Laranja
        h_valores = np.arange(0, 85, 10)
        for h in h_valores:
            T_range_h = np.linspace(T_min, T_max, 200)
            omega_vals = []

            for T in T_range_h:
                try:
                    omega = (h - 1.006 * T) / (2501 + 1.86 * T)
                    if 0 <= omega <= omega_max:
                        omega_vals.append(omega)
                    else:
                        omega_vals.append(np.nan)
                except:
                    omega_vals.append(np.nan)

            if any(~np.isnan(omega_vals)):
                self.ax_diagrama.plot(T_range_h, omega_vals, color='#FF8C00', linewidth=0.9, alpha=0.5, linestyle='--',
                                      label='h (Entalpia)' if h == 0 else '')

        # 8. LINHAS DE VOLUME ESPECÍFICO - Marrom
        v_valores = np.linspace(0.8, 1.0, 8)
        for v in v_valores:
            T_range_v = np.linspace(T_min, T_max, 200)
            omega_vals = []

            for T in T_range_v:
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
                self.ax_diagrama.plot(T_range_v, omega_vals, color='#8B4513', linewidth=0.9, alpha=0.5, linestyle='-',
                                      label='v (Volume Específico)' if v == v_valores[0] else '')

        # Configurações finais
        self.ax_diagrama.set_xlabel('Temperatura de Bulbo Seco (°C)', fontsize=12, fontweight='bold')
        self.ax_diagrama.set_ylabel('Razão de Umidade (kg H₂O/kg ar seco)', fontsize=12, fontweight='bold')
        self.ax_diagrama.set_title('Diagrama Psicrométrico Completo', fontsize=13, fontweight='bold')
        self.ax_diagrama.set_xlim(T_min, T_max)
        self.ax_diagrama.set_ylim(0, omega_max)
        self.ax_diagrama.grid(True, alpha=0.15, linestyle=':', linewidth=0.8, color='gray')

        # Legenda no diagrama
        handles, labels = self.ax_diagrama.get_legend_handles_labels()
        unique_labels = []
        unique_handles = []
        for h, l in zip(handles, labels):
            if l not in unique_labels:
                unique_labels.append(l)
                unique_handles.append(h)

        self.ax_diagrama.legend(unique_handles, unique_labels, loc='upper left', fontsize=9,
                                framealpha=0.95, edgecolor='black', fancybox=True)

    def apresentar_processo(self, nome, descricao, equacoes=""):
        """Apresenta um processo psicrométrico"""
        print("\n" + "=" * 80)
        print(f"PROCESSO: {nome.upper()}")
        print("=" * 80)
        print(f"\n{descricao}\n")
        if equacoes:
            print(f"{equacoes}\n")
        print("-" * 80 + "\n")

    def _atualizar_painel_info(self, titulo: str, dados: list, cor_fundo='lightblue'):
        """Atualiza o painel com formatação melhorada"""
        self.ax_info.cla()
        self.ax_info.axis('off')

        texto = f"{titulo}\n{'=' * 32}\n"
        for linha in dados:
            texto += linha + "\n"

        self.ax_info.text(0.05, 0.98, texto,
                          transform=self.ax_info.transAxes,
                          fontsize=9,
                          verticalalignment='top',
                          family='monospace',
                          bbox=dict(boxstyle='round,pad=1', facecolor=cor_fundo,
                                    alpha=0.95, edgecolor='black', linewidth=2))

    def exibir_resultado_estado(self, estado, nome_processo):
        """Exibe resultado de um estado"""
        try:
            self.contador_estados += 1
            estado_id = f"E{self.contador_estados}"
            cor = self.cores_estados[self.contador_estados - 1]

            dados = [
                f"ESTADO {self.contador_estados}",
                f"Descrição: {nome_processo}",
                "",
                f"T  (Temperatura):     {estado.temperatura:8.2f}°C",
                f"UR (Umidade Rel.):    {estado.umidade_relativa:8.2f}%",
                f"ω  (Umid. Absoluta):  {estado.umidade_absoluta:8.6f} kg/kg",
                f"h  (Entalpia):        {estado.entalpia:8.2f} kJ/kg",
                f"Td (Ponto Orvalho):   {estado.ponto_orvalho:8.2f}°C",
                f"v  (Volume Espec.):  {self.gerenciador.calcular_volume_especifico(estado):8.4f} m³/kg",
                f"ρ  (Densidade):       {self.gerenciador.calcular_densidade(estado):8.4f} kg/m³",
            ]

            self._atualizar_painel_info(estado_id, dados, cor_fundo=cor)

            # Marca ponto com tamanho maior
            self.ax_diagrama.plot(estado.temperatura, estado.umidade_absoluta,
                                  'o', color=cor, markersize=20,
                                  markeredgecolor='black', markeredgewidth=3, zorder=40)

            # DISTRIBUIÇÃO VERTICAL DIFERENTE PARA CADA ESTADO
            # E1: TOP-LEFT, E2: BOTTOM-RIGHT, E3: TOP-CENTER
            if self.contador_estados == 1:
                offset_x, offset_y = -150, 80
            elif self.contador_estados == 2:
                offset_x, offset_y = 150, -80
            else:
                offset_x, offset_y = 0, 150

            rotulo_texto = f"{estado_id}\nT={estado.temperatura:.1f}°C\nUR={estado.umidade_relativa:.1f}%"

            self.ax_diagrama.annotate(rotulo_texto,
                                      xy=(estado.temperatura, estado.umidade_absoluta),
                                      xytext=(offset_x, offset_y),
                                      textcoords='offset points',
                                      fontsize=8,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.6', facecolor=cor,
                                                edgecolor='black', linewidth=2, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.3',
                                                      color='black', lw=2),
                                      zorder=41)

            self.fig_global.canvas.draw_idle()
            plt.pause(0.001)

        except Exception as e:
            print(f"Erro: {e}")
            import traceback
            traceback.print_exc()

    def exibir_resultado_trajetoria(self, estado_inicial, estados_finais, titulo, cor='#00CED1'):
        """Exibe resultado de trajetória"""
        try:
            self.contador_trajetorias += 1
            traj_id = f"T{self.contador_trajetorias}"

            estado_final = estados_finais[-1] if isinstance(estados_finais, list) else estados_finais

            dados = [
                f"TRAJETÓRIA {self.contador_trajetorias}",
                f"Tipo: {titulo}",
                "",
                "ESTADO INICIAL:",
                f"  T:  {estado_inicial.temperatura:8.2f}°C",
                f"  UR: {estado_inicial.umidade_relativa:8.2f}%",
                f"  ω:  {estado_inicial.umidade_absoluta:8.6f}",
                "",
                "ESTADO FINAL:",
                f"  T:  {estado_final.temperatura:8.2f}°C",
                f"  UR: {estado_final.umidade_relativa:8.2f}%",
                f"  ω:  {estado_final.umidade_absoluta:8.6f}",
                "",
                "VARIAÇÃO:",
                f"  ΔT:  {estado_final.temperatura - estado_inicial.temperatura:+8.2f}°C",
                f"  ΔUR: {estado_final.umidade_relativa - estado_inicial.umidade_relativa:+8.2f}%",
                f"  Δω:  {estado_final.umidade_absoluta - estado_inicial.umidade_absoluta:+8.6f}",
            ]

            self._atualizar_painel_info(traj_id, dados, cor_fundo='lightgreen')

            # Trajetória com espessura
            if isinstance(estados_finais, list):
                temps = [e.temperatura for e in estados_finais]
                omegas = [e.umidade_absoluta for e in estados_finais]
                self.ax_diagrama.plot(temps, omegas, 'o-', color=cor, linewidth=3.5,
                                      markersize=5, alpha=0.8, zorder=35)

            # Ponto inicial com anotação descritiva - ESQUERDA/CIMA
            self.ax_diagrama.plot(estado_inicial.temperatura, estado_inicial.umidade_absoluta,
                                  's', color='red', markersize=16, markeredgecolor='darkred',
                                  markeredgewidth=3, zorder=40)

            rotulo_inicial = f"{traj_id} INÍCIO\nT={estado_inicial.temperatura:.1f}°C\nUR={estado_inicial.umidade_relativa:.1f}%"
            self.ax_diagrama.annotate(rotulo_inicial,
                                      xy=(estado_inicial.temperatura, estado_inicial.umidade_absoluta),
                                      xytext=(-120, -120),
                                      textcoords='offset points',
                                      fontsize=9,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.7', facecolor='#FFB6C1',
                                                edgecolor='black', linewidth=2.5, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=-0.3',
                                                      color='black', lw=2.5),
                                      zorder=41)

            # Ponto final com anotação descritiva - DIREITA/CIMA
            self.ax_diagrama.plot(estado_final.temperatura, estado_final.umidade_absoluta,
                                  '^', color='green', markersize=16, markeredgecolor='darkgreen',
                                  markeredgewidth=3, zorder=40)

            rotulo_final = f"{traj_id} FIM\nT={estado_final.temperatura:.1f}°C\nUR={estado_final.umidade_relativa:.1f}%"
            self.ax_diagrama.annotate(rotulo_final,
                                      xy=(estado_final.temperatura, estado_final.umidade_absoluta),
                                      xytext=(100, 100),
                                      textcoords='offset points',
                                      fontsize=9,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.7', facecolor='#90EE90',
                                                edgecolor='black', linewidth=2.5, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.3',
                                                      color='black', lw=2.5),
                                      zorder=41)

            self.fig_global.canvas.draw_idle()
            plt.pause(0.001)

        except Exception as e:
            print(f"Erro: {e}")
            import traceback
            traceback.print_exc()

    def exibir_resultado_mistura(self, e1, e2, mix, traj_mix=None, m1=1, m2=1):
        """Exibe resultado de mistura"""
        try:
            self.contador_misturas += 1
            mix_id = f"M{self.contador_misturas}"

            dados = [
                f"MISTURA {self.contador_misturas}",
                "",
                f"CORRENTE 1 ({m1:.0f}kg):",
                f"  T:  {e1.temperatura:8.2f}°C",
                f"  UR: {e1.umidade_relativa:8.2f}%",
                f"  ω:  {e1.umidade_absoluta:8.6f}",
                "",
                f"CORRENTE 2 ({m2:.0f}kg):",
                f"  T:  {e2.temperatura:8.2f}°C",
                f"  UR: {e2.umidade_relativa:8.2f}%",
                f"  ω:  {e2.umidade_absoluta:8.6f}",
                "",
                f"RESULTADO ({m1 + m2:.0f}kg):",
                f"  T:  {mix.temperatura:8.2f}°C",
                f"  UR: {mix.umidade_relativa:8.2f}%",
                f"  ω:  {mix.umidade_absoluta:8.6f}",
            ]

            self._atualizar_painel_info(mix_id, dados, cor_fundo='lightyellow')

            # Trajetória de mistura
            if traj_mix:
                temps = [e.temperatura for e in traj_mix]
                omegas = [e.umidade_absoluta for e in traj_mix]
                self.ax_diagrama.plot(temps, omegas, 'o-', color='#32CD32',
                                      linewidth=2.5, markersize=4, alpha=0.7, zorder=32)

            # Corrente 1 - ESQUERDA/CIMA
            self.ax_diagrama.plot(e1.temperatura, e1.umidade_absoluta,
                                  's', color='red', markersize=16, markeredgecolor='darkred',
                                  markeredgewidth=3, zorder=40)

            rotulo_c1 = f"{mix_id} CORRENTE 1\n({m1:.0f}kg)\nT={e1.temperatura:.1f}°C\nUR={e1.umidade_relativa:.1f}%"
            self.ax_diagrama.annotate(rotulo_c1,
                                      xy=(e1.temperatura, e1.umidade_absoluta),
                                      xytext=(-130, -130),
                                      textcoords='offset points',
                                      fontsize=8,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.7', facecolor='#FFB6C1',
                                                edgecolor='black', linewidth=2.5, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=-0.3',
                                                      color='black', lw=2.5),
                                      zorder=41)

            # Corrente 2 - DIREITA/CIMA
            self.ax_diagrama.plot(e2.temperatura, e2.umidade_absoluta,
                                  's', color='blue', markersize=16, markeredgecolor='darkblue',
                                  markeredgewidth=3, zorder=40)

            rotulo_c2 = f"{mix_id} CORRENTE 2\n({m2:.0f}kg)\nT={e2.temperatura:.1f}°C\nUR={e2.umidade_relativa:.1f}%"
            self.ax_diagrama.annotate(rotulo_c2,
                                      xy=(e2.temperatura, e2.umidade_absoluta),
                                      xytext=(110, 110),
                                      textcoords='offset points',
                                      fontsize=8,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.7', facecolor='#ADD8E6',
                                                edgecolor='black', linewidth=2.5, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.3',
                                                      color='black', lw=2.5),
                                      zorder=41)

            # Mistura resultante - DIREITA/BAIXO
            self.ax_diagrama.plot(mix.temperatura, mix.umidade_absoluta,
                                  '^', color='purple', markersize=18, markeredgecolor='purple',
                                  markeredgewidth=3, zorder=40)

            rotulo_mix = f"{mix_id} RESULTADO\n({m1 + m2:.0f}kg)\nT={mix.temperatura:.1f}°C\nUR={mix.umidade_relativa:.1f}%"
            self.ax_diagrama.annotate(rotulo_mix,
                                      xy=(mix.temperatura, mix.umidade_absoluta),
                                      xytext=(110, -130),
                                      textcoords='offset points',
                                      fontsize=9,
                                      fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.8', facecolor='#DDA0DD',
                                                edgecolor='black', linewidth=2.5, alpha=0.95),
                                      arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0',
                                                      color='black', lw=2.5),
                                      zorder=41)

            self.fig_global.canvas.draw_idle()
            plt.pause(0.001)

        except Exception as e:
            print(f"Erro: {e}")
            import traceback
            traceback.print_exc()


def exemplo_completo():
    """Executa todos os 4 processos psicrométricos"""

    app = AplicacaoPsicrometrica()

    # PROCESSO 1
    app.apresentar_processo(
        "1 - Criação de Estado Psicrométrico",
        "Define um estado do ar úmido a partir de Temperatura e Umidade Relativa."
    )

    try:
        e1 = app.gerenciador.criar_estado(T=20, UR=60, nome="E1")
        print(f"✓ Estado 1 criado: T=20°C, UR=60%")
        app.exibir_resultado_estado(e1, "Estado 1: Ar a 20°C e 60% UR")

        e2 = app.gerenciador.criar_estado(T=25, UR=40, nome="E2")
        print(f"✓ Estado 2 criado: T=25°C, UR=40%")
        app.exibir_resultado_estado(e2, "Estado 2: Ar a 25°C e 40% UR")
    except Exception as e:
        print(f"Erro: {e}")

    # PROCESSO 2
    app.apresentar_processo(
        "2 - Trajetória Sensível",
        "Aquecimento do ar de 20°C para 35°C mantendo ω constante (sem mudança de umidade)."
    )

    try:
        traj = app.gerenciador.gerar_trajetoria_sensivel(e1, 35, num_pontos=30)
        print(f"✓ Trajetória sensível: 20°C → 35°C")
        app.exibir_resultado_trajetoria(e1, traj, "Aquecimento Sensível", "#00CED1")
    except Exception as e:
        print(f"Erro: {e}")

    # PROCESSO 3
    app.apresentar_processo(
        "3 - Mistura de Correntes",
        "Mistura de 5kg do Estado 1 com 3kg do Estado 3 (ar externo)."
    )

    try:
        e3 = app.gerenciador.criar_estado(T=15, UR=80, nome="E3")
        mix = app.gerenciador.mistura_correntes(e1, e3, 5, 3)
        traj_mix = app.gerenciador.gerar_trajetoria_mistura(e1, e3, 8, num_pontos=20)
        print(f"✓ Mistura: 5kg + 3kg → {mix.temperatura:.1f}°C, {mix.umidade_relativa:.1f}%")
        app.exibir_resultado_mistura(e1, e3, mix, traj_mix, 5, 3)
    except Exception as e:
        print(f"Erro: {e}")

    # PROCESSO 4
    app.apresentar_processo(
        "4 - Resfriamento com Desumidificação",
        "Resfriamento do ar até 10°C, causando condensação de água."
    )

    try:
        e_frio, e_sat, desc = app.gerenciador.resfriar_com_desumidificacao(e1, 10)
        print(f"✓ {desc}")
        app.exibir_resultado_trajetoria(e1, e_frio, "Resfriamento com Desumidificação", "#FF4500")
    except Exception as e:
        print(f"Erro: {e}")

    print("\n" + "=" * 80)
    print(" " * 20 + "✓ PROGRAMA FINALIZADO COM SUCESSO!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    try:
        exemplo_completo()
        plt.show(block=True)
    except KeyboardInterrupt:
        print("\nPrograma encerrado")
        sys.exit(0)
    except Exception as e:
        print(f"Erro: {e}")
        import traceback

        traceback.print_exc()
        try:
            plt.show(block=True)
        except Exception:
            pass
        sys.exit(1)