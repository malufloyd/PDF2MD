# PDF2MD

Converte PDFs em Markdown, individualmente ou em lote, em duas versões:

- **IA**: otimizado para poucos tokens (3 sub-modos de imagem).
- **Humano**: preserva a formatação original do PDF (2 sub-modos de imagem).

Interface local em pywebview (sem servidor). Design atual é funcional/básico
por decisão consciente — o polish visual final é um passo futuro separado
(ver `--space-*`/`--color-*` no topo de `ui/style.css`, ponto único de
entrada para o redesign).

## Rodando em desenvolvimento

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.main
```

## Testes

```bash
source .venv/bin/activate
python -m pytest tests/ -q
```

## Empacotando (gera .app no macOS / .exe no Windows)

Rode no SO de destino — o PyInstaller não faz cross-compile.

```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work --noconfirm
```

O resultado fica em `dist/PDF2MD.app` (macOS) ou `dist/PDF2MD/PDF2MD.exe`
(Windows).
