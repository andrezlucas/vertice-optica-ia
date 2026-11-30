from backend.app.models import (
    AlturaPonteNasal,
    AnaliseFacialVLM,
    FormatoRosto,
    LarguraAparente,
)
from backend.scripts.avaliar_dataset import (
    calculate_accuracy,
    calculate_interrater_agreement,
    has_complete_consensus,
    prediction_to_row,
)


def test_missing_consensus_and_non_applicable_second_evaluator_are_supported() -> None:
    labels = {
        f"F{number:02d}": {
            "avaliador_1_valido": "",
            "avaliador_1_formato": "",
            "avaliador_2_valido": "nao_aplicavel",
            "avaliador_2_formato": "nao_aplicavel",
            "consenso_valido": "",
            "consenso_formato": "",
        }
        for number in range(1, 11)
    }

    assert has_complete_consensus(labels) is False
    assert calculate_accuracy({}, labels) is None
    assert calculate_interrater_agreement(labels) is None


def test_accuracy_uses_only_available_consensus_labels() -> None:
    labels = {
        "F01": {
            "consenso_formato": "oval",
            "avaliador_1_formato": "oval",
            "avaliador_2_formato": "nao_aplicavel",
        },
        "F02": {
            "consenso_formato": "redondo",
            "avaliador_1_formato": "redondo",
            "avaliador_2_formato": "nao_aplicavel",
        },
        "F03": {
            "consenso_formato": "",
            "avaliador_1_formato": "",
            "avaliador_2_formato": "nao_aplicavel",
        },
    }
    predictions = {
        "F01": {"formato_predito": "oval"},
        "F02": {"formato_predito": "quadrado"},
    }

    accuracy = calculate_accuracy(predictions, labels)

    assert accuracy is not None
    assert accuracy.total == 2
    assert accuracy.correct == 1
    assert calculate_interrater_agreement(labels) is None


def test_prediction_row_does_not_invent_confidence() -> None:
    analysis = AnaliseFacialVLM(
        rosto_valido=True,
        formato_rosto=FormatoRosto.OVAL,
        largura_aparente=LarguraAparente.MEDIA,
        altura_ponte_nasal=AlturaPonteNasal.MEDIA,
    )

    row = prediction_to_row("F01", analysis, 812)

    assert row == {
        "id_foto": "F01",
        "valido": "true",
        "formato_predito": "oval",
        "confianca": "",
        "latencia_ms": "812",
    }
