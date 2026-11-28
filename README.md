# 🌳 Tree Content Generator

**Um gerador de árvore de diretórios que abre o que está dentro.**

O Tree Content Generator percorre qualquer pasta e produz um arquivo Markdown com a
árvore de diretórios e — opcionalmente — o **conteúdo** de cada arquivo. Diferente
de ferramentas parecidas, ele não confia na extensão: **detecta o formato real por
magic bytes** e abre arquivos compactados, imagens de disco e imagens Android
diretamente, sem extrair nada no disco.

O resultado é um `.md` autocontido (ou um `.md` + pasta de transcrições) que você
pode mandar por e-mail, colar numa issue do GitHub, ou usar como contexto para uma
IA. Tudo em Python puro, com ferramentas externas opcionais para formatos exóticos.

---

## ✨ O que ele faz

- 📂 **Árvore de diretórios** com ícones, tamanhos e estatísticas
- 📝 **Transcrição de arquivos de texto** (com syntax highlighting apropriado)
- 🗜️ **Abre containers** — `.zip`, `.tar`, `.tar.gz`, `.deb`, `.apk`, `.7z`,
  `.iso`, `.img`, `.squashfs`, `.docx`, `.jar`, e mais
- 🎯 **Detecta o formato por magic bytes**, não por extensão — um `.docx` é
  reconhecido como zip, um `.img` é reconhecido como ext4/FAT/Android sparse
- 🔁 **Recursão em containers aninhados** — um `.tar.gz` dentro de um `.zip`
  dentro de um `.deb` é aberto até o fim, em memória, sem extrair nada
- 🎛️ **Três modos de container**: ignorar, apenas listar, ou listar e transcrever
- 🧩 **Saída inline ou separada** — tudo no `.md`, ou `.md` enxuto + pasta com um
  arquivo por transcrição
- 🛡️ **Não trava** — proteção contra symlinks circulares, sockets, FIFOs,
  arquivos corrompidos e arquivos grandes
- 🔍 **Diagnóstico inicial** — mostra quais ferramentas externas estão
  disponíveis antes de rodar

---

## 🚀 Início Rápido (Recomendado)

```bash
# 1. Clone o projeto
git clone https://github.com/SEU-USUARIO/tree-content-generator.git
cd tree-content-generator

# 2. Instala TUDO com um comando (Python + sistema + comando global)
python3 install.py

# 3. Pronto! Use de QUALQUER diretório
tree-content-generator
```

> **O comando `tree-content-generator` usa automaticamente o diretório atual como entrada.**  
> Não precisa passar `-d .` — basta entrar na pasta do projeto e rodar.

---

## 📦 Opções de Instalação

### 1. Instalador Python Universal (`install.py`) — **RECOMENDADO**

```bash
python3 install.py              # Interativo (padrão)
python3 install.py --auto       # 100% automático (CI/CD, scripts)
python3 install.py --check      # Só verifica o estado
python3 install.py --uninstall  # Remove tudo
python3 install.py --system     # Instala em /usr/local/bin (precisa sudo)
```

**O que ele faz automaticamente:**
| Etapa | Descrição |
|-------|-----------|
| 🔍 **Detecta SO** | Ubuntu/Debian (apt), Fedora/RHEL (dnf), Arch (pacman), macOS (brew) |
| 🐍 **Venv Python** | Cria `.venv` local se não existir |
| 📦 **Deps Python** | `pycdlib`, `zstandard`, `py7zr`, `chardet` via pip |
| 🔧 **Deps Sistema** | `p7zip`, `e2fsprogs`, `mtools`, `genisoimage`, `squashfs-tools`, `file`, `unrar` |
| 🌐 **CLI Global** | Cria `tree-content-generator` em `~/.local/bin` |
| 🛤️ **PATH** | Avisa se `~/.local/bin` não está no PATH |

---

### 2. Via Makefile (Alternativa)

```bash
make install-py        # Instalador Python interativo
make install-py-auto   # Totalmente automático
make install-py-check  # Verifica estado
make uninstall-py      # Remove

# Ou modo tradicional:
make install           # pip + sistema
make check             # Diagnóstico
make run               # Executa interativo
```

---

### 3. Instalação Mínima (Sem Opcionais)

Nada a fazer. O script roda com `python3 geradordepastasearquivos.py` usando
apenas a biblioteca padrão. Você perde alguns formatos extras, mas o core
funciona:

```bash
python3 geradordepastasearquivos.py
```

---

## 🎯 Uso do Comando Global

Após `python3 install.py`, o comando `tree-content-generator` está disponível
em **qualquer pasta**:

```bash
# Modo interativo (padrão se sem argumentos)
tree-content-generator

# Modo não-interativo (direto com flags)
tree-content-generator --tree-only              # Apenas estrutura
tree-content-generator -o saida.md              # Define arquivo de saída
tree-content-generator -d /caminho/projeto      # Diretório específico
tree-content-generator --max-depth 3            # Limita profundidade
tree-content-generator --include-hidden         # Inclui ocultos
tree-content-generator --archive-mode content   # Processa containers
tree-content-generator --max-lines 50           # Limita linhas por arquivo
tree-content-generator --root-only              # Só raiz transcrita
tree-content-generator -y                       # Pula confirmação (auto)
tree-content-generator --help                   # Todas as opções
```

---

## 📋 Formatos Suportados

| Formato | Nativo | Requer ferramenta | Transcreve? |
|---|:---:|:---:|:---:|
| `.zip`, `.jar`, `.apk`, `.docx`, `.xlsx`, `.odt`, `.epub` | ✅ | — | ✅ |
| `.tar`, `.tar.gz`, `.tgz`, `.tar.bz2`, `.tar.xz`, `.tar.zst` | ✅ | — | ✅ |
| `.gz`, `.bz2`, `.xz` (streams soltos) | ✅ | — | ✅ |
| `.zst` | ✅ (Python) | `zstandard` (pip) ou `zstd` | ✅ |
| `.deb`, `.a`, `.ar` | ✅ | — | ✅ |
| **Android boot image** (`ANDROID!`) | ✅ | — | ✅ |
| **MBR / GPT** (imagem particionada) | ✅ | — | ✅ (por partição) |
| **Android sparse image** | — | `simg2img` | ✅ |
| **ext2/3/4** (`.img`) | — | `debugfs` (`e2fsprogs`) | ✅ |
| **FAT12/16/32** (`.img`) | — | `mdir` (`mtools`) | ✅ |
| `.squashfs`, `.sqfs`, `.sfs` | — | `unsquashfs` | lista só |
| `.iso` | — | `isoinfo` **ou** `pycdlib` | lista só |
| `.7z` | — | `7z` **ou** `py7zr` | ✅ |
| `.rar` | — | `unrar` **ou** `7z` | ✅ |

A coluna "Nativo" indica que roda com a biblioteca padrão do Python. A coluna
"Requer ferramenta" mostra o binário ou pacote Python opcional. Se a ferramenta
não estiver instalada, o script apenas **ignora aquele arquivo** e continua —
nunca trava.

📖 Catálogo completo com exemplos: [`docs/FORMATOS.md`](docs/FORMATOS.md)

---

## 🎛️ Makefile — Todos os Alvos

```bash
make help              Mostra esta lista
make install           pip + sistema (tradicional)
make install-pip       Só Python
make install-sistema   Só binários de sistema
make check             Diagnóstico do ambiente
make test              Testes de fumaça (16 checagens)
make run               Executa o gerador interativo
make venv              Cria .venv/
make venv-shell        Abre shell dentro do .venv
make clean             Remove caches e saída gerada
make uninstall         Remove pacotes Python do projeto

# === NOVO: Instalador Python Universal ===
make install-py        Instalador Python interativo (RECOMENDADO 1ª vez)
make install-py-auto   Instalação 100% automática (sem perguntas)
make install-py-check  Verifica estado da instalação
make uninstall-py      Remove via Python
```

Variáveis configuráveis:

```bash
make PYTHON=python3.12 install-pip
make VENV_DIR=.venv-tcg venv
```

---

## 💡 Exemplos de Saída

### Modo "só árvore" — Rápido, apenas nomes

```
tree-content-generator/
├── 📁 src/
│   ├── 📄 main.py
│   └── 📄 utils.py
├── 📄 README.md
└── 📄 LICENSE
```

### Modo "árvore + transcrição" — Inline (tudo no .md)

```markdown
## 🌳 Estrutura de Diretórios

tree-content-generator/
├── 📄 **main.py** (2.1 KB)
│   ```python
│   def main():
│       print("olá")
│   ```
```

### Modo "árvore + transcrição" — Separado (.md + pasta)

```markdown
## 🌳 Estrutura de Diretórios

tree-content-generator/
├── 📄 **main.py** (2.1 KB) → [ver](saida_arquivos/0001__main.py.md)
```

A pasta `saida_arquivos/`:
```
0001__main.py.md
0002__core__engine.py.md
0003__firmware.zip::modem__config.json.md
```

O `::` indica "dentro do archive" — fica óbvio de onde cada transcrição veio.

---

## 🔁 Containers Aninhados (O Diferencial)

O segredo: os handlers **compõem sozinhos**. Um `boot.bin` do OpenDongle passa
por três níveis automaticamente:

```
boot.bin
  ↓ magic: \x3a\xff\x26\xed
Android sparse image
  ↓ simg2img → ext4
ext2/3/4
  ↓ debugfs
/extlinux/extlinux.conf
  ↓ transcrito!
```

A saída no `.md`:
```
├── 🗜️ **boot.bin** (12.4 MB) (android-sparse)
│   └── 🗜️ Conteúdo de `imagem-raw.img` (nível 1, ext):
│       ├── 📁 extlinux/
│       │   └── 📄 extlinux.conf (312 B)
│       │       ```text
│       │       DEFAULT primary
│       │       FDT /dtbs/qcom/msm8916-yiming-uz801v3.dtb
│       │       ```
│       └── 📄 Image.gz (8.2 MB)
```

---

## 🏗️ Arquitetura

Dois conceitos bastam:

**1. Detecção por magic bytes.** A função `detectar_formato_por_magic()` lê os
primeiros 32 KB e casa contra assinaturas conhecidas (`PK\x03\x04` = zip,
`\x1f\x8b` = gzip, `ANDROID!` = boot image, `EFI PART` em offset 512 = GPT).

**2. Handler registry.** Cada formato tem um handler que implementa:
```python
class Handler:
    nome = 'zip'
    def disponivel(self):           # ferramenta instalada?
    def listar(self, source):        # [(nome, tamanho, is_dir), ...]
    def ler(self, source, nome):     # bytes do membro
```

O processador recursivo chama `listar()`, monta a árvore visual, e — para cada
membro — pergunta ao `detectar_formato_por_magic()` se aquele membro também é um
container. Se for, recursa com o handler apropriado. Nada é extraído em disco:
tudo trafega via `io.BytesIO`.

📖 Explicação completa: [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md)

---

## 🧪 Testes

```bash
make test
```

Roda 16 checagens de fumaça que criam arquivos temporários em `/tmp` e validam:
- Detecção por magic bytes de `zip`, `gzip`, `tar`, `tgz`, `android-boot`
- `ZipHandler` e `TarHandler` listam e leem corretamente
- `Registry.escolher` escolhe o handler certo por magic
- MBR falso (`55 AA` em 510) é reconhecido como disco
- Symlink circular não trava a geração
- Escape de Markdown funciona
- `valid_options` rejeita entrada fora da lista
- Modos `inline` e `separate` geram a saída correta

---

## 🐛 Problemas Comuns

### "pip: externally-managed-environment"
Debian 12+ e Ubuntu 24+ bloqueiam `pip install` fora de venv:
```bash
make venv && make install-pip       # recomendado
# ou
pip install --break-system-packages -r requirements.txt
```

### "simg2img não encontrado"
```bash
sudo apt install simg2img
# se não achar:
apt search sparse | grep -i android
```

### Arquivo gerado fica gigante
Use **modo separado** (opção 2 no passo 10) — o `.md` principal continua pequeno.

### `.img` abre só como "não-texto"
```bash
file disco.img
fdisk -l disco.img
```

---

## 🛠️ Desenvolvimento

### Estrutura
```
.
├── Makefile
├── requirements.txt
├── instalar_opcionais.sh
├── install.py                      ← NOVO: instalador universal
├── tree_content_generator          ← NOVO: wrapper CLI
├── geradordepastasearquivos.py     ← arquivo principal (v6)
├── docs/
│   ├── FORMATOS.md
│   └── ARQUITETURA.md
├── exemplos/
│   └── saida-exemplo.md
└── tests/
    └── testes_smoke.py
```

### Adicionar suporte a um novo formato
1. Crie uma classe que herde de `Handler`, implemente `listar()` e `ler()`
2. Adicione a assinatura em `MAGIC`
3. Registre a classe em `Registry.__init__`

### Rodar testes antes de commitar
```bash
make test && make clean
```

---

## 📜 Licença

MIT — veja [LICENSE](LICENSE).

Você pode usar, modificar, redistribuir e vender sem restrição, mantendo o aviso
de copyright original.

---

## 👤 Autor

Feito por **[@pianissimobr](https://github.com/pianissimobr)** — reaproveitamento
de hardware, documentação de projeto e inclusão digital. 🇧🇷

---

## 🙏 Créditos

- **`file(1)` magic database** — referência para as assinaturas de magic bytes
- **`tarfile`, `zipfile`, `gzip`, `bz2`, `lzma`** — biblioteca padrão do Python
- **`pycdlib`** (por Chris Lalancette) — leitura de ISO em Python puro
- **`zstandard`** (por Gregory Szorc) — bindings Python para libzstd
- **`py7zr`** (por Hiroshi Miura) — leitura de `.7z` em Python puro
- **`simg2img`** (Android Open Source Project) — conversão de sparse images

> Este projeto nasceu de uma pergunta simples: e se a gente pudesse mandar um
> projeto inteiro — com firmware, binários e tudo — como um único arquivo de
> texto?