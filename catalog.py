import json
from functools import cached_property
from pathlib import Path
from typing import Any


class CatalogError(RuntimeError):
    """Erro relacionado ao carregamento dos catálogos."""


class Catalog:
    """Gerencia os catálogos locais de modelos e vozes TTS."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = (
            data_dir
            if data_dir is not None
            else Path(__file__).resolve().parent / "data"
        )

    def _load_json(self, filename: str) -> dict[str, Any]:
        path = self.data_dir / filename

        try:
            with path.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)

        except FileNotFoundError as exc:
            raise CatalogError(
                f"Catálogo não encontrado: {filename}"
            ) from exc

        except (OSError, ValueError) as exc:
            raise CatalogError(
                f"Falha ao carregar catálogo: {filename}"
            ) from exc

        if not isinstance(data, dict):
            raise CatalogError(
                f"Estrutura inválida: {filename}"
            )

        if data.get("schema_version") != 1:
            raise CatalogError(
                f"Versão de catálogo incompatível: {filename}"
            )

        return data

    @cached_property
    def _models_data(self) -> dict[str, Any]:
        return self._load_json("tts_models.json")

    @cached_property
    def _voices_data(self) -> dict[str, Any]:
        return self._load_json("tts_voices.json")

    def get_models(self) -> list[dict[str, Any]]:
        models = self._models_data.get("models")

        if not isinstance(models, list):
            raise CatalogError("Lista de modelos inválida.")

        return [dict(model) for model in models]

    def get_model(self, model_id: str) -> dict[str, Any] | None:
        return next(
            (
                model
                for model in self.get_models()
                if model["id"] == model_id
            ),
            None,
        )

    def get_providers(self) -> list[str]:
        return sorted({
            model["provider"]
            for model in self.get_models()
        })

    def get_models_by_provider(
        self,
        provider: str,
    ) -> list[dict[str, Any]]:
        return [
            model
            for model in self.get_models()
            if model["provider"] == provider
        ]

    def get_voices(self, model_id: str) -> list[dict[str, Any]]:
        data = self._voices_data

        associations = data.get("model_voice_groups", {})
        groups = data.get("voice_groups", {})
        validations = data.get("validated_voices", {})

        group_id = associations.get(model_id)

        if not group_id:
            return []

        voices = groups.get(group_id, [])
        model_validations = validations.get(model_id, {})

        result = []

        for voice in voices:
            validation = model_validations.get(voice["id"], {})

            result.append({
                **voice,
                "validated": validation.get("validated", False),
                "languages": list(validation.get("languages", [])),
            })

        return result

    def get_validated_voices(
        self,
        model_id: str,
        language: str | None = None,
    ) -> list[dict[str, Any]]:
        return [
            voice
            for voice in self.get_voices(model_id)
            if voice["validated"]
            and (
                language is None
                or language in voice["languages"]
            )
        ]

    def reload(self) -> None:
        self.__dict__.pop("_models_data", None)
        self.__dict__.pop("_voices_data", None)