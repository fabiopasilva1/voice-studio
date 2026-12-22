# Segurança e privacidade

## Relato responsável

Evite publicar vulnerabilidades, tokens, gravações ou detalhes de exploração em issues e pull requests. Na [área de segurança do projeto](https://github.com/fabiopasilva1/voice-studio/security), use **Report a vulnerability** se disponível. Caso contrário, procure um contato privado divulgado pelo [responsável pelo repositório](https://github.com/fabiopasilva1). Se não houver contato disponível, solicite apenas um canal privado, sem expor detalhes técnicos.

Inclua versão ou commit, tipo de instalação, impacto, condições necessárias e passos mínimos com dados fictícios. Remova segredos e informações pessoais dos anexos. Aguarde coordenação com a manutenção antes de divulgar detalhes. Não há prazo de resposta ou matriz de versões suportadas publicados.

Se uma chave for exposta, revogue-a no gateway, gere outra, atualize o ambiente e recrie o serviço. Confira o histórico de uso. Apagar a mensagem ou o arquivo não invalida a chave.

## Limites da aplicação

- A interface não possui autenticação própria. Quem tiver acesso pode usar a integração configurada e consumir cota. Restrinja o acesso e proteja conexões remotas.
- A narração envia o roteiro ao motor escolhido. O assistente envia a tarefa e o texto ao gateway. Consulte as políticas de retenção dos serviços antes de usar dados sensíveis.
- O áudio passa por arquivos temporários durante a conversão e permanece disponível na sessão. Os downloads ficam sob responsabilidade de quem os salvou.
- O arquivo de preferências é compartilhado. Evite inserir informações confidenciais em identificadores manuais.
- Guarde chaves em ambiente protegido. Não compartilhe a saída completa de comandos que exibam variáveis, como `docker compose config` sem `--quiet`.

Consulte [instalação e operação](docs/instalacao.md) para configurar acesso, volumes e persistência.
