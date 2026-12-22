# Voice Studio 2.0

Python 3.12, Streamlit, Edge TTS e gateway FreeLLMAPI opcional.

## Windows (PowerShell)

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

No Windows nativo, ajuste FREELLMAPI_BASE_URL para http://localhost:3001/v1 se o gateway estiver na máquina local. O FFmpeg é fornecido por imageio-ffmpeg se não estiver instalado.

## Docker

Copie .env.example para .env (PowerShell: Copy-Item .env.example .env; Linux: cp .env.example .env). Execute `docker compose up -d --build`. Acesse http://localhost:8501. O endereço host.docker.internal funciona para serviços acessíveis pelo host; ajuste porta e endereço conforme sua instalação. Em rede Docker compartilhada use o DNS real do gateway. Em Coolify use Dockerfile, porta 8501 e health check /_stcore/health, configure variáveis no painel e proteja o acesso.

## Gateway

Cadastre as chaves dos provedores no FreeLLMAPI e use apenas a chave unificada no .env. Configure URL terminada em /v1, ID real do modelo de áudio e voz. Consulte modelos pela interface; a lista pode incluir modelos de texto. O endpoint deve devolver áudio binário WAV ou outro formato reconhecido pelo FFmpeg. Instruções de estilo são opcionais e podem ser rejeitadas por alguns provedores. Não há fallback automático entre Edge e gateway. Limites de texto e cotas dependem do provedor. O modelo de chat também deve ser válido no gateway.

Não exponha a aplicação sem autenticação externa. Textos são enviados ao provedor escolhido. Não envie segredos. Não há armazenamento permanente de áudio. Não publique .env. Edge TTS é não oficial. Verifique licenças comerciais e cotas dos provedores.
