from core.gerenciador import GerenciadorEstados
from visualizacao.diagrama import DiagramaPsicrometrico
from visualizacao.animacao import AnimadorTrajetoria
import matplotlib.pyplot as plt


# ============================================================================
# EXEMPLO 1: OPERAÇÕES BÁSICAS COM ESTADOS
# ============================================================================

def exemplo_1_operacoes_basicas():
    """
    Demonstra como criar e manipular estados psicrométricos básicos.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 1: OPERAÇÕES BÁSICAS COM ESTADOS")
    print("=" * 70 + "\n")

    # Inicializar gerenciador
    gerenciador = GerenciadorEstados(pressao_atm=101.325)

    # Criar estado a partir de T e UR
    print("1. Criando estado com T=20°C e UR=60%")
    estado1 = gerenciador.criar_estado(T=20, UR=60, nome="Estado 1")
    gerenciador.imprimir_estado(estado1)

    # Criar estado a partir de T e ω
    print("\n2. Criando estado com T=25°C e ω=0.008")
    estado2 = gerenciador.criar_estado(T=25, omega=0.008, nome="Estado 2")
    gerenciador.imprimir_estado(estado2)

    # Criar estado a partir de T e Td (ponto de orvalho)
    print("\n3. Criando estado com T=30°C e Td=15°C")
    estado3 = gerenciador.criar_estado_de_ponto_orvalho(T=30, Td=15, nome="Estado 3")
    gerenciador.imprimir_estado(estado3)

    # Comparar dois estados
    print("\n4. Comparando Estado 1 e Estado 2")
    print(gerenciador.comparar_estados(estado1, estado2, "Estado 1", "Estado 2"))

    # Obter propriedades adicionais
    print("\n5. Propriedades Adicionais do Estado 1")
    v = gerenciador.calcular_volume_especifico(estado1)
    rho = gerenciador.calcular_densidade(estado1)
    print(f"  Volume específico: {v:.4f} m³/kg")
    print(f"  Densidade: {rho:.4f} kg/m³")

    # Listar todos os estados armazenados
    print("\n6. Estados Armazenados no Gerenciador")
    print(gerenciador.resumo())


# ============================================================================
# EXEMPLO 2: TRAJETÓRIA SENSÍVEL
# ============================================================================

def exemplo_2_trajetoria_sensivel():
    """
    Demonstra trajetória sensível (aquecimento/resfriamento sem mudança de ω).
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 2: TRAJETÓRIA SENSÍVEL")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # Estado inicial
    estado_inicial = gerenciador.criar_estado(T=15, UR=70, nome="Inicial")
    print("Estado Inicial:")
    gerenciador.imprimir_estado(estado_inicial)

    # Trajetória sensível (aquecimento)
    print("\nAquecendo de 15°C para 35°C (trajetória sensível)")
    trajetoria = gerenciador.gerar_trajetoria_sensivel(
        estado_inicial, T_final=35, num_pontos=20
    )

    estado_final = trajetoria[-1]
    print("\nEstado Final:")
    gerenciador.imprimir_estado(estado_final)

    # Análise da trajetória
    print("\nAnálise da Trajetória:")
    print(f"  ω permanece constante: {estado_inicial.umidade_absoluta:.6f}")
    print(f"  ΔT = {estado_final.temperatura - estado_inicial.temperatura:.2f}°C")
    print(f"  ΔUR = {estado_final.umidade_relativa - estado_inicial.umidade_relativa:.2f}%")
    print(f"  Δh = {estado_final.entalpia - estado_inicial.entalpia:.2f} kJ/kg")


# ============================================================================
# EXEMPLO 3: MISTURA DE CORRENTES
# ============================================================================

def exemplo_3_mistura_correntes():
    """
    Demonstra mistura de duas correntes de ar úmido.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 3: MISTURA DE CORRENTES")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # Corrente 1: Ar quente e seco
    print("Corrente 1: Ar aquecido (T=35°C, UR=20%)")
    corrente1 = gerenciador.criar_estado(T=35, UR=20, nome="Corrente 1")
    gerenciador.imprimir_estado(corrente1)

    # Corrente 2: Ar frio e úmido
    print("\nCorrente 2: Ar externo frio (T=5°C, UR=80%)")
    corrente2 = gerenciador.criar_estado(T=5, UR=80, nome="Corrente 2")
    gerenciador.imprimir_estado(corrente2)

    # Mistura com proporções iguais
    print("\nMisturando: 10 kg de corrente 1 + 10 kg de corrente 2")
    mistura = gerenciador.mistura_correntes(corrente1, corrente2, 10, 10)
    gerenciador.imprimir_estado(mistura, "Mistura (50-50)")

    # Trajetória da mistura
    print("\nTrajetória da mistura (variando proporções)")
    trajetoria_mix = gerenciador.gerar_trajetoria_mistura(
        corrente1, corrente2, massa_total=20, num_pontos=10
    )

    print(f"  Primeiro ponto: {trajetoria_mix[0].resumo()}")
    print(f"  Ponto final: {trajetoria_mix[-1].resumo()}")


# ============================================================================
# EXEMPLO 4: DIAGRAMA PSICROMÉTRICO COM TRAJETÓRIAS
# ============================================================================

def exemplo_4_diagrama_com_trajetorias():
    """
    Cria um diagrama psicrométrico completo com múltiplas trajetórias.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 4: DIAGRAMA PSICROMÉTRICO COM TRAJETÓRIAS")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # Criar estados
    estado1 = gerenciador.criar_estado(T=20, UR=50, nome="Ponto A")
    estado2 = gerenciador.criar_estado(T=30, UR=30, nome="Ponto B")

    # Criar diagrama
    print("Criando diagrama psicrométrico...")
    diagrama = DiagramaPsicrometrico(gerenciador.calc_props)
    diagrama.criar(T_min=0, T_max=40, omega_max=0.03)

    # Adicionar estados
    print("Adicionando estados ao diagrama...")
    diagrama.adicionar_estado(estado1, "A", "red")
    diagrama.adicionar_estado(estado2, "B", "blue")

    # Trajetória sensível
    print("Gerando trajetória sensível...")
    traj_sensivel = gerenciador.gerar_trajetoria_sensivel(
        estado1, T_final=28, num_pontos=15
    )
    diagrama.adicionar_trajetoria(traj_sensivel, "Sensível", "orange", "--")

    # Trajetória de mistura
    print("Gerando trajetória de mistura...")
    traj_mistura = gerenciador.gerar_trajetoria_mistura(
        estado1, estado2, massa_total=20, num_pontos=15
    )
    diagrama.adicionar_trajetoria(traj_mistura, "Mistura", "green")

    print("\nExibindo diagrama...")
    diagrama.exibir("Diagrama com Trajetórias")


# ============================================================================
# EXEMPLO 5: ANIMAÇÃO DE TRAJETÓRIA
# ============================================================================

def exemplo_5_animacao_trajetoria():
    """
    Demonstra animação de uma trajetória no diagrama.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 5: ANIMAÇÃO DE TRAJETÓRIA")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # Criar diagrama
    print("Criando diagrama...")
    diagrama = DiagramaPsicrometrico(gerenciador.calc_props)
    diagrama.criar(T_min=10, T_max=35, omega_max=0.03)

    # Gerar trajetória
    print("Gerando trajetória de aquecimento...")
    estado_inicial = gerenciador.criar_estado(T=15, UR=70)
    trajetoria = gerenciador.gerar_trajetoria_sensivel(
        estado_inicial, T_final=32, num_pontos=30
    )

    # Criar animação
    print("Criando animação...")
    fig = diagrama.obter_figura()
    ax = diagrama.obter_eixo()

    animador = AnimadorTrajetoria(fig, ax)
    anim = animador.animar_trajetoria(
        trajetoria, cor='purple', intervalo=100,
        com_ponto_movel=True, com_texto_info=True
    )

    print("Exibindo animação...")
    diagrama.exibir("Animação de Trajetória Sensível")


# ============================================================================
# EXEMPLO 6: ANÁLISE DE RESFRIAMENTO COM DESUMIDIFICAÇÃO
# ============================================================================

def exemplo_6_resfriamento_desumidificacao():
    """
    Demonstra resfriamento com possível mudança de fase.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 6: RESFRIAMENTO COM DESUMIDIFICAÇÃO")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # Estado inicial
    estado_inicial = gerenciador.criar_estado(T=25, UR=70)
    print("Estado Inicial:")
    gerenciador.imprimir_estado(estado_inicial)
    print(f"\nPonto de Orvalho: {estado_inicial.ponto_orvalho:.2f}°C")

    # Resfriamento
    print("\nResfriando para 10°C...")
    estado_final, ponto_sat, descricao = gerenciador.resfriar_com_desumidificacao(
        estado_inicial, T_final=10
    )

    print(descricao)
    print("\nEstado Final:")
    gerenciador.imprimir_estado(estado_final)

    if ponto_sat:
        print("\nPonto de Saturação (UR=100%):")
        gerenciador.imprimir_estado(ponto_sat)


# ============================================================================
# EXEMPLO 7: MÚLTIPLAS OPERAÇÕES SEQUENCIAIS
# ============================================================================

def exemplo_7_operacoes_sequenciais():
    """
    Demonstra uma série de operações encadeadas.
    """
    print("\n" + "=" * 70)
    print("EXEMPLO 7: OPERAÇÕES SEQUENCIAIS")
    print("=" * 70 + "\n")

    gerenciador = GerenciadorEstados()

    # 1. Estado inicial
    print("Passo 1: Criar estado inicial")
    e1 = gerenciador.criar_estado(T=20, UR=60, nome="E1")

    # 2. Aquecimento sensível
    print("\nPasso 2: Aquecer de 20°C para 30°C")
    e2 = gerenciador.trajetoria_sensivel(e1, T_final=30)
    gerenciador.armazenar_estado("E2", e2)

    # 3. Mistura com ar externo
    print("\nPasso 3: Misturar com ar externo (15°C, 80% UR)")
    e3_externo = gerenciador.criar_estado(T=15, UR=80, nome="E3_ext")
    e3 = gerenciador.mistura_correntes(e2, e3_externo, 8, 2)
    gerenciador.armazenar_estado("E3", e3)

    # 4. Resfriamento
    print("\nPasso 4: Resfriar para 18°C")
    e4, _, _ = gerenciador.resfriar_com_desumidificacao(e3, T_final=18)
    gerenciador.armazenar_estado("E4", e4)

    # 5. Resumo
    print("\n" + gerenciador.resumo())


# ============================================================================
# MENU PRINCIPAL
# ============================================================================

def menu_principal():
    """Menu interativo para escolher exemplos"""
    exemplos = {
        '1': ("Operações Básicas", exemplo_1_operacoes_basicas),
        '2': ("Trajetória Sensível", exemplo_2_trajetoria_sensivel),
        '3': ("Mistura de Correntes", exemplo_3_mistura_correntes),
        '4': ("Diagrama com Trajetórias", exemplo_4_diagrama_com_trajetorias),
        '5': ("Animação", exemplo_5_animacao_trajetoria),
        '6': ("Resfriamento com Desumidificação", exemplo_6_resfriamento_desumidificacao),
        '7': ("Operações Sequenciais", exemplo_7_operacoes_sequenciais),
    }

    print("\n" + "=" * 70)
    print("EXEMPLOS DE USO - ANALISADOR PSICROMÉTRICO")
    print("=" * 70)

    for chave, (nome, _) in exemplos.items():
        print(f"\n{chave}. {nome}")

    print("\n0. Executar todos os exemplos")
    print("q. Sair")

    escolha = input("\nEscolha uma opção: ").strip().lower()

    if escolha == '0':
        for nome, func in exemplos.values():
            try:
                func()
                input("\nPressione ENTER para continuar...")
            except Exception as e:
                print(f"\n❌ Erro: {e}")
    elif escolha == 'q':
        print("\nAté logo!")
    elif escolha in exemplos:
        try:
            exemplos[escolha][1]()
        except Exception as e:
            print(f"\n❌ Erro: {e}")
    else:
        print("\n❌ Opção inválida!")


if __name__ == "__main__":
    # Descomente a função desejada:

    # menu_principal()  # Para usar o menu interativo

    exemplo_1_operacoes_basicas()  # Exemplo básico
    # exemplo_2_trajetoria_sensivel()
    # exemplo_3_mistura_correntes()
    # exemplo_4_diagrama_com_trajetorias()
    # exemplo_5_animacao_trajetoria()
    # exemplo_6_resfriamento_desumidificacao()
    # exemplo_7_operacoes_sequenciais()