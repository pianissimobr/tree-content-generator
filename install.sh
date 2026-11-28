#!/usr/bin/env bash
# ============================================================
# install.sh — Instalador do Tree Content Generator
# ============================================================
# Instala o comando 'tree-content-generator' globalmente para que
# possa ser executado de qualquer diretório.
#
# Uso:
#   ./install.sh              # Instala em ~/.local/bin (usuário)
#   ./install.sh --system     # Instala em /usr/local/bin (requer sudo)
#   ./install.sh --uninstall  # Remove a instalação
#   ./install.sh --help       # Mostra ajuda
# ============================================================

set -euo pipefail

# Cores
if [ -t 1 ]; then
    C_OK="\033[92m"; C_ER="\033[91m"; C_AV="\033[93m"
    C_IN="\033[94m"; C_BO="\033[1m"; C_END="\033[0m"
else
    C_OK=""; C_ER=""; C_AV=""; C_IN=""; C_BO=""; C_END=""
fi

ok()   { printf "${C_OK}  ✓ %s${C_END}\n" "$*"; }
erro() { printf "${C_ER}  ✗ %s${C_END}\n" "$*"; }
info() { printf "${C_IN}ℹ️  %s${C_END}\n" "$*"; }
aviso(){ printf "${C_AV}⚠️  %s${C_END}\n" "$*"; }
titulo(){ printf "\n${C_BO}== %s ==${C_END}\n" "$*"; }

# Configurações
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WRAPPER_NAME="tree-content-generator"
WRAPPER_SOURCE="$SCRIPT_DIR/tree_content_generator"
MAIN_SCRIPT="$SCRIPT_DIR/geradordepastasearquivos.py"
REQUIREMENTS="$SCRIPT_DIR/requirements.txt"

# Destinos de instalação
USER_BIN="$HOME/.local/bin"
SYSTEM_BIN="/usr/local/bin"

MODO="user"
FAZER_UNINSTALL=0
APENAS_VERIFICAR=0

# Parse de argumentos
for arg in "$@"; do
    case "$arg" in
        --system)
            MODO="system" ;;
        --user)
            MODO="user" ;;
        --uninstall)
            FAZER_UNINSTALL=1 ;;
        --verify|--check)
            APENAS_VERIFICAR=1 ;;
        -h|--help)
            sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *)
            erro "Argumento desconhecido: $arg"
            echo "Use --help para ver opções." >&2
            exit 1 ;;
    esac
done

# Define destino baseado no modo
if [ "$MODO" = "system" ]; then
    DEST_DIR="$SYSTEM_BIN"
    SUDO="sudo"
else
    DEST_DIR="$USER_BIN"
    SUDO=""
fi

DEST_PATH="$DEST_DIR/$WRAPPER_NAME"

# Verifica se os arquivos fonte existem
verificar_fontes() {
    if [ ! -f "$WRAPPER_SOURCE" ]; then
        erro "Wrapper não encontrado: $WRAPPER_SOURCE"
        return 1
    fi
    if [ ! -f "$MAIN_SCRIPT" ]; then
        erro "Script principal não encontrado: $MAIN_SCRIPT"
        return 1
    fi
    return 0
}

# Verifica se já está instalado
verificar_instalado() {
    if command -v "$WRAPPER_NAME" >/dev/null 2>&1; then
        local installed_path
        installed_path=$(command -v "$WRAPPER_NAME")
        ok "Comando '$WRAPPER_NAME' encontrado em: $installed_path"
        return 0
    else
        aviso "Comando '$WRAPPER_NAME' NÃO está no PATH"
        return 1
    fi
}

# Instala dependências Python
instalar_dependencias_python() {
    titulo "Instalando dependências Python"
    
    if [ -f "$REQUIREMENTS" ]; then
        info "Instalando via requirements.txt..."
        if [ -d "$SCRIPT_DIR/.venv" ]; then
            info "Usando venv local..."
            "$SCRIPT_DIR/.venv/bin/pip" install --upgrade pip -q
            "$SCRIPT_DIR/.venv/bin/pip" install -r "$REQUIREMENTS" -q
        else
            info "Instalando no usuário (--user)..."
            python3 -m pip install --user -r "$REQUIREMENTS" -q 2>/dev/null \
                || python3 -m pip install --user --break-system-packages -r "$REQUIREMENTS" -q
        fi
        ok "Dependências Python instaladas"
    else
        aviso "requirements.txt não encontrado, pulando dependências Python"
    fi
}

# Instala o wrapper
instalar_wrapper() {
    titulo "Instalando wrapper '$WRAPPER_NAME' em $DEST_DIR"
    
    # Cria diretório de destino se não existir
    $SUDO mkdir -p "$DEST_DIR"
    
    # Cria o script wrapper final que sabe onde está o projeto
    # Usa um shebang que aponta para o python3 do sistema
    cat > /tmp/${WRAPPER_NAME}_install << 'EOF'
#!/usr/bin/env python3
"""
Tree Content Generator - CLI Entry Point (Instalado)
Este wrapper é instalado globalmente e aponta para a instalação original.
"""

import os
import sys
import runpy
from pathlib import Path

# O diretório de instalação original é embutido no momento da instalação
INSTALL_DIR = "__INSTALL_DIR__"

# Adiciona o diretório de instalação ao path
sys.path.insert(0, INSTALL_DIR)

# Executa o módulo tree_content_generator como __main__
# Isso executa a função main() definida no arquivo
runpy.run_path(os.path.join(INSTALL_DIR, "tree_content_generator"), run_name="__main__")
EOF

    # Substitui o placeholder pelo diretório real
    sed "s|__INSTALL_DIR__|$SCRIPT_DIR|g" /tmp/${WRAPPER_NAME}_install > /tmp/${WRAPPER_NAME}_final
    
    # Instala
    $SUDO cp /tmp/${WRAPPER_NAME}_final "$DEST_PATH"
    $SUDO chmod +x "$DEST_PATH"
    
    # Limpa temporários
    rm -f /tmp/${WRAPPER_NAME}_install /tmp/${WRAPPER_NAME}_final
    
    ok "Wrapper instalado em: $DEST_PATH"
}

# Verifica se o diretório de destino está no PATH
verificar_path() {
    case ":$PATH:" in
        *":$DEST_DIR:"*)
            ok "Diretório $DEST_DIR já está no PATH"
            return 0
            ;;
        *)
            aviso "Diretório $DEST_DIR NÃO está no PATH"
            info "Adicione ao seu ~/.bashrc ou ~/.zshrc:"
            echo "    export PATH=\"\$PATH:$DEST_DIR\""
            echo ""
            info "Ou execute agora:"
            echo "    export PATH=\"\$PATH:$DEST_DIR\""
            return 1
            ;;
    esac
}

# Desinstala
desinstalar() {
    titulo "Desinstalando '$WRAPPER_NAME'"
    
    local removido=0
    
    # Tenta remover do usuário
    if [ -f "$USER_BIN/$WRAPPER_NAME" ]; then
        rm -f "$USER_BIN/$WRAPPER_NAME"
        ok "Removido de $USER_BIN"
        removido=1
    fi
    
    # Tenta remover do sistema (precisa sudo)
    if [ -f "$SYSTEM_BIN/$WRAPPER_NAME" ]; then
        if sudo rm -f "$SYSTEM_BIN/$WRAPPER_NAME"; then
            ok "Removido de $SYSTEM_BIN"
            removido=1
        else
            erro "Falha ao remover de $SYSTEM_BIN (precisa sudo)"
        fi
    fi
    
    if [ $removido -eq 0 ]; then
        aviso "Nenhuma instalação encontrada para remover"
    else
        ok "Desinstalação concluída"
    fi
}

# ============================================================
# MAIN
# ============================================================

titulo "Tree Content Generator — Instalador"

# Verifica fontes
if ! verificar_fontes; then
    erro "Arquivos fonte não encontrados. Execute a partir do diretório do projeto."
    exit 1
fi

ok "Diretório do projeto: $SCRIPT_DIR"

if [ "$APENAS_VERIFICAR" -eq 1 ]; then
    verificar_instalado
    verificar_path
    exit 0
fi

if [ "$FAZER_UNINSTALL" -eq 1 ]; then
    desinstalar
    exit 0
fi

# Instalação
info "Modo: $MODO (destino: $DEST_DIR)"

instalar_dependencias_python
instalar_wrapper

echo
verificar_instalado
verificar_path

echo
titulo "Próximos passos"
info "Agora você pode usar o comando de qualquer diretório:"
echo "    tree-content-generator"
echo ""
info "Ele usará automaticamente o diretório atual como entrada."
echo ""
info "Opções úteis:"
echo "    tree-content-generator --tree-only        # Apenas estrutura"
echo "    tree-content-generator -d /outro/caminho  # Diretório específico"
echo "    tree-content-generator -o saida.md        # Arquivo de saída customizado"
echo "    tree-content-generator --help             # Ver todas as opções"