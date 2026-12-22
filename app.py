import asyncio
import os
from typing import Any

import edge_tts
import streamlit as st

from audio import convert, edge_speech, get_mime_type
from catalog import Catalog
from gateway import Gateway
from preferences import Preferences, PreferencesError


APP_NAME = "Voice Studio"
APP_VERSION = "2.1.0"
MAX_TEXT_LENGTH = 20000

PREVIEW_TEXT = (
    "Olá! Seja bem-vindo ao Voice Studio. "
    "Esta é uma demonstração da voz selecionada, "
    "com uma narração em português brasileiro."
)

DEFAULT_VOICE = "__default__"
CUSTOM_VOICE = "__custom__"
CUSTOM_MODEL = "__custom_model__"

SCRIPT_TASKS = [
    "Gerar roteiro a partir do assunto",
    "Corrigir gramática",
    "Melhorar fluidez",
    "Adaptar para narração didática",
    "Adaptar para narração profissional",
    "Simplificar linguagem técnica",
    "Melhorar pontuação e pausas",
]


# =========================================================
# CONFIGURAÇÃO E UTILITÁRIOS
# =========================================================


def default_index(options: list, value: Any) -> int:
    """Retorna o índice da opção padrão."""

    return options.index(value) if value in options else 0


@st.cache_data(ttl=3600, show_spinner=False)
def load_edge_voices() -> list[dict]:
    """Consulta o catálogo de vozes do Edge TTS."""

    return asyncio.run(edge_tts.list_voices())


def initialize_state() -> None:
    """Inicializa o estado da sessão e as preferências."""

    defaults = {
        "script": "",
        "draft": "",
        "chat_models": [],
        "audio": None,
        "voice_preview": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if "preferences" not in st.session_state:
        st.session_state["preferences"] = (
            Preferences().load()
        )

def get_preferences() -> dict[str, Any]:
    """Retorna uma cópia das preferências da sessão."""

    return st.session_state["preferences"].copy()  

def persist_preferences(
    settings: dict[str, Any],
) -> None:
    """Persiste somente as preferências modificadas."""

    if not st.session_state.get("preferences_initialized", False):
        st.session_state["preferences_initialized"] = True
        return

    current = get_preferences()

    changes = {
        "engine": settings["engine"],
        "rate": settings["rate"],
        "format": settings["format"],
    }

    if settings["engine"] == "Edge TTS":
        changes.update({
            "pitch": settings["pitch"],
            "volume": settings["volume"],
        })

        if settings.get("preferences_valid", False):
            changes.update({
                "edge_locale": settings["locale"],
                "edge_voice": settings["voice"],
            })

    elif settings["engine"] == "FreeLLMAPI":
        if settings.get("preferences_valid", False):
            changes.update({
                "tts_provider": settings["provider"],
                "tts_model": settings["model"],
                "tts_voice": settings["voice"],
            })

    assistant = st.session_state.get(
        "assistant_preferences", {}
    )

    if assistant.get("chat_model"):
        changes["chat_model"] = assistant["chat_model"]

    if assistant.get("script_task"):
        changes["script_task"] = assistant["script_task"]

    pending = {
        key: value
        for key, value in changes.items()
        if current.get(key) != value
    }

    if not pending:
        return

    try:
        saved = Preferences().update(pending)

        st.session_state["preferences"] = saved

    except PreferencesError as exc:
        st.sidebar.warning(str(exc))      

def reset_preferences() -> None:
    """Restaura as preferências padrão da aplicação."""

    try:
        defaults = Preferences().reset()

    except PreferencesError as exc:
        st.session_state["preferences_error"] = str(exc)
        return

    widget_keys = {
        "synthesis_engine",
        "speech_rate",
        "export_format",
        "edge_locale",
        "edge_pitch",
        "edge_volume",
        "gateway_provider",
        "gateway_custom_model",
        "chat_model",
        "chat_custom_model",
        "script_task",
        "assistant_preferences",
    }

    widget_prefixes = (
        "edge_voice_",
        "gateway_model_",
        "gateway_voice_",
        "custom_voice_",
    )

    for key in list(st.session_state.keys()):
        if (
            key in widget_keys
            or key.startswith(widget_prefixes)
        ):
            del st.session_state[key]

    st.session_state["preferences"] = defaults
    st.session_state["voice_preview"] = None
    st.session_state["preferences_reset"] = True

# =========================================================
# CONFIGURAÇÕES EDGE TTS
# =========================================================


def render_edge_settings() -> dict[str, Any]:
    """Renderiza as configurações do Edge TTS."""
    
    preferences = get_preferences()

    try:
        voices = load_edge_voices()

    except Exception:
        voices = []

    catalog_available = bool(voices)

    if not voices:
        st.warning(
            "Catálogo indisponível. "
            "Utilizando vozes alternativas."
        )

        voices = [
            {
                "Locale": "pt-BR",
                "ShortName": "pt-BR-AntonioNeural",
                "Gender": "Male",
            },
            {
                "Locale": "pt-BR",
                "ShortName": "pt-BR-FranciscaNeural",
                "Gender": "Female",
            },
        ]

    locales = sorted({
        voice["Locale"]
        for voice in voices
    })

    locale = st.selectbox(
        "Idioma",
        locales,
        index=default_index(
            locales,
            preferences["edge_locale"],
        ),
        key="edge_locale",
    )

    selected_voices = {
        voice["ShortName"]: voice
        for voice in voices
        if voice["Locale"] == locale
    }

    def voice_label(voice_id: str) -> str:
        voice = selected_voices[voice_id]

        gender = {
            "Male": "Masculina",
            "Female": "Feminina",
        }.get(voice.get("Gender"), "")

        name = voice_id.removeprefix(f"{locale}-")
        name = name.removesuffix("Neural")

        return f"{name} — {gender}" if gender else name

    voice_options = sorted(selected_voices)

    voice = st.selectbox(
        "Voz",
        voice_options,
        index=default_index(
            voice_options,
            preferences["edge_voice"],
        ),
        format_func=voice_label,
        key=f"edge_voice_{locale}",
    )

    pitch = st.slider(
        "Tonalidade (Hz)",
        -50,
        50,
        preferences["pitch"],
        key="edge_pitch",
    )

    volume = st.slider(
        "Volume (%)",
        -50,
        50,
        preferences["volume"],
        key="edge_volume",
    )

    return {
        "engine": "Edge TTS",
        "model": None,
        "locale": locale,
        "voice": voice,
        "pitch": pitch,
        "volume": volume,
        "preferences_valid": catalog_available,
        "ready": True,
    }


# =========================================================
# CONFIGURAÇÕES FREELLMAPI
# =========================================================


def render_gateway_settings(
    gateway: Gateway,
    catalog: Catalog,
) -> dict[str, Any]:
    """Renderiza modelos e vozes do FreeLLMAPI."""

    preferences = get_preferences()

    if gateway.configured:
        st.success("Gateway configurado")
    else:
        st.warning("Configure o arquivo .env.")

    configured_model = preferences["tts_model"]

    configured_voice = preferences["tts_voice"]

    models = catalog.get_models()

    model_map = {
        model["id"]: model
        for model in models
    }

    default_provider = preferences["tts_provider"]

    providers = [
        "Todos",
        *catalog.get_providers(),
    ]

    provider = st.selectbox(
        "Provedor de síntese",
        providers,
        index=default_index(
            providers,
            default_provider,
        ),
        key="gateway_provider",
    )

    if provider != "Todos":
        models = catalog.get_models_by_provider(
            provider
        )

    model_options = [
        model["id"]
        for model in models
    ]

    model_options.append(CUSTOM_MODEL)

    def model_label(model_id: str) -> str:
        if model_id == CUSTOM_MODEL:
            return "Informar modelo manualmente"

        model = model_map[model_id]

        return (
            f'{model["name"]} — '
            f'{model["provider"]}'
        )

    preferred_model = configured_model

    if configured_model not in model_map:
        preferred_model = CUSTOM_MODEL

    selected_model = st.selectbox(
        "Modelo TTS",
        model_options,
        index=default_index(
            model_options,
            preferred_model,
        ),
        format_func=model_label,
        key=f"gateway_model_{provider}",
    )

    if selected_model == CUSTOM_MODEL:
        model_id = st.text_input(
            "Identificador do modelo",
            value=(
                configured_model
                if configured_model not in model_map
                else ""
            ),
            key="gateway_custom_model",
        ).strip()

    else:
        model_id = selected_model

    model_info = catalog.get_model(model_id)

    if model_info and model_info.get("validated"):
        st.caption("Modelo testado com sucesso.")
    else:
        st.caption("Modelo ainda não validado.")

    available_voices = catalog.get_voices(model_id)

    voice_map = {
        voice["id"]: voice
        for voice in available_voices
    }

    voice_options = [
        DEFAULT_VOICE,
        *voice_map.keys(),
        CUSTOM_VOICE,
    ]

    def voice_label(voice_id: str) -> str:
        if voice_id == DEFAULT_VOICE:
            return "Voz padrão do provedor"

        if voice_id == CUSTOM_VOICE:
            return "Informar voz manualmente"

        voice = voice_map[voice_id]

        gender = {
            "male": "Masculina",
            "female": "Feminina",
        }.get(voice.get("gender"), "")

        parts = [voice["name"]]

        if gender:
            parts.append(gender)

        if voice.get("validated"):
            if "pt-BR" in voice.get("languages", []):
                parts.append("Validada em PT-BR")
            else:
                parts.append("Validada")

        return " — ".join(parts)

    preferred_voice = DEFAULT_VOICE

    if model_id == configured_model:
        if configured_voice in voice_map:
            preferred_voice = configured_voice

        elif configured_voice:
            preferred_voice = CUSTOM_VOICE
    
    selected_voice = st.selectbox(
        "Voz",
        voice_options,
        index=default_index(
            voice_options,
            preferred_voice,
        ),
        format_func=voice_label,
        key=f"gateway_voice_{model_id}",
    )

    if selected_voice == CUSTOM_VOICE:
        voice_id = st.text_input(
            "Identificador da voz",
            value=(
                configured_voice or ""
                if model_id == configured_model
                else ""
            ),
            key=f"custom_voice_{model_id}",
        ).strip()

    elif selected_voice == DEFAULT_VOICE:
        voice_id = None

        st.caption(
            "O gateway selecionará a voz padrão."
        )

    else:
        voice_id = selected_voice

        voice_info = voice_map[voice_id]

        if voice_info.get("validated"):
            st.success("Voz testada com sucesso.")
        else:
            st.caption("Voz ainda não validada.")

    if not available_voices:
        st.info(
            "Este modelo ainda não possui "
            "um catálogo local de vozes."
        )

    st.caption(
        "A velocidade será ajustada pelo FFmpeg."
    )

    return {
        "engine": "FreeLLMAPI",
        "provider": provider,
        "model": model_id,
        "voice": voice_id,
        "pitch": 0,
        "volume": 0,
        "preferences_valid": (
            bool(model_id)
            and (
                selected_voice != CUSTOM_VOICE
                or bool(voice_id)
            )
        ),
        "ready": (
            gateway.configured
            and bool(model_id)
            and (
                selected_voice != CUSTOM_VOICE
                or bool(voice_id)
            )
        ),
    }


# =========================================================
# SÍNTESE DE ÁUDIO
# =========================================================


def synthesize(
    text: str,
    settings: dict[str, Any],
    gateway: Gateway,
    fmt: str,
) -> bytes:
    """Centraliza a geração e conversão do áudio."""

    if not settings["ready"]:
        raise ValueError(
            "Verifique as configurações de síntese."
        )

    rate = settings["rate"]

    if settings["engine"] == "Edge TTS":
        data = asyncio.run(
            edge_speech(
                text=text,
                voice=settings["voice"],
                rate=rate,
                pitch=settings["pitch"],
                volume=settings["volume"],
            )
        )

        speed = 1.0
            
    else:
        data = gateway.speech(
            text=text,
            model=settings["model"],
            voice=settings["voice"],
        )

        speed = 1.0 + rate / 100

    return convert(
        data=data,
        fmt=fmt,
        speed=speed,
    )


# =========================================================
# PRÉVIA DE VOZ
# =========================================================


def render_voice_preview(
    settings: dict[str, Any],
    gateway: Gateway,
) -> None:
    """Gera uma amostra da configuração selecionada."""

    signature = (
        settings["engine"],
        settings["model"],
        settings["voice"],
        settings["rate"],
        settings["pitch"],
        settings["volume"],
    )

    if st.button(
        "Testar voz",
        use_container_width=True,
        disabled=not settings["ready"],
    ):
        try:
            with st.spinner("Gerando amostra..."):
                data = synthesize(
                    PREVIEW_TEXT,
                    settings,
                    gateway,
                    "mp3",
                )

            st.session_state.voice_preview = {
                "data": data,
                "signature": signature,
            }

        except Exception as exc:
            st.error(f"Falha na prévia: {exc}")

    preview = st.session_state.voice_preview

    if preview and preview["signature"] == signature:
        st.audio(
            preview["data"],
            format="audio/mpeg",
        )


# =========================================================
# BARRA LATERAL
# =========================================================


def render_sidebar(
    gateway: Gateway,
    catalog: Catalog,
) -> dict[str, Any]:
    """Renderiza as configurações de narração."""

    preferences = get_preferences()

    with st.sidebar:
        st.header("Configurações")

        engines = ["Edge TTS", "FreeLLMAPI"]

        engine = st.radio(
            "Motor de síntese",
            engines,
            index=default_index(
                engines,
                preferences["engine"],
            ),
            key="synthesis_engine",
        )

        st.divider()

        if engine == "Edge TTS":
            settings = render_edge_settings()
        else:
            settings = render_gateway_settings(
                gateway,
                catalog,
            )

        settings["rate"] = st.slider(
            "Velocidade (%)",
            -50,
            50,
            preferences["rate"],
            key="speech_rate",
        )

        st.caption(
            f'Velocidade: '
            f'{1 + settings["rate"] / 100:.2f}x'
        )

        render_voice_preview(settings, gateway)

        st.divider()

        formats = ["mp3", "wav", "ogg"]

        settings["format"] = st.selectbox(
            "Formato de exportação",
            formats,
            index=default_index(
                formats,
                preferences["format"],
            ),
            format_func=str.upper,
            key="export_format",
        )

        st.divider()

        st.button(
            "Restaurar configurações padrão",
            key="reset_preferences_button",
            on_click=reset_preferences,
            use_container_width=True,
        )

        if st.session_state.pop("preferences_reset", False):
            st.success("Configurações restauradas.")

        error = st.session_state.pop(
            "preferences_error", None
        )

        if error:
            st.error(error)

        st.divider()

        st.caption(f"{APP_NAME} — v{APP_VERSION}")
        source_url = os.getenv("VOICE_STUDIO_SOURCE_URL", "").strip() or (
            "https://github.com/fabiopasilva1/voice-studio"
        )
        st.caption(
            "© 2026 fabiopasilva1 · Sem garantia  \n"
            "[AGPL-3.0-only](https://www.gnu.org/licenses/agpl-3.0.txt) · "
            f"[Código-fonte]({source_url})"
        )

    return settings
# =========================================================
# ASSISTENTE DE ROTEIRO
# =========================================================


def apply_draft() -> None:
    """Transfere o roteiro editado para a narração."""

    st.session_state.script = (
        st.session_state.get(
            "draft_editor",
            st.session_state.draft,
        )[:MAX_TEXT_LENGTH]
    )


def render_script_assistant(
    gateway: Gateway,
) -> None:
    """Renderiza o assistente de edição com IA."""

    preferences = get_preferences()

    with st.expander("Assistente de roteiro com IA"):
        if not gateway.configured:
            st.warning(
                "Configure o FreeLLMAPI para "
                "utilizar o assistente."
            )
            return

        if st.button("Atualizar modelos disponíveis"):
            try:
                with st.spinner("Consultando modelos..."):
                    models = gateway.list_models(
                        available_only=True
                    )

                st.session_state.chat_models = [
                    model["id"]
                    for model in models
                ]

            except Exception as exc:
                st.error(str(exc))

        configured_model = preferences["chat_model"]

        options = list(dict.fromkeys([
            "auto",
            configured_model,
            *st.session_state.chat_models,
            CUSTOM_MODEL,
        ]))

        selected_model = st.selectbox(
            "Modelo de IA",
            options,
            index=default_index(
                options,
                configured_model,
            ),
            format_func=lambda model: (
                "Informar modelo manualmente"
                if model == CUSTOM_MODEL
                else model
            ),
            key="chat_model",
        )

        if selected_model == CUSTOM_MODEL:
            chat_model = st.text_input(
                "Identificador do modelo de IA",
                key="chat_custom_model",
            ).strip()

        else:
            chat_model = selected_model

        task = st.selectbox(
            "Ação",
            SCRIPT_TASKS,
            index=default_index(
                SCRIPT_TASKS,
                preferences["script_task"],
            ),
            key="script_task",
        )

        st.session_state["assistant_preferences"] = {
            "chat_model": chat_model,
            "script_task": task,
        }

        prompt = st.text_area(
            "Assunto ou texto para edição",
            height=160,
            max_chars=MAX_TEXT_LENGTH,
        )

        if st.button(
            "Processar com IA",
            disabled=(
                not prompt.strip()
                or not chat_model
            ),
        ):
            try:
                with st.spinner(
                    "Processando roteiro..."
                ):
                    draft = gateway.rewrite(
                        text=prompt,
                        model=chat_model,
                        task=task,
                    )

                st.session_state.draft = draft
                st.session_state.draft_editor = draft

            except Exception as exc:
                st.error(str(exc))

        if st.session_state.draft:
            st.text_area(
                "Resultado",
                key="draft_editor",
                height=200,
            )

            st.button(
                "Usar resultado na narração",
                on_click=apply_draft,
            )


# =========================================================
# EDITOR DE NARRAÇÃO
# =========================================================


def render_editor(
    settings: dict[str, Any],
    gateway: Gateway,
) -> None:
    """Renderiza o editor principal."""

    st.subheader("Texto da narração")

    text = st.text_area(
        "Roteiro",
        key="script",
        height=300,
        max_chars=MAX_TEXT_LENGTH,
        label_visibility="collapsed",
        placeholder=(
            "Digite ou cole o texto que deseja "
            "transformar em uma narração..."
        ),
    )

    col1, col2 = st.columns(2)

    col1.metric("Caracteres", len(text))
    col2.metric("Palavras", len(text.split()))

    if st.button(
        "Gerar narração",
        type="primary",
        use_container_width=True,
        disabled=(
            not text.strip()
            or not settings["ready"]
        ),
    ):
        try:
            with st.spinner("Gerando narração..."):
                data = synthesize(
                    text,
                    settings,
                    gateway,
                    settings["format"],
                )

            st.session_state.audio = {
                "data": data,
                "format": settings["format"],
                "engine": settings["engine"],
                "model": settings["model"],
                "voice": settings["voice"],
            }

            st.success("Narração gerada com sucesso.")

        except Exception as exc:
            st.error(f"Falha na geração: {exc}")


# =========================================================
# REPRODUTOR E EXPORTAÇÃO
# =========================================================


def render_audio_player() -> None:
    """Renderiza a última narração gerada."""

    audio = st.session_state.audio

    if not audio:
        return

    st.divider()
    st.subheader("Narração gerada")

    fmt = audio["format"]
    mime = get_mime_type(fmt)

    details = [
        audio["engine"],
        audio["model"],
        audio["voice"] or "Voz padrão",
        fmt.upper(),
    ]

    st.caption(
        " | ".join(
            str(item)
            for item in details
            if item
        )
    )

    st.audio(
        audio["data"],
        format=mime,
    )

    st.download_button(
        "Exportar áudio",
        data=audio["data"],
        file_name=f"narracao.{fmt}",
        mime=mime,
        use_container_width=True,
    )


# =========================================================
# APLICAÇÃO PRINCIPAL
# =========================================================


def main() -> None:
    """Ponto de entrada da aplicação."""

    st.set_page_config(
        page_title=f"{APP_NAME} 2.1",
        page_icon="🎙️",
        layout="wide",
    )

    initialize_state()

    gateway = Gateway()
    catalog = Catalog()

    st.title(f"{APP_NAME} 2.1")

    st.caption(
        "Estúdio de narração e edição de roteiros"
    )

    settings = render_sidebar(
        gateway,
        catalog,
    )

    render_script_assistant(gateway)

    persist_preferences(settings)

    render_editor(
        settings,
        gateway,
    )

    render_audio_player()


if __name__ == "__main__":
    main()