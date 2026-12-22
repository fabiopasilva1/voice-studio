import shutil
import subprocess
import tempfile
from pathlib import Path

import edge_tts
import imageio_ffmpeg


class AudioError(RuntimeError):
    """Erro relacionado à síntese ou processamento de áudio."""


AUDIO_CODECS: dict[str, list[str]] = {
    "mp3": ["-c:a", "libmp3lame", "-b:a", "192k"],
    "wav": ["-c:a", "pcm_s16le"],
    "ogg": ["-c:a", "libvorbis", "-q:a", "5"],
}

AUDIO_MIME_TYPES: dict[str, str] = {
    "mp3": "audio/mpeg",
    "wav": "audio/wav",
    "ogg": "audio/ogg",
}

MIN_SPEED = 0.5
MAX_SPEED = 1.5
FFMPEG_TIMEOUT = 180


def detect_format(data: bytes) -> str | None:
    """Identifica preliminarmente o formato do áudio."""

    if (
        len(data) >= 12
        and data[:4] == b"RIFF"
        and data[8:12] == b"WAVE"
    ):
        return "wav"

    if data.startswith(b"OggS"):
        return "ogg"

    if data.startswith(b"ID3"):
        return "mp3"

    if (
        len(data) >= 2
        and data[0] == 0xFF
        and (data[1] & 0xE0) == 0xE0
        and (data[1] & 0x06) == 0x02
    ):
        return "mp3"

    return None


def get_mime_type(fmt: str) -> str:
    """Retorna o MIME type correspondente ao formato."""

    if fmt not in AUDIO_MIME_TYPES:
        raise ValueError(f"Formato não suportado: {fmt}")

    return AUDIO_MIME_TYPES[fmt]


def get_ffmpeg() -> str:
    """Localiza o executável do FFmpeg."""

    executable = shutil.which("ffmpeg")

    if executable:
        return executable

    try:
        return imageio_ffmpeg.get_ffmpeg_exe()

    except (RuntimeError, OSError) as exc:
        raise AudioError(
            "Executável FFmpeg não encontrado."
        ) from exc


async def edge_speech(
    text: str,
    voice: str,
    rate: int = 0,
    pitch: int = 0,
    volume: int = 0,
) -> bytes:
    """Gera áudio utilizando o Edge TTS."""

    if not text.strip():
        raise ValueError("Informe o texto para narração.")

    if not voice.strip():
        raise ValueError("Informe uma voz válida.")

    if not -50 <= rate <= 50:
        raise ValueError("Velocidade fora do intervalo permitido.")

    if not -50 <= pitch <= 50:
        raise ValueError("Tonalidade fora do intervalo permitido.")

    if not -50 <= volume <= 50:
        raise ValueError("Volume fora do intervalo permitido.")

    audio = bytearray()

    try:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=f"{rate:+d}%",
            pitch=f"{pitch:+d}Hz",
            volume=f"{volume:+d}%",
        )

        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])

    except Exception as exc:
        raise AudioError(
            f"Falha na síntese pelo Edge TTS: {exc}"
        ) from exc

    if not audio:
        raise AudioError(
            "Nenhum áudio recebido do Edge TTS."
        )

    return bytes(audio)


def convert(
    data: bytes,
    fmt: str,
    speed: float = 1.0,
) -> bytes:
    """Converte o áudio e aplica ajustes de velocidade."""

    fmt = fmt.strip().lower()

    if not data:
        raise ValueError("O conteúdo de áudio está vazio.")

    if fmt not in AUDIO_CODECS:
        raise ValueError(f"Formato não suportado: {fmt}")

    if not MIN_SPEED <= speed <= MAX_SPEED:
        raise ValueError(
            "A velocidade deve estar entre 0.5 e 1.5."
        )

    source_format = detect_format(data)

    with tempfile.TemporaryDirectory(
        prefix="voice-studio-"
    ) as directory:

        workspace = Path(directory)

        source = workspace / (
            f"source.{source_format or 'audio'}"
        )

        target = workspace / f"output.{fmt}"

        source.write_bytes(data)

        command = [
            get_ffmpeg(),
            "-nostdin",
            "-v", "error",
            "-y",
            "-i", str(source),
            "-vn",
        ]

        if speed != 1.0:
            command.extend([
                "-af",
                f"atempo={speed}",
            ])

        command.extend(AUDIO_CODECS[fmt])
        command.append(str(target))

        try:
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                timeout=FFMPEG_TIMEOUT,
            )

        except subprocess.TimeoutExpired as exc:
            raise AudioError(
                "Tempo limite de processamento excedido."
            ) from exc

        except subprocess.CalledProcessError as exc:
            details = (exc.stderr or b"").decode(
                "utf-8",
                errors="replace",
            ).strip()

            raise AudioError(
                f"Falha na conversão do áudio: {details}"
            ) from exc

        except OSError as exc:
            raise AudioError(
                "Não foi possível executar o FFmpeg."
            ) from exc

        if not target.is_file():
            raise AudioError(
                "O arquivo de áudio não foi gerado."
            )

        result = target.read_bytes()

        if not result:
            raise AudioError(
                "O arquivo de áudio gerado está vazio."
            )

        if detect_format(result) != fmt:
            raise AudioError(
                "O formato do áudio gerado é inválido."
            )

        return result