#!/bin/bash
# setup.sh — Preparar upload do dashboard Mpox para GitHub
# Autor: Estagiario Ti
# Este script configura o ambiente local. A autenticacao no GitHub
# deve ser feita via token salvo no OpenBot Vault ou configurada manualmente.

set -e

echo "=== Setup do upload do dashboard Mpox ==="
echo ""

# Verificar se git está instalado
if ! command -v git &> /dev/null; then
    echo "❌ Git nao encontrado. Instale primeiro: sudo apt install git"
    exit 1
fi

# Pasta do dashboard
DASH_DIR="mpox-dashboard"

# Entrar na pasta ou criar se nao existir
if [ ! -d "$DASH_DIR" ]; then
    echo "📁 Criando pasta $DASH_DIR..."
    mkdir -p "$DASH_DIR"
fi

cd "$DASH_DIR" || exit

# Inicializar git se nao estiver inicializado
if [ ! -d ".git" ]; then
    echo "📦 Inicializando repositorio Git..."
    git init
    git branch -m main
fi

# Listar arquivos essenciais verificando existencia
echo ""
echo "📋 Verificando arquivos essenciais..."
for f in index.html dados.json micro.json gerar.py gerar_micro.py LEIA-ME.txt; do
    if [ -f "$f" ]; then
        echo "   ✅ $f"
    else
        echo "   ⚠️  $f (nao encontrado)"
    fi
done

echo ""
echo "=== Instrucoes de upload ==="
echo "1. Adicione seus arquivos ao repositorio local:"
echo "   git add ."
echo "   git commit -m 'Dashboard Mpox interativo com todos os recursos'"
echo ""
echo "2. Configure o remote (apenas primeira vez):"
echo "   git remote add origin https://github.com/seu-usuario/seu-repo.git"
echo ""
echo "3. Suba para o GitHub:"
echo "   git push -u origin main"
echo ""
echo "4. Ou use o GitHub CLI (se instalado):"
echo "   gh repo create pilar --public --source=. --push"
echo ""
echo "5. Acesse o dashboard apos o upload:"
echo "   https://seu-usuario.github.io/seu-repo/"
echo "   Ou: https://raw.githubusercontent.com/seu-usuario/seu-repo/main/index.html"
echo ""
echo "Dica: Para usar o token salvo no OpenBot Vault, execute:"
echo "   openbot.list_api_keys"
echo "   # Depois configure o remote manualmente com o token"