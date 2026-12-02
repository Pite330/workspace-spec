#!/usr/bin/env bash
set -euo pipefail

# 多设备工作区一键初始化脚本
# 用法:
#   ./scripts/bootstrap.sh [--root <WORKSPACE_ROOT>] [--copy] [--install-global]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

WORKSPACE_ROOT="${WORKSPACE_ROOT:-$HOME/workspace}"
LINK_MODE="symlink"
INSTALL_GLOBAL=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --root)
      WORKSPACE_ROOT="$2"
      shift 2
      ;;
    --copy)
      LINK_MODE="copy"
      shift
      ;;
    --install-global)
      INSTALL_GLOBAL=true
      shift
      ;;
    -h|--help)
      echo "用法: $0 [--root <path>] [--copy] [--install-global]"
      echo "  --root <path>     工作区根目录（默认: \$WORKSPACE_ROOT 或 ~/workspace）"
      echo "  --copy            使用复制而非软链接放置 AGENTS.md"
      echo "  --install-global  安装全局指针规则到 ~/.gemini/config/rules/workspace-pointer.md"
      exit 0
      ;;
    *)
      echo "未知参数: $1" >&2
      exit 1
      ;;
  esac
done

DIRS=(projects learning life tools experiments data archive scratch)

echo "初始化工作区根目录: ${WORKSPACE_ROOT}"
mkdir -p "${WORKSPACE_ROOT}"

for dir in "${DIRS[@]}"; do
  mkdir -p "${WORKSPACE_ROOT}/${dir}"
done

TARGET_AGENTS="${WORKSPACE_ROOT}/AGENTS.md"
SOURCE_AGENTS="${REPO_ROOT}/spec/AGENTS.md"

if [[ "${LINK_MODE}" == "symlink" ]]; then
  ln -sfn "${SOURCE_AGENTS}" "${TARGET_AGENTS}"
  echo "已软链: ${TARGET_AGENTS} -> ${SOURCE_AGENTS}"
else
  cp -f "${SOURCE_AGENTS}" "${TARGET_AGENTS}"
  echo "已复制: ${SOURCE_AGENTS} -> ${TARGET_AGENTS}"
fi

if [[ "${INSTALL_GLOBAL}" == true ]]; then
  GEMINI_RULES_DIR="${HOME}/.gemini/config/rules"
  mkdir -p "${GEMINI_RULES_DIR}"
  TARGET_GLOBAL="${GEMINI_RULES_DIR}/workspace-pointer.md"
  SOURCE_GLOBAL="${REPO_ROOT}/spec/global-rule.md"
  if [[ "${LINK_MODE}" == "symlink" ]]; then
    ln -sfn "${SOURCE_GLOBAL}" "${TARGET_GLOBAL}"
    echo "已软链全局规则: ${TARGET_GLOBAL} -> ${SOURCE_GLOBAL}"
  else
    cp -f "${SOURCE_GLOBAL}" "${TARGET_GLOBAL}"
    echo "已复制全局规则: ${SOURCE_GLOBAL} -> ${TARGET_GLOBAL}"
  fi
fi

echo "完成！工作区 8 大标准目录已就绪。"
