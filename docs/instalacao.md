# Instalação e operação

[Início](../README.md) · [Manual de uso](uso.md)

Execute os comandos na raiz do projeto. Para obter o código com Git, use `git clone https://github.com/fabiopasilva1/voice-studio.git` e entre em `voice-studio`. Se já tiver uma cópia, preserve seu `.env`.

## Python 3.12

No Linux e macOS, com o módulo venv disponível, execute

```sh
test -f .env || cp .env.example .env
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
```

No Windows com PowerShell e o inicializador Python, execute

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
```

Abra [127.0.0.1 na porta 8501](http://127.0.0.1:8501). Encerre com Ctrl+C. O conversor procura primeiro `ffmpeg` no PATH e depois usa `imageio-ffmpeg`. Para diagnosticar o executável, rode `python -c "from audio import get_ffmpeg; print(get_ffmpeg())"` com o Python do ambiente virtual.

## Configuração

| Variável | Efeito |
| --- | --- |
| `VOICE_STUDIO_HOST` | IP de publicação no host do Compose, padrão `127.0.0.1`. Na execução nativa, use `--server.address`. |
| `VOICE_STUDIO_PORT` | Porta do host no Compose, padrão 8501. Na execução nativa, use a opção `--server.port`. |
| `VOICE_STUDIO_SOURCE_URL` | Link de código-fonte da barra lateral. Por padrão, aponta para o repositório original. Em versões modificadas, siga o [guia de licenciamento](licenca.md). |
| `VOICE_STUDIO_STORAGE_DIR` | Diretório de preferências. Por padrão, pasta `storage` ao lado de `preferences.py`. Na imagem, `/app/storage`. |
| `FREELLMAPI_BASE_URL` | URL base do gateway com o prefixo da API, normalmente `/v1`. |
| `FREELLMAPI_API_KEY` | Chave unificada do gateway. Mantenha as chaves individuais dos provedores no FreeLLMAPI. |

O Python carrega o `.env` com python-dotenv e preserva variáveis já definidas no processo. Reinicie o Streamlit após alterações. No Compose, aplique com `docker compose up -d --force-recreate`.

### Endereço de escuta

Para publicar a porta em todas as interfaces IPv4 do host, configure no `.env`

```dotenv
VOICE_STUDIO_HOST=0.0.0.0
VOICE_STUDIO_PORT=8501
```

Aplique com `docker compose up -d` e confira a publicação com `docker compose port voice-studio 8501`. Dentro do contêiner, o Streamlit continua em `0.0.0.0:8501`.

Em outro dispositivo, acesse o IP do servidor, por exemplo `http://192.168.1.20:8501`. Para publicar em uma única interface, use o IP dela em `VOICE_STUDIO_HOST`. Para voltar ao acesso local, use `127.0.0.1` e reaplique o Compose.

A aplicação não exige login. Restrinja o acesso no firewall e use autenticação externa e TLS se houver exposição pública.

Na execução nativa, substitua `--server.address=127.0.0.1` por `--server.address=0.0.0.0` no comando de inicialização.

### Conectar o FreeLLMAPI

1. Configure os provedores no gateway e obtenha a chave unificada.
2. Defina a URL conforme a rede. Para um gateway local na porta 3001, use `http://localhost:3001/v1` na execução nativa ou `http://host.docker.internal:3001/v1` no Compose, se o serviço aceitar conexões dessa rede. Em rede Docker compartilhada, use o nome DNS e a porta interna do serviço. Para acesso remoto, use HTTPS.
3. Preencha a chave, reinicie e escolha **FreeLLMAPI**. A mensagem **Gateway configurado** indica apenas que URL e chave estão preenchidas. Use **Testar voz** para confirmar o acesso ao modelo.

Para desativar a integração, remova URL e chave do ambiente e do `.env` e reinicie. A opção continua visível. A versão 2.1.0 ignora `FREELLMAPI_ENABLED`, `TTS_DEFAULT_PROVIDER`, `FREELLMAPI_TTS_MODEL`, `FREELLMAPI_TTS_VOICE`, `EDGE_TTS_DEFAULT_VOICE`, `AUDIO_OUTPUT_FORMAT` e `AUDIO_BITRATE`. Escolha motor, modelo, voz e formato na interface. O bitrate MP3 é fixo.

## Docker Compose

Siga o [início rápido](../README.md). A imagem inclui FFmpeg. O Compose publica a porta por padrão em 127.0.0.1, limita o serviço a 512 MiB e 0,5 CPU e reinicia o contêiner com a política `unless-stopped`.

- Valide a configuração com `docker compose config --quiet`.
- Confira o estado com `docker compose ps` e os eventos com `docker compose logs --tail=80 voice-studio`. Revise os logs antes de compartilhá-los.
- Após mudanças no código, nas dependências ou nos catálogos, execute `docker compose up -d --build`. Apenas o armazenamento é montado do host.
- Verifique `http://127.0.0.1:8501/_stcore/health` com o IP e a porta publicados. O teste verifica o Streamlit. Faça uma prévia para verificar a síntese.

### Permissões do volume

O processo na imagem usa UID 10001. A montagem de `./storage` sobrepõe as permissões criadas na imagem. Confira se o processo consegue ler o arquivo e criar e substituir arquivos no diretório.

```sh
docker compose exec voice-studio id
docker compose exec voice-studio ls -ld /app/storage
docker compose exec voice-studio test -w /app/storage
```

No Linux com Docker sem remapeamento de usuários, se o diretório for exclusivo do contêiner, faça uma cópia de segurança e conceda ao UID 10001 acesso ao diretório e ao arquivo existente. Para uso compartilhado com o usuário local, prefira uma ACL específica. Em Docker rootless, confira o UID mapeado no host. Evite permissões globais de escrita.

## Publicação e recuperação

Em plataformas como Coolify, use o Dockerfile, porta interna 8501, verificação em `/_stcore/health`, variáveis no painel e volume persistente em `/app/storage`. A imagem escuta em todas as interfaces internas. Restrinja o acesso com autenticação externa e TLS antes de publicar. O proxy deve aceitar WebSockets.

A aplicação compartilha preferências entre sessões da mesma instalação. Use instâncias e volumes separados quando precisar de isolamento. Para migrar, interrompa as gravações, copie `preferences.json` para o novo volume, confira permissões e abra uma nova sessão. Guarde credenciais separadamente. Áudios e roteiros precisam ser salvos pelo usuário antes de encerrar a sessão.
