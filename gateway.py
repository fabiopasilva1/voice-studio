import os
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()


class GatewayError(RuntimeError):
    """Erro de comunicação ou processamento do FreeLLMAPI."""


class Gateway:
    """Cliente de integração com a API pública do FreeLLMAPI."""

    def __init__(self) -> None:
        self.url = os.getenv(
            "FREELLMAPI_BASE_URL", ""
        ).rstrip("/")

        self.key = os.getenv(
            "FREELLMAPI_API_KEY", ""
        )

        self.timeout = 180.0

    @property
    def configured(self) -> bool:
        return bool(self.url and self.key)

    def request(
        self,
        path: str,
        payload: dict[str, Any] | None = None,
        *,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:

        if not self.configured:
            raise GatewayError(
                "Configure FREELLMAPI_BASE_URL e "
                "FREELLMAPI_API_KEY no arquivo .env."
            )

        try:
            with httpx.Client(
                timeout=self.timeout,
                follow_redirects=False,
                trust_env=False,
            ) as client:

                response = client.request(
                    method="GET" if payload is None else "POST",
                    url=f"{self.url}/{path.lstrip('/')}",
                    headers={
                        "Authorization": f"Bearer {self.key}"
                    },
                    json=payload,
                    params=params,
                )

        except httpx.TimeoutException as exc:
            raise GatewayError(
                "Tempo limite de comunicação com o gateway excedido."
            ) from exc

        except httpx.RequestError as exc:
            raise GatewayError(
                "Não foi possível conectar ao FreeLLMAPI."
            ) from exc

        if not response.is_success:
            self._handle_error(response)

        return response

    @staticmethod
    def _handle_error(response: httpx.Response) -> None:
        messages = {
            400: "Parâmetros inválidos ou modelo incompatível.",
            401: "Credenciais inválidas.",
            403: "Acesso não autorizado.",
            404: "Modelo ou recurso não encontrado.",
            422: "Parâmetros não processáveis.",
            429: "Limite de requisições ou cota excedida.",
            500: "Erro interno do gateway.",
            502: "Falha de comunicação com o provedor.",
            503: "Serviço temporariamente indisponível.",
            504: "Tempo limite do provedor excedido.",
        }

        status = response.status_code
        message = messages.get(
            status,
            "Falha na comunicação com o gateway.",
        )

        raise GatewayError(f"HTTP {status}: {message}")

    @staticmethod
    def _parse_json(
        response: httpx.Response,
    ) -> dict[str, Any]:

        try:
            data = response.json()
        except ValueError as exc:
            raise GatewayError(
                "O gateway retornou um JSON inválido."
            ) from exc

        if not isinstance(data, dict):
            raise GatewayError(
                "Estrutura de resposta inesperada."
            )

        return data

    def list_models(
        self,
        available_only: bool = False,
    ) -> list[dict[str, Any]]:

        params = (
            {"available": "true"}
            if available_only
            else None
        )

        response = self.request(
            "/models",
            params=params,
        )

        data = self._parse_json(response)
        models = data.get("data", [])

        if not isinstance(models, list):
            raise GatewayError(
                "Catálogo de modelos inválido."
            )

        return [
            model
            for model in models
            if isinstance(model, dict)
            and isinstance(model.get("id"), str)
        ]

    def models(self) -> list[str]:
        """Mantém compatibilidade com a interface anterior."""

        return [
            model["id"]
            for model in self.list_models()
        ]

    def speech(
        self,
        text: str,
        model: str = "auto",
        voice: str | None = None,
        instructions: str = "",
        *,
        response_format: str = "wav",
    ) -> bytes:

        if not text.strip():
            raise ValueError(
                "Informe o texto para narração."
            )

        if response_format not in {"wav", "mp3"}:
            raise ValueError(
                "Formato de síntese inválido."
            )

        payload: dict[str, Any] = {
            "input": text,
            "model": model.strip() or "auto",
            "response_format": response_format,
        }

        if voice and voice.strip():
            payload["voice"] = voice.strip()

        response = self.request(
            "/audio/speech",
            payload,
        )

        content_type = response.headers.get(
            "content-type", ""
        ).lower()

        if (
            not content_type.startswith("audio/")
            or not response.content
        ):
            raise GatewayError(
                "O gateway não retornou áudio válido."
            )

        return response.content

    def rewrite(
        self,
        text: str,
        model: str,
        task: str,
    ) -> str:

        if not text.strip():
            raise ValueError(
                "Informe o texto para processamento."
            )

        payload = {
            "model": model.strip() or "auto",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Você é um editor de roteiros. "
                        "Responda apenas com o roteiro em "
                        "português brasileiro, sem comentários. "
                        f"Tarefa: {task}"
                    ),
                },
                {
                    "role": "user",
                    "content": text,
                },
            ],
        }

        response = self.request(
            "/chat/completions",
            payload,
        )

        result = self._parse_json(response)

        try:
            content = result["choices"][0]["message"]["content"]

        except (KeyError, IndexError, TypeError) as exc:
            raise GatewayError(
                "Resposta inválida do modelo de texto."
            ) from exc

        if not isinstance(content, str) or not content.strip():
            raise GatewayError(
                "O modelo não retornou conteúdo textual."
            )

        return content