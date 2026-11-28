#!/usr/bin/env python3
"""
============================================================
Tree Content Generator — Instalador Universal (install.py)
============================================================
Um único comando para instalar tudo e deixar o comando
'tree-content-generator' disponível globalmente.

Uso:
    python3 install.py              # Instalação interativa (padrão)
    python3 install.py --auto       # Totalmente automático (sem perguntas)
    python3 install.py --user       # Força instalação em ~/.local/bin
    python3 install.py --system     # Instala em /usr/local/bin (precisa sudo)
    python3 install.py --uninstall  # Remove tudo
    python3 install.py --check      # Só verifica o estado atual
============================================================
"""

import os
import sys
import subprocess
import shutil
import platform
import venv
import urllib.request
from pathlib import Path
from typing import List, Tuple, Optional, Dict

# ─── Configurações ──────────────────────────────────────────────
PROJECT_DIR = Path(__file__).parent.absolute()
MAIN_SCRIPT = PROJECT_DIR / "geradordepastasearquivos.py"
WRAPPER_SOURCE = PROJECT_DIR / "tree_content_generator"
REQUIREMENTS = PROJECT_DIR / "requirements.txt"
OPTIONAL_INSTALLER = PROJECT_DIR / "instalar_opcionais.sh"

WRAPPER_NAME = "tree-content-generator"
USER_BIN = Path.home() / ".local" / "bin"
SYSTEM_BIN = Path("/usr/local/bin")

# ─── Cores e utilidades ─────────────────────────────────────────
class Colors:
    OK = "\033[92m"
    ER = "\033[91m"
    AV = "\033[93m"
    IN = "\033[94m"
    BO = "\033[1m"
    END = "\033[0m"
    @staticmethod
    def disable():
        Colors.OK = Colors.ER = Colors.AV = Colors.IN = Colors.BO = Colors.END = ""

if not sys.stdout.isatty():
    Colors.disable()

def ok(msg):   print(f"{Colors.OK}  ✓ {msg}{Colors.END}")
def erro(msg): print(f"{Colors.ER}  ✗ {msg}{Colors.END}")
def info(msg): print(f"{Colors.IN}ℹ️  {msg}{Colors.END}")
def aviso(msg): print(f"{Colors.AV}⚠️  {msg}{Colors.END}")
def titulo(msg): print(f"\n{Colors.BO}== {msg} =={Colors.END}")

def run(cmd: List[str], sudo: bool = False, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    if sudo:
        cmd = ["sudo"] + cmd
    try:
        return subprocess.run(cmd, check=check, capture_output=capture, text=True)
    except subprocess.CalledProcessError as e:
        if check:
            raise
        return e

def which(cmd: str) -> Optional[str]:
    return shutil.which(cmd)

# ─── Detecção de SO/Distro ──────────────────────────────────────
def detect_distro() -> Tuple[str, str]:
    """Retorna (family, distro_id). family: apt|dnf|pacman|brew|unknown"""
    system = platform.system().lower()
    if system == "darwin":
        return "brew", "macos"
    if system != "linux":
        return "unknown", system
    
    try:
        with open("/etc/os-release") as f:
            data = {}
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    data[k] = v.strip('"')
        id_like = data.get("ID_LIKE", "").lower()
        distro_id = data.get("ID", "").lower()
        
        if any(x in distro_id for x in ["debian", "ubuntu", "mint", "pop", "kali", "raspbian"]):
            return "apt", distro_id
        if any(x in distro_id for x in ["fedora", "rhel", "centos", "rocky", "almalinux"]):
            return "dnf", distro_id
        if any(x in distro_id for x in ["arch", "manjaro", "endeavouros", "garuda"]):
            return "pacman", distro_id
        if "debian" in id_like or "ubuntu" in id_like:
            return "apt", distro_id
        if "fedora" in id_like or "rhel" in id_like:
            return "dnf", distro_id
        if "arch" in id_like:
            return "pacman", distro_id
    except Exception:
        pass
    return "unknown", "linux"

# ─── Pacotes de sistema por família ─────────────────────────────
SYSTEM_PACKAGES = {
    "apt": {
        "7z": "p7zip-full",
        "simg2img": "android-tools",
        "debugfs": "e2fsprogs",
        "mdir": "mtools",
        "isoinfo": "genisoimage",
        "unsquashfs": "squashfs-tools",
        "file": "file",
        "unrar": "unrar-free",
    },
    "dnf": {
        "7z": "p7zip p7zip-plugins",
        "simg2img": "android-tools",
        "debugfs": "e2fsprogs",
        "mdir": "mtools",
        "isoinfo": "genisoimage",
        "unsquashfs": "squashfs-tools",
        "file": "file",
        "unrar": "unrar",
    },
    "pacman": {
        "7z": "p7zip",
        "simg2img": "android-tools",
        "debugfs": "e2fsprogs",
        "mdir": "mtools",
        "isoinfo": "cdrtools",
        "unsquashfs": "squashfs-tools",
        "file": "file",
        "unrar": "unrar",
    },
    "brew": {
        "7z": "p7zip",
        "simg2img": "android-platform-tools",  # pode não ter simg2img direto
        "debugfs": "e2fsprogs",
        "mdir": "mtools",
        "isoinfo": "cdrtools",
        "unsquashfs": "squashfs-tools",
        "file": "file",
        "unrar": "unrar",
    },
}

REQUIRED_BINARIES = ["7z", "debugfs", "mdir", "isoinfo", "unsquashfs", "file"]
OPTIONAL_BINARIES = ["simg2img", "unrar"]

# ─── Verificações ───────────────────────────────────────────────
def check_sources() -> bool:
    missing = []
    for f in [MAIN_SCRIPT, WRAPPER_SOURCE, REQUIREMENTS]:
        if not f.exists():
            missing.append(str(f.relative_to(PROJECT_DIR)))
    if missing:
        erro(f"Arquivos do projeto não encontrados: {', '.join(missing)}")
        erro("Execute este script a partir do diretório raiz do projeto.")
        return False
    ok(f"Projeto encontrado em: {PROJECT_DIR}")
    return True

def check_command_installed() -> Tuple[bool, Optional[Path]]:
    path = which(WRAPPER_NAME)
    if path:
        ok(f"Comando '{WRAPPER_NAME}' já instalado em: {path}")
        return True, Path(path)
    aviso(f"Comando '{WRAPPER_NAME}' NÃO está instalado")
    return False, None

def check_python_deps() -> List[str]:
    missing = []
    for pkg in ["pycdlib", "zstandard", "py7zr", "chardet"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        aviso(f"Pacotes Python faltando: {', '.join(missing)}")
    else:
        ok("Todas as dependências Python estão instaladas")
    return missing

def check_system_deps() -> Tuple[List[str], List[str]]:
    missing_req = []
    missing_opt = []
    for bin_name in REQUIRED_BINARIES:
        if not which(bin_name):
            missing_req.append(bin_name)
    for bin_name in OPTIONAL_BINARIES:
        if not which(bin_name):
            missing_opt.append(bin_name)
    
    if not missing_req and not missing_opt:
        ok("Todas as ferramentas de sistema estão disponíveis")
    else:
        if missing_req:
            aviso(f"Binários recomendados faltando: {', '.join(missing_req)}")
        if missing_opt:
            info(f"Binários opcionais faltando: {', '.join(missing_opt)}")
    return missing_req, missing_opt

# ─── Instalação ─────────────────────────────────────────────────
def install_python_deps(auto: bool = False) -> bool:
    titulo("Instalando dependências Python")
    
    if not REQUIREMENTS.exists():
        aviso("requirements.txt não encontrado")
        return False
    
    # Detecta se tem venv ativo
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    venv_dir = PROJECT_DIR / ".venv"
    use_venv = venv_dir.exists() and not in_venv
    
    if use_venv:
        info("Usando venv local (.venv)")
        pip = venv_dir / "bin" / "pip"
        python = venv_dir / "bin" / "python"
    else:
        pip = "pip3"
        python = "python3"
    
    try:
        # Upgrade pip
        if use_venv:
            run([str(pip), "install", "--upgrade", "pip", "-q"])
        else:
            run([python, "-m", "pip", "install", "--upgrade", "pip", "-q"])
        
        # Install requirements
        if use_venv:
            cmd = [str(pip), "install", "-r", str(REQUIREMENTS)]
        else:
            cmd = [python, "-m", "pip", "install", "-r", str(REQUIREMENTS), "--user"]
        
        result = run(cmd, check=False)
        if result.returncode != 0 and not use_venv:
            # Tenta com --break-system-packages
            cmd.append("--break-system-packages")
            result = run(cmd, check=False)
        
        if result.returncode == 0:
            ok("Dependências Python instaladas com sucesso")
            return True
        else:
            erro("Falha ao instalar dependências Python")
            if not use_venv:
                info("Dica: crie um venv com 'python3 -m venv .venv' e rode novamente")
            return False
    except Exception as e:
        erro(f"Erro: {e}")
        return False

def install_system_deps(auto: bool = False) -> bool:
    family, distro = detect_distro()
    titulo(f"Instalando dependências de sistema (detectado: {distro}/{family})")
    
    if family == "unknown":
        aviso("Distro não reconhecida. Instale manualmente:")
        for tool, pkg in SYSTEM_PACKAGES.get("apt", {}).items():
            print(f"  {tool}: {pkg}")
        return False
    
    if family == "brew":
        if not which("brew"):
            erro("Homebrew não encontrado. Instale em https://brew.sh")
            return False
        info("Usando Homebrew...")
        packages = SYSTEM_PACKAGES["brew"]
    else:
        packages = SYSTEM_PACKAGES[family]
    
    # Descobre o que instalar
    to_install = []
    for tool, pkg in packages.items():
        if not which(tool):
            to_install.append(pkg)
    
    if not to_install:
        ok("Todas as ferramentas de sistema já estão instaladas")
        return True
    
    info(f"Pacotes a instalar: {' '.join(to_install)}")
    
    if not auto:
        try:
            resp = input("Continuar? [S/n]: ").strip().lower()
            if resp in ('n', 'no', 'não'):
                info("Pulando instalação de sistema")
                return False
        except EOFError:
            pass
    
    try:
        if family == "apt":
            run(["apt", "update", "-qq"], sudo=True)
            run(["apt", "install", "-y", "--no-install-recommends"] + to_install, sudo=True)
        elif family == "dnf":
            run(["dnf", "install", "-y"] + to_install, sudo=True)
        elif family == "pacman":
            run(["pacman", "-S", "--needed", "--noconfirm"] + to_install, sudo=True)
        elif family == "brew":
            run(["brew", "install"] + to_install)
        
        ok("Dependências de sistema instaladas")
        return True
    except subprocess.CalledProcessError as e:
        erro(f"Falha na instalação: {e}")
        return False

def create_venv() -> bool:
    venv_dir = PROJECT_DIR / ".venv"
    if venv_dir.exists():
        ok("Venv já existe em .venv")
        return True
    
    titulo("Criando ambiente virtual (.venv)")
    try:
        venv.create(venv_dir, with_pip=True)
        # Upgrade pip no venv
        pip = venv_dir / "bin" / "pip"
        run([str(pip), "install", "--upgrade", "pip", "-q"])
        ok("Venv criado com sucesso")
        return True
    except Exception as e:
        erro(f"Falha ao criar venv: {e}")
        return False

def install_cli(target: str = "user") -> bool:
    """Instala o wrapper CLI globalmente."""
    dest_dir = USER_BIN if target == "user" else SYSTEM_BIN
    sudo = target == "system"
    
    titulo(f"Instalando comando '{WRAPPER_NAME}' em {dest_dir}")
    
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Lê o wrapper source
        wrapper_code = WRAPPER_SOURCE.read_text()
        
        # Substitui o INSTALL_DIR pelo path real
        wrapper_code = wrapper_code.replace(
            'INSTALL_DIR = "__INSTALL_DIR__"',
            f'INSTALL_DIR = "{PROJECT_DIR}"'
        )
        
        dest_path = dest_dir / WRAPPER_NAME
        dest_path.write_text(wrapper_code)
        dest_path.chmod(0o755)
        
        ok(f"Wrapper instalado em: {dest_path}")
        
        # Verifica PATH
        if target == "user":
            check_and_warn_path(USER_BIN)
        
        return True
    except Exception as e:
        erro(f"Falha ao instalar wrapper: {e}")
        return False

def check_and_warn_path(bin_dir: Path):
    path_dirs = os.environ.get("PATH", "").split(":")
    if str(bin_dir) not in path_dirs:
        aviso(f"{bin_dir} NÃO está no seu PATH")
        shell_rc = detect_shell_rc()
        info(f"Adicione ao seu {shell_rc}:")
        print(f'    export PATH="$PATH:{bin_dir}"')
        print()
        info("Ou execute agora:")
        print(f'    export PATH="$PATH:{bin_dir}"')
    else:
        ok(f"{bin_dir} já está no PATH")

def detect_shell_rc() -> str:
    shell = os.environ.get("SHELL", "").split("/")[-1]
    if "zsh" in shell:
        return "~/.zshrc"
    if "fish" in shell:
        return "~/.config/fish/config.fish"
    return "~/.bashrc"

# ─── Desinstalação ──────────────────────────────────────────────
def uninstall() -> bool:
    titulo("Desinstalando Tree Content Generator")
    removed = False
    
    for path in [USER_BIN / WRAPPER_NAME, SYSTEM_BIN / WRAPPER_NAME]:
        if path.exists():
            try:
                if path.parent == SYSTEM_BIN:
                    run(["rm", "-f", str(path)], sudo=True)
                else:
                    path.unlink()
                ok(f"Removido: {path}")
                removed = True
            except Exception as e:
                erro(f"Falha ao remover {path}: {e}")
    
    if not removed:
        aviso("Nenhuma instalação encontrada")
    else:
        ok("Desinstalação concluída")
    return removed

# ─── Verificação completa ───────────────────────────────────────
def full_check() -> Dict:
    titulo("Verificação completa do ambiente")
    check_sources()
    check_command_installed()
    check_python_deps()
    check_system_deps()
    
    # Teste rápido do comando
    if which(WRAPPER_NAME):
        info("Testando comando...")
        result = run([WRAPPER_NAME, "--version"], check=False, capture=True)
        if result.returncode == 0:
            ok(f"Comando responde: {result.stdout.strip()}")
        else:
            aviso("Comando instalado mas falhou ao executar")
    
    return {}

# ─── Main ───────────────────────────────────────────────────────
def print_banner():
    print(f"{Colors.BO}{Colors.IN}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     Tree Content Generator — Instalador Universal            ║")
    print("║     Um comando para instalar tudo e usar de qualquer pasta   ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}")

def print_usage():
    print("""
Uso: python3 install.py [opção]

Opções:
  (sem args)     Instalação interativa guiada
  --auto         Totalmente automático (sem perguntas, usa defaults)
  --user         Instala comando em ~/.local/bin (padrão)
  --system       Instala comando em /usr/local/bin (precisa sudo)
  --uninstall    Remove o comando instalado
  --check        Só verifica o estado atual (não instala nada)
  --help         Mostra esta ajuda

Exemplos:
  python3 install.py              # Interativo, escolhe tudo
  python3 install.py --auto       # Tudo automático, sem perguntas
  python3 install.py --system     # Instala globalmente (sudo)
  python3 install.py --check      # Verifica se está tudo ok
""")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--auto", action="store_true")
    parser.add_argument("--user", action="store_true")
    parser.add_argument("--system", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--help", action="store_true")
    parser.add_argument("--no-venv", action="store_true")
    parser.add_argument("--no-system-deps", action="store_true")
    args = parser.parse_args()
    
    if args.help:
        print_banner()
        print_usage()
        return 0
    
    print_banner()
    
    # Verifica fontes primeiro
    if not check_sources():
        return 1
    
    # Uninstall
    if args.uninstall:
        uninstall()
        return 0
    
    # Check only
    if args.check:
        full_check()
        return 0
    
    # Determina target de instalação do CLI
    cli_target = "system" if args.system else "user"
    
    # Modo auto = não pergunta nada
    auto = args.auto
    
    print(f"{Colors.IN}Diretório do projeto: {PROJECT_DIR}{Colors.END}")
    print(f"{Colors.IN}Modo CLI: {cli_target} ({'sudo' if cli_target == 'system' else 'usuário'}){Colors.END}")
    print(f"{Colors.IN}Modo automático: {'sim' if auto else 'não'}{Colors.END}")
    print()
    
    # Confirmação inicial (só se não auto)
    if not auto:
        try:
            resp = input("Continuar com a instalação? [S/n]: ").strip().lower()
            if resp in ('n', 'no', 'não'):
                info("Cancelado pelo usuário")
                return 0
        except EOFError:
            pass
    
    success = True
    steps = []
    
    # 1. Venv (opcional mas recomendado)
    if not args.no_venv:
        steps.append(("Criar/usar venv", lambda: create_venv()))
    
    # 2. Dependências Python
    steps.append(("Dependências Python", lambda: install_python_deps(auto)))
    
    # 3. Dependências de sistema
    if not args.no_system_deps:
        steps.append(("Dependências de sistema", lambda: install_system_deps(auto)))
    
    # 4. CLI wrapper
    steps.append((f"Comando '{WRAPPER_NAME}'", lambda: install_cli(cli_target)))
    
    # Executa passos
    for name, func in steps:
        try:
            if not func():
                aviso(f"Etapa '{name}' falhou ou foi pulada")
                success = False
        except KeyboardInterrupt:
            print()
            erro("Interrompido pelo usuário")
            return 130
        except Exception as e:
            erro(f"Erro em '{name}': {e}")
            success = False
    
    print()
    if success:
        titulo("✅ Instalação concluída com sucesso!")
        print(f"""
{Colors.BO}Próximos passos:{Colors.END}

  1. {Colors.IN}Reinicie o terminal{Colors.END} (ou rode: {Colors.BO}source ~/.bashrc{Colors.END})

  2. Teste o comando de qualquer pasta:
     {Colors.BO}tree-content-generator{Colors.END}              # Modo interativo
     {Colors.BO}tree-content-generator --tree-only{Colors.END}  # Apenas estrutura
     {Colors.BO}tree-content-generator -o saida.md{Colors.END}   # Define saída
     {Colors.BO}tree-content-generator --help{Colors.END}        # Ver todas as opções

  3. O comando usa {Colors.BO}automaticamente o diretório atual{Colors.END} como entrada.
""")
    else:
        titulo("⚠️  Instalação concluída com avisos")
        print("Algumas etapas falharam. Verifique as mensagens acima.")
        print("O comando básico pode funcionar, mas formatos extras podem não estar disponíveis.")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())