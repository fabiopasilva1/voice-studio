# Como contribuir com o Voice Studio

Aceitamos correções, melhorias de acessibilidade, documentação, testes e atualizações dos catálogos. Siga o [código de conduta](CODE_OF_CONDUCT.md). Para vulnerabilidades, use o [procedimento privado](SECURITY.md).

## Antes de começar

Pesquise nas [issues](https://github.com/fabiopasilva1/voice-studio/issues) se o assunto já foi relatado. Para um erro, descreva o ambiente, os passos mínimos, o esperado e o observado. Para uma melhoria, explique quem precisa dela e como verificar o resultado. Discuta antes mudanças que quebrem compatibilidade, incluam dependências relevantes ou enviem dados a um novo serviço. Correções pequenas podem ir direto para revisão.

## Fluxo de trabalho

1. Se não puder enviar branches ao repositório, faça um fork e clone sua cópia. Parta da versão atual de `main`.
2. Crie uma branch curta e descritiva, por exemplo `git switch -c fix/previa-de-voz`.
3. Prepare o [ambiente de desenvolvimento](docs/instalacao.md) e use o [armazenamento isolado](docs/testes.md). Faça uma mudança por objetivo.
4. Execute as verificações aplicáveis do [plano de testes](docs/testes.md). Documente os resultados e as limitações.
5. Confira `git status --short` e adicione apenas os arquivos pretendidos com `git add -- caminho/do/arquivo`. Revise `git diff --cached` e `git diff --cached --check`.
6. Use commits descritivos com prefixo como `fix:`, `feat:`, `docs:`, `test:`, `refactor:` ou `chore:`. Exemplo de mensagem — `fix: preserva a voz ao trocar o formato`.
7. Envie a branch com `git push -u origin HEAD` e abra um pull request para `main`. Relacione a issue, se houver, e preencha o modelo. Responda aos comentários técnicos e repita os testes afetados após alterações.

## Regras para alterações

- Mantenha compatibilidade com Python 3.12. Siga o estilo do módulo, com quatro espaços, nomes descritivos e tipos nas funções novas. Escreva mensagens da interface e documentação em português brasileiro.
- Mantenha a interface em `app.py` e a lógica de domínio nos [módulos correspondentes](docs/arquitetura.md). Se criar um módulo, confira se o Dockerfile o copia.
- Preserve o uso do Edge sem chave. Trate falhas externas com mensagens úteis e sem credenciais, cabeçalhos de autenticação ou conteúdo privado.
- Para novas opções, atualize o exemplo de ambiente ou o esquema de preferências conforme a origem do valor. Documente padrões, compatibilidade e migração.
- Para dependências novas, justifique a necessidade e atualize `requirements.txt` e a imagem quando aplicável.
- Para catálogos, siga o [procedimento de validação](docs/arquitetura.md#manutenção-dos-catálogos). Informe modelo, voz e idioma verificados. Não marque como validada uma combinação apenas por aparecer na lista.
- Não envie `.env`, ajustes pessoais de `storage/preferences.json`, gravações privadas ou arquivos gerados nos testes. Só inclua mídia com origem e permissão de uso documentadas.

## Revisão e aceite

Quem revisa deve reproduzir o cenário principal, conferir o tratamento de falhas, a compatibilidade dos arquivos existentes e o impacto sobre privacidade e instalação. Para correções, verifique se o cenário falhava antes e passa depois. Solicite ajustes com exemplos concretos. Antes de integrar, confirme que os critérios da proposta foram atendidos, as pendências relevantes foram resolvidas e a documentação acompanha a mudança.

## Licença das contribuições

Ao enviar uma contribuição para o código ou a documentação, você concorda em disponibilizá-la sob a [AGPL-3.0-only](LICENSE). Mantenha os avisos de autoria existentes. Inclua apenas material que tenha direito de compartilhar nesses termos e identifique a origem e a licença de componentes de terceiros.

Se publicar uma versão modificada na rede, siga o [guia de licenciamento](docs/licenca.md) para oferecer o código correspondente aos usuários.
