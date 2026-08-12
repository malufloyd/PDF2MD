# PDF2MD

Converte PDFs em Markdown, individualmente ou em lote, em duas versões:

- **IA**: otimizado para poucos tokens (3 sub-modos de imagem).
- **Humano**: preserva a formatação original do PDF (2 sub-modos de imagem).

Interface local em pywebview (sem servidor). Design atual é funcional/básico
por decisão consciente — o polish visual final é um passo futuro separado
(ver `--space-*`/`--color-*` no topo de `ui/style.css`, ponto único de
entrada para o redesign).

## Rodando em desenvolvimento

**macOS / Linux:**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.main
```

**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m app.main
```

No Windows, a janela do pywebview usa o WebView2 (Microsoft Edge) como motor.
Ele já vem pré-instalado no Windows 10 22H2+ e no Windows 11; em versões mais
antigas pode ser necessário instalar o "WebView2 Runtime" separadamente.

## Testes

```bash
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pytest tests/ -q
```

## Empacotando (gera .app no macOS / .exe no Windows)

Rode no SO de destino — o PyInstaller não faz cross-compile, então o `.exe`
do Windows só pode ser gerado rodando estes comandos numa máquina Windows.

**macOS / Linux:**
```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work --noconfirm
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work --noconfirm
```

O resultado fica em `dist/PDF2MD.app` (macOS) ou `dist/PDF2MD/PDF2MD.exe`
(Windows).

> **Nota:** o build do Windows foi escrito para funcionar (mesmo spec,
> mesma lógica), mas só foi testado de fato no macOS — não há uma máquina
> Windows disponível neste ambiente para confirmar na prática. Se der
> algum problema específico de Windows ao gerar ou rodar o `.exe`, me
> avise o erro que ajusto.
