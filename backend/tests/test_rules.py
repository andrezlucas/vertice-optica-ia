"""Testes automatizados para o motor deterministico de regras (sem IA)."""

import pytest

from backend.app.models import (
    Armacao,
    CategoriaUso,
    Estilo,
    FaixaGrau,
    FormatoArmacao,
    FormatoRosto,
    MaterialArmacao,
    MaterialPreferido,
    QuizInput,
    TipoAro,
    TipoLente,
)
from backend.app.rules import (
    ALTURA_MIN_MULTIFOCAL_MM,
    calcular_score,
    carregar_catalogo,
    filtrar_elegiveis,
    recomendar_armacoes,
)


def _item(
    sku: str = "T-001",
    categoria: CategoriaUso = CategoriaUso.GRAU,
    formato: FormatoArmacao = FormatoArmacao.REDONDA,
    material: MaterialArmacao = MaterialArmacao.ACETATO,
    tipo_aro: TipoAro = TipoAro.FECHADO,
    estilo: Estilo = Estilo.CLASSICO,
    altura_aro_mm: int = 38,
    suporta_grau_alto: bool = True,
    estoque: int = 5,
    ativo: bool = True,
) -> Armacao:
    return Armacao(
        sku=sku,
        nome=f"Modelo {sku}",
        marca="Marca Teste",
        categoria=categoria,
        formato_armacao=formato,
        material=material,
        tipo_aro=tipo_aro,
        estilo=estilo,
        altura_aro_mm=altura_aro_mm,
        suporta_grau_alto=suporta_grau_alto,
        preco=499.0,
        estoque=estoque,
        ativo=ativo,
        cor_armacao="Preto",
        cor_hex="#0F172A",
    )


def test_catalogo_real_carrega_24_skus() -> None:
    catalogo = carregar_catalogo()
    assert len(catalogo) == 24


def test_rn01_exclui_estoque_zero_e_inativo() -> None:
    catalogo = [
        _item(sku="OK", estoque=2, ativo=True),
        _item(sku="ZERO", estoque=0, ativo=True),
        _item(sku="INATIVO", estoque=10, ativo=False),
    ]
    quiz = QuizInput(
        estilo=Estilo.CLASSICO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.LEVE_MEDIO,
        tipo_lente=TipoLente.VISAO_SIMPLES,
    )
    elegiveis = filtrar_elegiveis(catalogo, quiz)
    assert [i.sku for i in elegiveis] == ["OK"]


def test_rn02_separa_uso_solar_e_grau() -> None:
    catalogo = [
        _item(sku="G1", categoria=CategoriaUso.GRAU),
        _item(sku="S1", categoria=CategoriaUso.SOLAR),
    ]
    quiz_solar = QuizInput(estilo=Estilo.CLASSICO, uso=CategoriaUso.SOLAR)
    assert [i.sku for i in filtrar_elegiveis(catalogo, quiz_solar)] == ["S1"]

    quiz_grau = QuizInput(
        estilo=Estilo.CLASSICO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.LEVE_MEDIO,
        tipo_lente=TipoLente.VISAO_SIMPLES,
    )
    assert [i.sku for i in filtrar_elegiveis(catalogo, quiz_grau)] == ["G1"]


def test_rn03_grau_alto_bloqueia_aro_aberto_mesmo_priorizado_na_matriz() -> None:
    # Para rosto coracao, aviador e priorizado na matriz, mas fio_nylon deve ser bloqueado em grau alto.
    catalogo = [
        _item(
            sku="AV-NYLON",
            formato=FormatoArmacao.AVIADOR,
            tipo_aro=TipoAro.FIO_NYLON,
            suporta_grau_alto=True,
        ),
        _item(
            sku="AV-BALGRIFF",
            formato=FormatoArmacao.AVIADOR,
            tipo_aro=TipoAro.BALGRIFF,
            suporta_grau_alto=True,
        ),
        _item(
            sku="AV-SEM-SUPORTE",
            formato=FormatoArmacao.AVIADOR,
            tipo_aro=TipoAro.FECHADO,
            suporta_grau_alto=False,
        ),
        _item(
            sku="RED-FECHADO",
            formato=FormatoArmacao.REDONDA,
            tipo_aro=TipoAro.FECHADO,
            suporta_grau_alto=True,
        ),
    ]
    quiz = QuizInput(
        estilo=Estilo.CLASSICO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.ALTO,
        tipo_lente=TipoLente.VISAO_SIMPLES,
    )
    res = recomendar_armacoes(catalogo, FormatoRosto.CORACAO, quiz)
    assert [r.armacao.sku for r in res.recomendacoes] == ["RED-FECHADO"]


def test_rn04_multifocal_exige_altura_minima_30mm() -> None:
    assert ALTURA_MIN_MULTIFOCAL_MM == 30
    catalogo = [
        _item(sku="BAIXO-29", altura_aro_mm=29),
        _item(sku="BORDA-30", altura_aro_mm=30),
    ]
    quiz = QuizInput(
        estilo=Estilo.CLASSICO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.LEVE_MEDIO,
        tipo_lente=TipoLente.MULTIFOCAL,
    )
    elegiveis = filtrar_elegiveis(catalogo, quiz)
    assert [i.sku for i in elegiveis] == ["BORDA-30"]


def test_combinacao_grau_alto_com_multifocal_no_catalogo_real() -> None:
    catalogo = carregar_catalogo()
    quiz = QuizInput(
        estilo=Estilo.MODERNO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.ALTO,
        tipo_lente=TipoLente.MULTIFOCAL,
        material_preferido=MaterialPreferido.INDIFERENTE,
    )
    res = recomendar_armacoes(catalogo, FormatoRosto.QUADRADO, quiz)
    assert len(res.recomendacoes) == 3
    for rec in res.recomendacoes:
        assert rec.armacao.categoria == CategoriaUso.GRAU
        assert rec.armacao.suporta_grau_alto is True
        assert rec.armacao.tipo_aro == TipoAro.FECHADO
        assert rec.armacao.altura_aro_mm >= 30


def test_formula_score_50_30_20_e_penalizacao_de_evitada() -> None:
    quiz = QuizInput(
        estilo=Estilo.MODERNO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.LEVE_MEDIO,
        tipo_lente=TipoLente.VISAO_SIMPLES,
        material_preferido=MaterialPreferido.METAL,
    )
    # Rosto redondo: retangular e priorizada (50), oval e evitada (10), gatinho e neutra (30)
    # Material metal aceita titanio e misto (20)
    priorizada = _item(
        sku="P",
        formato=FormatoArmacao.RETANGULAR,
        estilo=Estilo.MODERNO,
        material=MaterialArmacao.TITANIO,
    )
    neutra = _item(
        sku="N",
        formato=FormatoArmacao.GATINHO,
        estilo=Estilo.MODERNO,
        material=MaterialArmacao.MISTO,
    )
    evitada = _item(
        sku="E",
        formato=FormatoArmacao.OVAL,
        estilo=Estilo.CLASSICO,
        material=MaterialArmacao.ACETATO,
    )

    s_p = calcular_score(priorizada, FormatoRosto.REDONDO, quiz)
    s_n = calcular_score(neutra, FormatoRosto.REDONDO, quiz)
    s_e = calcular_score(evitada, FormatoRosto.REDONDO, quiz)

    assert s_p.score_total == 100
    assert s_p.detalhe_score.classificacao_rosto == "priorizada"
    assert s_n.score_total == 80
    assert s_n.detalhe_score.classificacao_rosto == "neutra"
    assert s_e.score_total == 25  # 10 + 10 + 5
    assert s_e.detalhe_score.classificacao_rosto == "evitada"


def test_rn06_menos_de_3_itens_e_pool_vazio() -> None:
    quiz = QuizInput(
        estilo=Estilo.CLASSICO,
        uso=CategoriaUso.GRAU,
        faixa_grau=FaixaGrau.ALTO,
        tipo_lente=TipoLente.MULTIFOCAL,
    )
    # Pool com 2 itens (incluindo uma evitada que entra por nao haver 3a opcao)
    pool_2 = [
        _item(sku="A1", formato=FormatoArmacao.OVAL, altura_aro_mm=34),
        _item(sku="A2", formato=FormatoArmacao.REDONDA, altura_aro_mm=35),
    ]
    res_2 = recomendar_armacoes(pool_2, FormatoRosto.REDONDO, quiz)
    assert len(res_2.recomendacoes) == 2
    assert res_2.aviso_pool_reduzido is not None

    # Pool vazio
    res_0 = recomendar_armacoes([], FormatoRosto.REDONDO, quiz)
    assert res_0.recomendacoes == []
    assert res_0.total_elegiveis_opticos == 0
    assert res_0.aviso_pool_reduzido is not None


def test_quiz_invalido_rejeita_grau_sem_faixa() -> None:
    with pytest.raises(ValueError):
        QuizInput(
            estilo=Estilo.CLASSICO,
            uso=CategoriaUso.GRAU,
            faixa_grau=FaixaGrau.NAO_SE_APLICA,
            tipo_lente=TipoLente.VISAO_SIMPLES,
        )
