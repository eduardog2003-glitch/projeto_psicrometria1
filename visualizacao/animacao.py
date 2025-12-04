import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from typing import List, Optional, Callable
from models.estado_ar import EstadoAr
from config.configuracoes import ConfiguracaoPsicrometrica


class AnimadorTrajetoria:
    """
    Cria animações de trajetórias no diagrama psicrométrico.

    Recursos:
    - Anima movimento do ponto de estado
    - Desenha trajetória gradualmente
    - Exibe propriedades em tempo real
    - Controla velocidade da animação
    """

    def __init__(self, fig, ax):
        """
        Inicializa o animador

        Args:
            fig: Figura matplotlib
            ax: Eixo matplotlib
        """
        self.fig = fig
        self.ax = ax
        self.config = ConfiguracaoPsicrometrica()
        self.animacao = None
        self._em_andamento = False

    # ========== ANIMAÇÃO BÁSICA DE TRAJETÓRIA ==========

    def animar_trajetoria(self, estados: List[EstadoAr],
                          cor: str = 'red',
                          intervalo: int = None,
                          com_ponto_movel: bool = True,
                          com_texto_info: bool = True) -> FuncAnimation:
        """
        Anima uma trajetória simples.

        Args:
            estados: Lista de EstadoAr
            cor: Cor da trajetória
            intervalo: Intervalo em ms entre frames (padrão: 100)
            com_ponto_movel: Se True, mostra ponto movendo
            com_texto_info: Se True, mostra propriedades em tempo real

        Returns:
            FuncAnimation: Objeto de animação
        """
        if intervalo is None:
            intervalo = self.config.INTERVALO_ANIMACAO

        if len(estados) < 2:
            raise ValueError("Mínimo 2 estados para animar")

        temps = np.array([e.temperatura for e in estados])
        omegas = np.array([e.umidade_absoluta for e in estados])

        # Elementos de plotagem
        linha, = self.ax.plot([], [], 'o-', color=cor,
                              linewidth=2, markersize=6, alpha=0.7)
        ponto = self.ax.plot([], [], 'o', color=cor,
                             markersize=12, zorder=10)[0]

        # Texto de informações
        texto_info = self.ax.text(0.02, 0.98, '',
                                  transform=self.ax.transAxes,
                                  verticalalignment='top',
                                  fontsize=9, family='monospace',
                                  bbox=dict(boxstyle='round',
                                            facecolor='wheat', alpha=0.8))

        def init():
            linha.set_data([], [])
            ponto.set_data([], [])
            texto_info.set_text('')
            return linha, ponto, texto_info

        def animate(frame):
            # Trajetória até o frame atual
            linha.set_data(temps[:frame + 1], omegas[:frame + 1])

            # Ponto atual
            if com_ponto_movel:
                ponto.set_data([temps[frame]], [omegas[frame]])

            # Informações
            if com_texto_info:
                estado_atual = estados[frame]
                info = (f"Frame: {frame + 1}/{len(estados)}\n"
                        f"T = {estado_atual.temperatura:.2f}°C\n"
                        f"UR = {estado_atual.umidade_relativa:.2f}%\n"
                        f"ω = {estado_atual.umidade_absoluta:.6f}\n"
                        f"h = {estado_atual.entalpia:.2f} kJ/kg")
                texto_info.set_text(info)

            return linha, ponto, texto_info

        self.animacao = FuncAnimation(
            self.fig, animate, init_func=init,
            frames=len(estados), interval=intervalo,
            blit=True, repeat=True
        )

        self._em_andamento = True
        return self.animacao

    # ========== ANIMAÇÃO COM MÚLTIPLAS TRAJETÓRIAS ==========

    def animar_multiplas_trajetorias(self, lista_trajetorias: List[tuple],
                                     intervalo: int = None) -> FuncAnimation:
        """
        Anima múltiplas trajetórias sequencialmente.

        Args:
            lista_trajetorias: Lista de (estados, cor, nome)
            intervalo: Intervalo em ms

        Returns:
            FuncAnimation: Objeto de animação
        """
        if intervalo is None:
            intervalo = self.config.INTERVALO_ANIMACAO

        # Preparar dados
        todos_os_dados = []
        linhas = []
        cores = []

        for trajetoria_info in lista_trajetorias:
            estados = trajetoria_info[0]
            cor = trajetoria_info[1] if len(trajetoria_info) > 1 else 'blue'

            temps = [e.temperatura for e in estados]
            omegas = [e.umidade_absoluta for e in estados]

            todos_os_dados.append((temps, omegas))

            linha, = self.ax.plot([], [], 'o-', color=cor,
                                  linewidth=2, markersize=6, alpha=0.7)
            linhas.append(linha)
            cores.append(cor)

        max_frames = max(len(dados[0]) for dados in todos_os_dados)

        def init():
            for linha in linhas:
                linha.set_data([], [])
            return linhas

        def animate(frame):
            for i, (temps, omegas) in enumerate(todos_os_dados):
                # Anima até o frame, mas não além do tamanho da trajetória
                idx = min(frame, len(temps) - 1)
                linhas[i].set_data(temps[:idx + 1], omegas[:idx + 1])

            return linhas

        self.animacao = FuncAnimation(
            self.fig, animate, init_func=init,
            frames=max_frames, interval=intervalo,
            blit=True, repeat=True
        )

        return self.animacao

    # ========== ANIMAÇÃO COM CALLBACK ==========

    def animar_com_callback(self, estados: List[EstadoAr],
                            callback: Callable[[EstadoAr, int], None],
                            cor: str = 'red',
                            intervalo: int = None) -> FuncAnimation:
        """
        Anima trajetória executando callback a cada frame.

        Args:
            estados: Lista de EstadoAr
            callback: Função(estado, frame) chamada a cada frame
            cor: Cor da trajetória
            intervalo: Intervalo em ms

        Returns:
            FuncAnimation: Objeto de animação
        """
        if intervalo is None:
            intervalo = self.config.INTERVALO_ANIMACAO

        temps = np.array([e.temperatura for e in estados])
        omegas = np.array([e.umidade_absoluta for e in estados])

        linha, = self.ax.plot([], [], 'o-', color=cor,
                              linewidth=2, markersize=6)

        def init():
            linha.set_data([], [])
            return linha,

        def animate(frame):
            linha.set_data(temps[:frame + 1], omegas[:frame + 1])
            callback(estados[frame], frame)
            return linha,

        self.animacao = FuncAnimation(
            self.fig, animate, init_func=init,
            frames=len(estados), interval=intervalo,
            blit=True, repeat=True
        )

        return self.animacao

    # ========== CONTROLE DE ANIMAÇÃO ==========

    def pausar(self):
        """Pausa a animação"""
        if self.animacao:
            self.animacao.event_source.stop()
            self._em_andamento = False
            print("⏸️  Animação pausada")

    def retomar(self):
        """Retoma a animação"""
        if self.animacao:
            self.animacao.event_source.start()
            self._em_andamento = True
            print("▶️  Animação retomada")

    def parar(self):
        """Para a animação"""
        if self.animacao:
            self.animacao.event_source.stop()
            self._em_andamento = False
            print("⏹️  Animação parada")

    def esta_em_andamento(self) -> bool:
        """Verifica se animação está em andamento"""
        return self._em_andamento

    # ========== PROPRIEDADES ==========

    def obter_animacao(self) -> FuncAnimation:
        """Retorna objeto de animação atual"""
        return self.animacao

    def resumo(self) -> str:
        """Retorna resumo da animação"""
        resumo = "\nANIMÇÃO\n"
        resumo += "=" * 50 + "\n"
        resumo += f"Status: {'▶️  Em andamento' if self._em_andamento else '⏸️  Pausada/Parada'}\n"
        resumo += f"Animação ativa: {'Sim' if self.animacao else 'Não'}\n"

        return resumo


class AnimadorComparativo:
    """
    Anima comparação entre dois processos psicrométricos.
    """

    def __init__(self, fig, ax):
        """
        Inicializa

        Args:
            fig: Figura matplotlib
            ax: Eixo matplotlib
        """
        self.fig = fig
        self.ax = ax
        self.animador1 = None
        self.animador2 = None

    def animar_dois_processos(self, trajetoria1: List[EstadoAr],
                              trajetoria2: List[EstadoAr],
                              cor1: str = 'red',
                              cor2: str = 'blue',
                              intervalo: int = 100):
        """
        Anima dois processos lado a lado para comparação.

        Args:
            trajetoria1, trajetoria2: Listas de EstadoAr
            cor1, cor2: Cores das trajetórias
            intervalo: Intervalo em ms

        Returns:
            FuncAnimation: Objeto de animação
        """
        animador = AnimadorTrajetoria(self.fig, self.ax)

        # Combina as duas trajetórias com cores diferentes
        lista_trajetorias = [
            (trajetoria1, cor1, 'Processo 1'),
            (trajetoria2, cor2, 'Processo 2')
        ]

        return animador.animar_multiplas_trajetorias(lista_trajetorias, intervalo)