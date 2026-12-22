import json
import logging
import os
import tempfile

from pathlib import Path
from threading import RLock
from typing import Any


logger = logging.getLogger(__name__)

SCHEMA_VERSION = 1

DEFAULT_PREFERENCES: dict[str, Any] = {
    "engine": "Edge TTS",
    "tts_provider": "Todos",
    "tts_model": "auto",
    "tts_voice": None,
    "edge_locale": "pt-BR",
    "edge_voice": "pt-BR-AntonioNeural",
    "rate": 0,
    "pitch": 0,
    "volume": 0,
    "format": "mp3",
    "chat_model": "auto",
    "script_task": "Adaptar para narração didática",
}

SCRIPT_TASKS = {
    "Gerar roteiro a partir do assunto",
    "Corrigir gramática",
    "Melhorar fluidez",
    "Adaptar para narração didática",
    "Adaptar para narração profissional",
    "Simplificar linguagem técnica",
    "Melhorar pontuação e pausas",
}


class PreferencesError(RuntimeError):
    """Erro relacionado ao armazenamento de preferências."""


class Preferences:
    """Gerencia as preferências persistentes da aplicação."""

    _lock = RLock()

    def __init__(
        self,
        storage_dir: Path | None = None,
    ) -> None:

        default_dir = (
            Path(__file__).resolve().parent / "storage"
        )

        self.storage_dir = (
            storage_dir
            if storage_dir is not None
            else Path(
                os.getenv(
                    "VOICE_STUDIO_STORAGE_DIR",
                    str(default_dir),
                )
            )
        )

        self.path = (
            self.storage_dir / "preferences.json"
        )

    @staticmethod
    def defaults() -> dict[str, Any]:
        """Retorna uma cópia das configurações padrão."""

        return DEFAULT_PREFERENCES.copy()

    @staticmethod
    def _valid_string(value: Any) -> bool:
        return (
            isinstance(value, str)
            and bool(value.strip())
            and len(value) <= 256
        )

    @staticmethod
    def _valid_range(value: Any) -> bool:
        return (
            type(value) is int
            and -50 <= value <= 50
        )

    def validate(
        self,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Normaliza as preferências e descarta valores inválidos."""

        result = self.defaults()

        if not isinstance(data, dict):
            return result

        string_fields = (
            "tts_provider",
            "tts_model",
            "edge_locale",
            "edge_voice",
            "chat_model",
        )

        for field in string_fields:
            value = data.get(field)

            if self._valid_string(value):
                result[field] = value.strip()

        voice = data.get("tts_voice")

        if voice is None:
            result["tts_voice"] = None

        elif self._valid_string(voice):
            result["tts_voice"] = voice.strip()

        engine = data.get("engine")

        if engine in ("Edge TTS", "FreeLLMAPI"):
            result["engine"] = engine

        fmt = data.get("format")

        if fmt in ("mp3", "wav", "ogg"):
            result["format"] = fmt

        task = data.get("script_task")

        if (
            isinstance(task, str)
            and task in SCRIPT_TASKS
        ):
            result["script_task"] = task

        for field in ("rate", "pitch", "volume"):
            value = data.get(field)

            if self._valid_range(value):
                result[field] = value

        return result

    def load(self) -> dict[str, Any]:
        """Carrega as preferências armazenadas."""

        with self._lock:
            try:
                with self.path.open(
                    "r",
                    encoding="utf-8",
                ) as file:
                    payload = json.load(file)

            except FileNotFoundError:
                return self.defaults()

            except (OSError, ValueError) as exc:
                logger.warning(
                    "Falha ao carregar preferências: %s",
                    exc,
                )

                return self.defaults()

            if not isinstance(payload, dict):
                return self.defaults()

            if payload.get("schema_version") != SCHEMA_VERSION:
                logger.warning(
                    "Versão de preferências incompatível."
                )

                return self.defaults()

            return self.validate(
                payload.get("preferences", {})
            )

    def save(
        self,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Grava as preferências de maneira atômica."""

        validated = self.validate(data)

        payload = {
            "schema_version": SCHEMA_VERSION,
            "preferences": validated,
        }

        temporary_path: Path | None = None

        with self._lock:
            try:
                self.storage_dir.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.storage_dir,
                    prefix=".preferences-",
                    suffix=".tmp",
                    delete=False,
                ) as file:

                    temporary_path = Path(file.name)

                    json.dump(
                        payload,
                        file,
                        ensure_ascii=False,
                        indent=2,
                    )

                    file.write("\n")
                    file.flush()
                    os.fsync(file.fileno())

                os.replace(
                    temporary_path,
                    self.path,
                )

            except OSError as exc:
                raise PreferencesError(
                    "Não foi possível salvar as preferências."
                ) from exc

            finally:
                if temporary_path is not None:
                    try:
                        temporary_path.unlink(
                            missing_ok=True
                        )

                    except OSError:
                        logger.warning(
                            "Falha ao remover arquivo temporário."
                        )

        return validated

    def update(
        self,
        changes: dict[str, Any],
    ) -> dict[str, Any]:
        """Atualiza parcialmente as preferências."""

        with self._lock:
            current = self.load()
            current.update(changes)

            return self.save(current)

    def reset(self) -> dict[str, Any]:
        """Restaura e grava as configurações padrão."""

        return self.save(self.defaults())