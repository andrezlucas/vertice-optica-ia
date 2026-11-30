"""Schemas Pydantic e enums canonicos do Visagismo IA."""

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class FormatoRosto(str, Enum):
    REDONDO = "redondo"
    QUADRADO = "quadrado"
    OVAL = "oval"
    CORACAO = "coracao"
    DIAMANTE = "diamante"
    RETANGULAR = "retangular"


class LarguraAparente(str, Enum):
    ESTREITA = "estreita"
    MEDIA = "media"
    LARGA = "larga"


class AlturaPonteNasal(str, Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"


class CategoriaUso(str, Enum):
    GRAU = "grau"
    SOLAR = "solar"


class FaixaGrau(str, Enum):
    LEVE_MEDIO = "leve_medio"
    ALTO = "alto"
    NAO_SE_APLICA = "nao_se_aplica"


class TipoLente(str, Enum):
    VISAO_SIMPLES = "visao_simples"
    MULTIFOCAL = "multifocal"
    SOLAR_SEM_GRAU = "solar_sem_grau"


class Estilo(str, Enum):
    CLASSICO = "classico"
    MODERNO = "moderno"
    DISCRETO = "discreto"
    OUSADO = "ousado"


class MaterialArmacao(str, Enum):
    ACETATO = "acetato"
    METAL = "metal"
    TITANIO = "titanio"
    MISTO = "misto"


class MaterialPreferido(str, Enum):
    INDIFERENTE = "indiferente"
    ACETATO = "acetato"
    METAL = "metal"


class FormatoArmacao(str, Enum):
    REDONDA = "redonda"
    QUADRADA = "quadrada"
    RETANGULAR = "retangular"
    AVIADOR = "aviador"
    GATINHO = "gatinho"
    OVAL = "oval"
    WAYFARER = "wayfarer"
    GEOMETRICA = "geometrica"


class TipoAro(str, Enum):
    FECHADO = "fechado"
    MEIO_ARO = "meio_aro"
    FIO_NYLON = "fio_nylon"
    BALGRIFF = "balgriff"


class Armacao(BaseModel):
    """Representa uma armacao valida no catalogo JSON."""

    sku: str = Field(..., min_length=1)
    nome: str = Field(..., min_length=1)
    marca: str = Field(..., min_length=1)
    categoria: CategoriaUso
    formato_armacao: FormatoArmacao
    material: MaterialArmacao
    tipo_aro: TipoAro
    estilo: Estilo
    altura_aro_mm: int = Field(..., ge=15, le=80)
    suporta_grau_alto: bool
    preco: float = Field(..., gt=0)
    estoque: int = Field(..., ge=0)
    ativo: bool = True
    cor_armacao: str = Field(..., min_length=1)
    cor_hex: str = Field(..., pattern=r"^#[0-9A-Fa-f]{6}$")
    imagem: Optional[str] = None


class QuizInput(BaseModel):
    """Respostas separadas do questionario do usuario."""

    estilo: Estilo
    uso: CategoriaUso
    faixa_grau: FaixaGrau = FaixaGrau.NAO_SE_APLICA
    tipo_lente: TipoLente = TipoLente.SOLAR_SEM_GRAU
    material_preferido: MaterialPreferido = MaterialPreferido.INDIFERENTE

    @model_validator(mode="after")
    def validar_combinacao_uso_grau_lente(self) -> "QuizInput":
        """Garante coerencia entre uso (grau vs solar), faixa_grau e tipo_lente."""
        if self.uso == CategoriaUso.GRAU:
            if self.faixa_grau == FaixaGrau.NAO_SE_APLICA:
                raise ValueError("faixa_grau deve ser leve_medio ou alto para uso grau")
            if self.tipo_lente == TipoLente.SOLAR_SEM_GRAU:
                raise ValueError("tipo_lente deve ser visao_simples ou multifocal para uso grau")
        return self


class AnaliseFacialVLM(BaseModel):
    """Saida estruturada esperada da IA multimodal (sem subtom_pele por DEC-02)."""

    rosto_valido: bool
    motivo_invalido: str = ""
    formato_rosto: Optional[FormatoRosto] = None
    largura_aparente: Optional[LarguraAparente] = None
    altura_ponte_nasal: Optional[AlturaPonteNasal] = None
    observacoes_visagismo: str = ""

    @model_validator(mode="after")
    def validar_campos_rosto_valido(self) -> "AnaliseFacialVLM":
        """Exige atributos geometricos quando rosto_valido=True."""
        if self.rosto_valido:
            if (
                self.formato_rosto is None
                or self.largura_aparente is None
                or self.altura_ponte_nasal is None
            ):
                raise ValueError("Atributos faciais obrigatorios quando rosto_valido=True")
        return self


class DetalheScore(BaseModel):
    """Sub-scores transparentes calculados pelo motor de regras."""

    subscore_rosto: int
    subscore_estilo: int
    subscore_material: int
    classificacao_rosto: Literal["priorizada", "neutra", "evitada"]


class ArmacaoRanqueada(BaseModel):
    """Resultado interno do motor de regras antes da justificativa."""

    armacao: Armacao
    score_total: int
    detalhe_score: DetalheScore


class ResultadoMotor(BaseModel):
    """Saida deterministica completa do motor de recomendacao."""

    total_elegiveis_opticos: int
    recomendacoes: list[ArmacaoRanqueada]
    aviso_pool_reduzido: Optional[str] = None


class RecomendarRequest(BaseModel):
    """Payload de entrada de POST /api/v1/recomendar."""

    lgpd_aceito: bool
    imagem_base64: str = Field(..., min_length=16)
    imagem_mime_type: Literal["image/jpeg", "image/png", "image/webp"]
    imagem_lateral_base64: Optional[str] = None
    quiz: QuizInput


class DemoRequest(BaseModel):
    """Preferencias de entrada para o resultado demonstrativo sem imagem."""

    quiz: QuizInput


class PerfilFacialResponse(BaseModel):
    """Perfil facial exposto na resposta HTTP (sem subtom_pele)."""

    formato_rosto: FormatoRosto
    largura_aparente: LarguraAparente
    altura_ponte_nasal: AlturaPonteNasal
    resumo_consultoria: str


class RecomendacaoItemResponse(BaseModel):
    """Armacao recomendada pronta para exibicao no frontend."""

    sku: str
    nome: str
    marca: str
    categoria: CategoriaUso
    formato_armacao: FormatoArmacao
    material: MaterialArmacao
    tipo_aro: TipoAro
    altura_aro_mm: int
    suporta_grau_alto: bool
    cor_armacao: str
    cor_hex: str
    preco: float
    estoque: int
    match_percentual: int
    detalhe_score: DetalheScore
    justificativa: str


class RecomendarResponse(BaseModel):
    """Resposta final de POST /api/v1/recomendar."""

    trace_id: str
    perfil_facial: PerfilFacialResponse
    recomendacoes: list[RecomendacaoItemResponse]
    aviso_pool_reduzido: Optional[str] = None


class DemoResponse(BaseModel):
    """Resultado ilustrativo sem trace, imagem ou chamada a provedor externo."""

    perfil_facial: PerfilFacialResponse
    recomendacoes: list[RecomendacaoItemResponse]
    aviso_pool_reduzido: Optional[str] = None


class FeedbackRequest(BaseModel):
    """Payload de entrada de POST /api/v1/feedback."""

    trace_id: str = Field(..., min_length=4)
    score: Literal[0, 1]


class ErrorResponse(BaseModel):
    """Contrato padronizado de erro."""

    error_code: str
    detail: str
    trace_id: Optional[str] = None
