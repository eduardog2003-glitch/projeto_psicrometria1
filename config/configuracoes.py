class ConfiguracaoPsicrometrica:
    """
    Classe com todas as constantes e configurações do sistema psicrométrico.
    Facilita manutenção e customização de parâmetros.
    """

    # ========== CONSTANTES FÍSICAS ==========
    RA = 0.287  # kJ/(kg·K) - Constante específica do ar seco
    RV = 0.4615  # kJ/(kg·K) - Constante específica do vapor d'água

    # ========== FÓRMULA DE TETENS (Wagner) ==========
    # Utilizada para cálculo de pressão de saturação
    A_TETENS = 17.27  # Coeficiente empírico
    B_TETENS = 237.7  # °C - Temperatura de referência
    C_TETENS = 0.6108  # kPa - Pressão de referência

    # ========== PROPRIEDADES DA ENTALPIA ==========
    CP_AR_SECO = 1.006  # kJ/(kg·K) - Calor específico do ar seco
    H_LV_REF = 2501  # kJ/kg - Entalpia de vaporização a 0°C
    CP_VAPOR = 1.86  # kJ/(kg·K) - Calor específico do vapor

    # ========== RAZÃO DE MISTURA ==========
    EPSILON = 0.622  # Razão entre Pv/Ps (constante psicrométrica)

    # ========== CONDIÇÕES PADRÃO ==========
    PRESSAO_PADRAO = 101.325  # kPa - Pressão atmosférica padrão ao nível do mar

    # ========== FAIXA DE VALIDAÇÃO ==========
    T_MIN = -50  # °C - Temperatura mínima permitida
    T_MAX = 50  # °C - Temperatura máxima permitida
    UR_MIN = 0  # % - Umidade relativa mínima
    UR_MAX = 100  # % - Umidade relativa máxima
    OMEGA_MAX = 0.05  # kg H₂O/kg ar seco - Máxima razão de umidade

    # ========== TOLERÂNCIAS NUMÉRICAS ==========
    TOLERANCIA_CONVERGENCIA = 1e-6  # Para iterações numéricas
    TOLERANCIA_COMPARACAO = 1e-4  # Para comparações de valores

    # ========== CONFIGURAÇÕES VISUAIS ==========
    FIGSIZE_DIAGRAMA = (14, 10)  # Tamanho padrão das figuras
    CORES = {
        'estado1': 'red',
        'estado2': 'blue',
        'mistura': 'green',
        'trajetoria': 'orange',
        'animacao': 'purple',
        'ur_curves': 'blue',
        'wb_lines': 'green'
    }

    ALPHAS = {
        'ur_curves': 0.3,
        'wb_lines': 0.2,
        'trajetoria': 0.7
    }

    # ========== CONFIGURAÇÕES DE ANIMAÇÃO ==========
    INTERVALO_ANIMACAO = 100  # ms entre frames
    NUM_PONTOS_TRAJETORIA = 50  # Número de pontos para interpolar trajetória

    @classmethod
    def obter_config(cls):
        """Retorna dicionário com todas as configurações"""
        return {
            'RA': cls.RA,
            'RV': cls.RV,
            'A_TETENS': cls.A_TETENS,
            'B_TETENS': cls.B_TETENS,
            'C_TETENS': cls.C_TETENS,
            'CP_AR_SECO': cls.CP_AR_SECO,
            'H_LV_REF': cls.H_LV_REF,
            'CP_VAPOR': cls.CP_VAPOR,
            'EPSILON': cls.EPSILON,
            'PRESSAO_PADRAO': cls.PRESSAO_PADRAO
        }

    @classmethod
    def obter_faixa_validacao(cls):
        """Retorna dicionário com faixas de validação"""
        return {
            'T': (cls.T_MIN, cls.T_MAX),
            'UR': (cls.UR_MIN, cls.UR_MAX),
            'OMEGA': (0, cls.OMEGA_MAX)
        }