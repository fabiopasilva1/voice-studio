# Voice Studio 2.1.0

Aplicação Streamlit para escrever roteiros, ouvir prévias de voz e exportar narrações em MP3, WAV ou OGG. O Edge TTS permite começar sem chave. O FreeLLMAPI é opcional e oferece outros modelos de voz e um assistente de texto em português brasileiro.

**A síntese exige rede.** O texto é enviado ao serviço escolhido. O assistente usa o gateway mesmo quando a narração usa Edge. Use conteúdo que possa compartilhar com esses serviços e confira as cotas e condições de uso de cada provedor. A integração com Edge TTS é não oficial.

## Início rápido com Docker Compose

Na raiz do projeto, crie o arquivo de ambiente se ele ainda não existir.

**Linux e macOS**

```sh
test -f .env || cp .env.example .env
docker compose up -d --build
docker compose ps
```

**Windows com PowerShell**

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose up -d --build
docker compose ps
```

Abra [o estúdio local](http://127.0.0.1:8501). Escolha **Edge TTS**, selecione **pt-BR** e clique em **Testar voz**. Em **Texto da narração**, digite “Hoje vamos testar nossa primeira narração.” Clique em **Gerar narração**, ouça o resultado e use **Exportar áudio**.

Para acessar pela rede, configure `VOICE_STUDIO_HOST` no `.env`. Confira as [opções de endereço e porta](docs/instalacao.md#endereço-de-escuta).

Para encerrar, execute `docker compose down`. As preferências ficam em `./storage`. Se aparecer um aviso ao salvar, confira as [permissões do volume](docs/instalacao.md#permissões-do-volume).

## Documentação

| Objetivo | Guia |
| --- | --- |
| Instalar com Python 3.12 ou Docker, configurar o gateway e publicar | [Instalação e operação](docs/instalacao.md) |
| Escolher vozes, editar roteiros, exportar e resolver erros | [Manual de uso](docs/uso.md) |
| Entender módulos, chamadas HTTP e arquivos JSON | [Arquitetura e contratos](docs/arquitetura.md) |
| Relatar problemas, propor alterações e enviar código | [Como contribuir](CONTRIBUTING.md) |
| Verificar mudanças antes da revisão | [Plano de testes](docs/testes.md) |
| Consultar regras de convivência ou comunicar falhas em privado | [Código de conduta](CODE_OF_CONDUCT.md) e [Segurança](SECURITY.md) |

## Licença

Copyright © 2026 fabiopasilva1

O código e a documentação original do Voice Studio são distribuídos sob a [GNU Affero General Public License, versão 3](LICENSE), exclusivamente nessa versão (`AGPL-3.0-only`). Você pode usar, modificar e redistribuir o projeto, inclusive comercialmente, conforme os termos da licença. O software é fornecido sem garantia, nos limites permitidos pela legislação aplicável.

Se você modificar o programa e permitir que usuários interajam com essa versão pela rede, ofereça a eles acesso gratuito e visível ao código-fonte correspondente. Consulte o [guia de licenciamento](docs/licenca.md) para publicar uma versão modificada e verificar o tratamento de áudios e serviços externos.
