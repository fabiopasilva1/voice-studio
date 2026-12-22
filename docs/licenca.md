# Licenciamento do Voice Studio

Copyright © 2026 fabiopasilva1

O [arquivo LICENSE](../LICENSE) contém o [texto oficial da GNU AGPL versão 3](https://www.gnu.org/licenses/agpl-3.0.txt), de 19 de novembro de 2007. O identificador SPDX do projeto é `AGPL-3.0-only`. Este guia resume os termos. Em caso de dúvida, consulte o texto integral.

## Distribuição e modificações

- Ao distribuir cópias, preserve os avisos de autoria, licença e ausência de garantia e inclua a licença completa.
- Ao distribuir uma versão modificada, identifique as alterações e suas datas. Licencie a obra derivada coberta pela AGPL sob a mesma licença. Para distribuição de binários ou imagens, confira as formas de fornecimento do código-fonte correspondente na seção 6.
- O código-fonte correspondente inclui as modificações e os scripts necessários para gerar, instalar e executar a versão, conforme a seção 1. Inclua os arquivos de construção e configuração pertinentes, com exemplos sem segredos.

## Publicação de uma versão modificada na rede

A seção 13 exige uma oferta visível de acesso gratuito ao código-fonte correspondente para todos que interagem remotamente com a versão modificada.

1. Publique o código exato da versão implantada em um repositório ou arquivo acessível aos usuários. Prefira um link fixado no commit da implantação.
2. Defina `VOICE_STUDIO_SOURCE_URL` no ambiente do serviço com a URL completa dessa versão. O valor padrão aponta para o repositório original. Em um fork, atualize esse endereço antes da publicação.
3. Reinicie o serviço. Abra **Código-fonte** na barra lateral com as mesmas permissões de um usuário comum. Confirme que é possível obter o código e que ele corresponde à implantação. Repita a verificação a cada atualização.

## Áudios, marcas e terceiros

A licença cobre o código e a documentação original do projeto. Bibliotecas, FFmpeg e serviços externos têm seus próprios termos. Verifique os direitos aplicáveis antes de reutilizar as amostras `Charon.wav` e `Kore.wav`.

A geração de áudio ou roteiro pelo aplicativo, por si só, não torna o resultado sujeito à AGPL. Considere os direitos sobre o conteúdo de entrada, o material incorporado à saída e as condições do provedor. A licença do software não concede autorização específica para uso de marcas.

Consulte também as [regras de contribuição](../CONTRIBUTING.md).
