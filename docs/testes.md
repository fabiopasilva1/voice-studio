# Plano de testes

[Contribuição](../CONTRIBUTING.md) · [Instalação](instalacao.md)

O repositório ainda não inclui uma suíte automatizada. Registre no pull request os comandos e cenários executados, o ambiente, o resultado e o que ficou sem verificação. Para mudanças de lógica, inclua testes de regressão reproduzíveis. Prefira respostas simuladas em testes automatizados de rede.

## Verificações locais

Na raiz, com o Python 3.12 do ambiente virtual, execute

```sh
python -m compileall -q app.py audio.py catalog.py gateway.py preferences.py
python -m json.tool data/tts_models.json > /dev/null
python -m json.tool data/tts_voices.json > /dev/null
git diff --check
```

No PowerShell, substitua `/dev/null` por `$null`. Para alterações de implantação, com `.env` criado, rode `docker compose config --quiet`, reconstrua a imagem e valide a saúde e a prévia conforme o [guia de operação](instalacao.md).

Para verificar catálogos e preferências sem rede, salve o trecho a seguir em um arquivo Python temporário na raiz e execute-o com Python 3.12. Remova apenas o arquivo de teste que você criou.

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from catalog import Catalog
from preferences import Preferences

catalog = Catalog()
models = catalog.get_models()
ids = {model["id"] for model in models}
assert len(ids) == len(models) > 0
data = json.loads(Path("data/tts_voices.json").read_text(encoding="utf-8-sig"))
for model, group in data["model_voice_groups"].items():
    assert model in ids and group in data["voice_groups"]
    voices = catalog.get_voices(model)
    assert len({voice["id"] for voice in voices}) == len(voices)
for model, entries in data["validated_voices"].items():
    assert model in ids
    assert set(entries) <= {v["id"] for v in catalog.get_voices(model)}

with TemporaryDirectory() as directory:
    prefs = Preferences(Path(directory))
    assert prefs.load() == prefs.defaults()
    prefs.update({"rate": 20, "volume": 99})
    assert prefs.load()["rate"] == 20
    assert prefs.load()["volume"] == 0
    prefs.path.write_text("{", encoding="utf-8")
    assert prefs.load() == prefs.defaults()
    assert prefs.reset() == prefs.defaults()
print("Verificações concluídas")
```

O aviso sobre JSON inválido é esperado durante o teste de recuperação.

## Armazenamento isolado

Antes de iniciar o Streamlit nativo, execute no mesmo terminal um dos comandos abaixo. Use uma pasta nova para não alterar o arquivo de preferências rastreado pelo Git.

- Linux ou macOS — `export VOICE_STUDIO_STORAGE_DIR="$(mktemp -d)"`
- PowerShell — `$env:VOICE_STUDIO_STORAGE_DIR = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())`

No Compose, use uma cópia de trabalho separada com seu próprio diretório `storage`. Confira a porta publicada se houver outra instância ativa.

## Cenários de aceitação

Use frases fictícias. Chamadas reais podem consumir cota. Execute os casos relacionados à alteração.

| Cenário | Ação e resultado esperado |
| --- | --- |
| Sem gateway | Com URL e chave vazias, confira o aviso no assistente. Edge continua selecionável. Texto em branco desabilita a geração. |
| Prévia | Teste Antonio em pt-BR, mude a velocidade e confira se a prévia antiga desaparece. Gere outra e ouça a diferença. |
| Exportação | Gere em cada formato, baixe e abra em outro reprodutor. Confira extensão, duração positiva e áudio inteligível. |
| Preferências | Altere a velocidade, abra nova sessão e confira o valor. Restaure os padrões e confirme velocidade zero em outra sessão. |
| Gateway | Com credenciais de teste, compare voz padrão e manual. Teste −50% e +50%. Modelo manual vazio deve bloquear a síntese. |
| Assistente | Consulte modelos, processe uma frase, edite o resultado e transfira ao editor. Confira a edição e o limite de 20.000 caracteres. |
| Falha externa | Simule HTTP 401, 429 e resposta de áudio vazia. Confira mensagens, ausência de segredos e manutenção do motor selecionado. |
| Documentação | Siga os comandos em ambiente limpo, abra os links relativos e compare nomes e limites com a interface. |
