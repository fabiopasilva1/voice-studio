# Arquitetura e contratos

[Início](../README.md) · [Como contribuir](../CONTRIBUTING.md)

## Fluxo de execução

1. `app.py` inicializa a sessão Streamlit e carrega as preferências uma vez por sessão. Cada execução cria `Gateway` e `Catalog`, monta a barra lateral e o assistente, salva as mudanças e renderiza o editor e o reprodutor.
2. Para Edge, `load_edge_voices` consulta as vozes com cache de uma hora. `audio.edge_speech` recebe os ajustes e coleta os dados de áudio. Para FreeLLMAPI, `catalog.py` fornece as opções locais e `gateway.py` solicita a síntese.
3. Prévia e narração passam por `app.synthesize`. O Edge aplica a velocidade na síntese. Para o gateway, `audio.convert` aplica o filtro atempo com fator entre 0,5 e 1,5.
4. A conversão escreve entrada e saída em diretório temporário, executa FFmpeg com limite de 180 segundos e verifica o cabeçalho do resultado. O diretório é limpo ao sair do contexto. O reprodutor usa os bytes e os metadados armazenados em `st.session_state`.

## Contrato do FreeLLMAPI

O cliente HTTPX usa autorização Bearer com a chave unificada, timeout de 180 segundos, `follow_redirects=False` e `trust_env=False`. Configure a URL final do serviço. Os caminhos abaixo são relativos à URL base. A aplicação consome esses endpoints externos.

| Operação | Entrada | Resposta esperada |
| --- | --- | --- |
| GET /models?available=true | Consulta do assistente | Objeto JSON com lista `data`. São aproveitados objetos com `id` textual. |
| POST /audio/speech | JSON com `input`, `model`, `response_format` e, se escolhida, `voice` | Corpo binário não vazio com Content-Type iniciado por `audio/`. |
| POST /chat/completions | JSON com `model` e `messages` contendo tarefa em system e texto em user | Texto não vazio em `choices[0].message.content`. |

Exemplo de corpo enviado ao usar a voz padrão do gateway

```json
{
  "input": "Uma frase de teste.",
  "model": "auto",
  "response_format": "wav"
}
```

A interface pede WAV mesmo para exportar OGG ou MP3. O cliente também aceita pedir MP3 diretamente. O parâmetro Python `instructions` de `Gateway.speech` não é enviado. Falhas HTTP e respostas incompatíveis geram `GatewayError`. Não há troca automática de motor.

## Manutenção dos catálogos

Os dois arquivos usam `schema_version` igual a 1. O leitor aceita UTF-8 com ou sem BOM. Os dados ficam em cache na instância de `Catalog` até chamar `reload()` ou criar outra instância.

1. Em [tts_models.json](../data/tts_models.json), acrescente a `models` um objeto com `id` único, `name`, `provider` e `validated` inicialmente falso.
2. Em [tts_voices.json](../data/tts_voices.json), crie ou reutilize uma lista em `voice_groups`. Cada voz precisa de `id` único no grupo e `name`. A interface reconhece `gender` como `male` ou `female`.
3. Em `model_voice_groups`, associe o ID do modelo à chave do grupo. Sem associação, a lista local fica vazia e a interface ainda permite voz padrão ou manual.
4. Teste a combinação antes de marcar o modelo como validado. Registre em `validated_voices` o ID do modelo, depois o ID da voz e o objeto com `validated` e `languages`. Inclua apenas idiomas ouvidos e verificados. A validação de uma voz não se estende a outros modelos do grupo.

## Estado persistente

`preferences.py` lê `preferences.json` com `schema_version: 1` e objeto `preferences`. Os campos aceitos estão em `DEFAULT_PREFERENCES`. O validador descarta chaves desconhecidas, limita identificadores a 256 caracteres e aceita ajustes inteiros de −50 a 50. Arquivo ausente, ilegível ou incompatível leva aos padrões em memória.

`Preferences.update` relê o arquivo e aplica mudanças parciais. A gravação usa arquivo temporário no mesmo diretório, fsync e substituição atômica. O RLock coordena threads do processo. Vários processos podem sobrescrever alterações concorrentes. Ao mudar o esquema, planeje a leitura das versões anteriores e teste a recuperação com uma cópia.
