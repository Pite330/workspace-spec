# Workspace Spec（多设备通用工作区与 Agent 落盘规范）

一套面向**人类开发者与 AI Agent** 的极简工作区组织规范（中文为主），用于在多台设备（Mac mini、MacBook、Linux 工作站等）之间保持一致的目录结构、生命周期管理与 Agent 行为约束，彻底解决“文件越用越乱、Agent 到处乱放临时脚本”的问题。

本规范融合了 **PARA 生命周期管理**、**Developer Workspace 分层实践** 与 **`AGENTS.md` 开放标准**。

## 目录结构（根目录仅限 8 个分类）

```text
<WORKSPACE_ROOT>/
├── AGENTS.md                 # 面向 Agent 的核心规范（软链或同步自本仓库 spec/AGENTS.md）
├── AGENTS.local.md           # 可选：本机专属补充（如外接盘路径、设备角色，不提交公共仓库）
├── projects/                 # 持续维护的代码、研究与长期工程（扁平化，一项目一目录）
├── learning/                 # 课程、笔记、作业与专题学习
├── life/                     # 生活管理、个人记录与兴趣资料
├── tools/                    # 可复用的个人工具、脚本与运行时环境
├── experiments/              # 短期实验、POC 与原型验证（成熟后迁入 projects/ 或 tools/）
├── data/                     # 跨项目共享的数据集、模型权重与缓存
├── archive/                  # 归档目录（archive/<原分类>/<名称>-archived-YYYYMMDD.tar.xz）
└── scratch/                  # 临时草稿与一次性任务（按 YYYY-MM-DD-<任务> 组织，定期自动清理）
```

## 核心设计原则

1. **根目录严格封顶**：根目录只保留上述 8 个分类目录及规范/工作区配置文件，禁止在根目录直接散落文件或新增第 9 个分类。
2. **公私分离，多设备通用**：
   - 本仓库只维护**通用规则、面向 Agent 的落盘约束、初始化与清理脚本**，不含任何设备名、内网拓扑、SSH 配置、用户名或私人路径。
   - 各设备通过 `WORKSPACE_ROOT`（例如外接盘 `/Volumes/2T/workspace` 或本机 `~/workspace`）和可选的 `AGENTS.local.md` 做本地化适配。
3. **Agent 强约束（落盘决策树 + Never List）**：
   - `spec/AGENTS.md` 明确规定每类文件的**唯一合法落点**。
   - 严禁 Agent 未经明确要求把文件写到 `~`、`~/Desktop`、`~/Downloads`、`/tmp` 或工作区根目录。
4. **生命周期自动闭环**：
   - 临时产物统一进 `scratch/YYYY-MM-DD-<任务>`，由 `tools/scratch-cleaner` 定期将超过 60 天未变动的条目移入废纸篓（目录下放 `.keep` 可豁免）。
   - 实验成熟后升级至 `projects/` 或 `tools/`；不再活跃的内容打包进 `archive/`。

## 快速上手

### 1. 在新设备上初始化工作区

```bash
git clone https://github.com/<your-username>/workspace-spec.git
cd workspace-spec

# 默认初始化到 ~/workspace（如使用外接盘可指定 --root /Volumes/2T/workspace）
./scripts/bootstrap.sh --root ~/workspace
```

### 2. 安装全局 Agent 指针（推荐）

让 Agent 无论从哪个目录启动，都能先定位并遵守工作区规范：

```bash
# 将全局指针规则写入 ~/.gemini/config/rules/workspace-pointer.md
./scripts/bootstrap.sh --root ~/workspace --install-global
```

如果你同时使用 Claude Code、Codex 或 Cursor，可在对应全局配置中引用或软链 `<WORKSPACE_ROOT>/AGENTS.md`（或 `~/.gemini/config/rules/workspace-pointer.md`）。

### 3. 启用 `scratch/` 自动清理（macOS）

```bash
# 预览超过 60 天未变动的条目（dry-run）
python3 tools/scratch-cleaner/clean_scratch.py --scratch-dir ~/workspace/scratch --days 60

# 真正执行清理（移至废纸篓）
python3 tools/scratch-cleaner/clean_scratch.py --scratch-dir ~/workspace/scratch --days 60 --apply
```

如需每周日凌晨 3 点自动运行，可基于 `tools/scratch-cleaner/local.workspace.scratch-cleaner.plist.template` 替换 `__WORKSPACE_ROOT__` 后安装到 `~/Library/LaunchAgents/`。
