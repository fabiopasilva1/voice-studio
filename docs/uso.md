# Manual de uso

[Início](../README.md) · [Configuração do gateway](instalacao.md#conectar-o-freellmapi)

## Da prévia ao arquivo

1. Na barra lateral, escolha **Motor de síntese**. Para Edge TTS, filtre por idioma e selecione a voz. Para FreeLLMAPI, filtre pelo provedor e selecione um modelo TTS. Se o modelo ou a voz não estiver na lista, informe o identificador exato manualmente. A voz padrão deixa a escolha a cargo do gateway.
2. Ajuste a velocidade de −50% a +50%. No Edge, também é possível ajustar tonalidade em ±50 Hz e volume em ±50%. Para comparar vozes, mantenha esses ajustes em zero.
3. Clique em **Testar voz**. A prévia usa uma frase fixa em português brasileiro e sai em MP3. Alterar a voz ou os ajustes oculta a prévia anterior. Cada teste faz uma chamada ao serviço e pode consumir cota.
4. Selecione o formato e cole o roteiro no editor. Confira os contadores de palavras e caracteres. O editor aceita até 20.000 caracteres. Se o provedor impuser um limite menor, separe o roteiro em trechos e exporte cada um.
5. Clique em **Gerar narração**, confira os detalhes acima do reprodutor e clique em **Exportar áudio**. O arquivo se chama `narracao` com a extensão escolhida. Renomeie cada trecho ao salvar.

O reprodutor mantém a última geração bem-sucedida. Alterar texto, voz ou formato exige gerar novamente. Se uma tentativa falhar, confira se ainda está ouvindo a versão anterior.

| Formato | Codificação | Uso sugerido |
| --- | --- | --- |
| MP3 | LAME, 192 kb/s | Compartilhamento |
| WAV | PCM de 16 bits, little-endian | Edição |
| OGG | Vorbis, qualidade 5 | Reprodução em programas compatíveis |

## Assistente de roteiro com IA

Com o gateway configurado, expanda **Assistente de roteiro com IA**. Use **Atualizar modelos disponíveis** e escolha um modelo de texto compatível com chat ou informe seu ID. Essa consulta não atualiza o catálogo de vozes.

Escolha uma ação e informe o assunto ou texto em até 20.000 caracteres. Para experimentar, selecione **Gerar roteiro a partir do assunto** e escreva “Explique a diferença entre som e silêncio em três frases”. Para revisar material existente, há ações de gramática, fluidez, adaptação didática ou profissional, simplificação e pontuação.

Clique em **Processar com IA**, revise e edite **Resultado**. Copie o roteiro antigo se quiser mantê-lo. **Usar resultado na narração** substitui o conteúdo do editor e mantém apenas os primeiros 20.000 caracteres. A geração de áudio é uma etapa separada.

## Preferências

Mudanças válidas são salvas automaticamente após a inicialização. **Restaurar configurações padrão** grava as opções de fábrica, incluindo Edge TTS, pt-BR, Antonio, ajustes em zero e MP3. A cópia versionada de `storage/preferences.json` pode iniciar com valores diferentes, inclusive velocidade de +15%. A restauração afeta o arquivo compartilhado. Roteiros e áudios ficam na sessão.

## Diagnóstico

| Sintoma | O que conferir |
| --- | --- |
| Botão desativado | Preencha o texto. Para o gateway, confira URL, chave e campos manuais de modelo e voz. |
| Catálogo Edge indisponível | A interface oferece Antonio e Francisca como alternativas. Verifique a conexão. A síntese ainda depende do serviço remoto. |
| Modelo sem vozes listadas | Tente a voz padrão ou um ID aceito pelo modelo. Os selos de validação refletem testes registrados no catálogo local. |
| HTTP 400, 404 ou 422 | Confira o prefixo da URL, o ID, a modalidade do modelo e a combinação de modelo e voz. |
| HTTP 401 ou 403 | Revise a chave unificada e as permissões no gateway. |
| HTTP 429 | Confira a cota e aguarde antes de repetir. |
| HTTP 500, 502, 503, 504 ou tempo excedido | Confira gateway e provedor e teste um trecho curto. A troca de motor é manual. |
| Áudio inválido ou falha de conversão | Verifique se o gateway envia bytes de áudio e tipo audio/*, se há espaço temporário e se o FFmpeg suporta o codec escolhido. |
| Preferências não salvas | Verifique o caminho e as [permissões de escrita](instalacao.md#permissões-do-volume). |
