---
name: backup-private-npm-packages
description: >-
  备份即将停更的私有 npm scope 包（如 @bairong）：从 Git 导出对应版本源码、
  从 node_modules 打 tarball、生成 manifest 与 backup.md。
  在用户要求备份私有源包、离线包、防止 npm 源不可用时，或提到 backup/@scope、
  tarball 备份、私有包源码归档时使用。
---

# 私有 npm 包离线备份

为**任意项目**备份指定 scope 的私有包（默认 `@bairong`），产出双层备份：**源码** + **发布物 tarball**，并生成清单文档。

## 前置条件

- 项目已 `npm install`，`node_modules/{scope}/` 存在
- 能访问内部 Git（拉源码）；若不能，至少能从 `node_modules` 打 tarball
- 本机有 `git`、`tar`；Windows 上 `tar` 随系统提供

## 目标目录结构

在项目根目录创建：

```text
backup/
├── backup.md              # 人类可读说明
├── manifest.json          # 总清单（commit、sha256、路径）
├── .gitignore             # 排除 _repos/
├── @{scope}/              # 源码备份
│   ├── {pkg}-{version}/
│   │   ├── src/
│   │   └── SOURCE.meta.txt
│   └── _repos/            # 完整 git 克隆，勿提交
└── tarballs/              # 发布物 .tgz
    ├── manifest.json
    └── {scope}-{pkg}-{version}.tgz
```

## 工作流清单

复制并逐项完成：

```text
- [ ] 1. 扫描 node_modules 中 scope 下所有包（含传递依赖）
- [ ] 2. 收集 Git 地址（package.json repository 或用户提供的 backup 表）
- [ ] 3. 克隆 Git → backup/@{scope}/_repos/（可选，用于导出源码）
- [ ] 4. 按 package.json version 定位 commit，git archive 导出源码
- [ ] 5. 每个源码目录写入 SOURCE.meta.txt
- [ ] 6. 从 node_modules 打 tarball → backup/tarballs/
- [ ] 7. 生成 backup/manifest.json、backup/backup.md
- [ ] 8. 写入 backup/.gitignore（排除 _repos/）
- [ ] 9. 校验：源码含 src/；tarball sha256 与 manifest 一致
```

## Step 1：扫描已安装包

```bash
# PowerShell 示例（scope 替换为实际值，如 @bairong）
Get-ChildItem node_modules/@bairong -Directory | ForEach-Object {
  $j = Get-Content (Join-Path $_.FullName package.json) -Raw | ConvertFrom-Json
  [PSCustomObject]@{ name=$j.name; version=$j.version; dir=$_.Name }
}
```

**必须包含**：`package.json` 未声明但存在于 `node_modules` 的传递依赖。

## Step 2：Git 仓库映射

优先级：

1. 包内 `package.json` → `repository.url` + `repository.directory`（monorepo 子路径）
2. 用户提供的表格（如 `backup/backup.md` 草稿）
3. 公司内常见路径：`http://git.100credit.cn/fe/public/bdx/{repo}.git`

| 类型 | 处理 |
|------|------|
| 独立仓库 | 直接克隆，在根 `package.json` 按 version 找 commit |
| monorepo（如 timo） | 克隆一次；在 `packages/{name}/package.json` 按 version 找 commit；导出子目录 |
| 分支包（如 Recharts） | `git checkout {branch}` 后再找 commit |

**定位 commit**（在仓库目录执行）：

```bash
git log --all --format=%H -- path/to/package.json
# 对每个 commit: git show {commit}:path/to/package.json | grep '"version"'
```

## Step 3：导出源码

```bash
git archive --format=zip -o /tmp/pkg.zip {commit} {monorepoSubPath}
# 解压到 backup/@{scope}/{pkgName}-{version}/
# monorepo 需把 packages/xxx 内容上移为目录根
```

每个导出目录写入 `SOURCE.meta.txt`：

```text
package: {folderName}
version: {version}
commit: {fullSha}
repo: {gitUrl}
monorepoPath: {optional}
exportedAt: {ISO8601}
```

## Step 4：打 tarball

**不要直接用 `npm pack`**：部分包 `prepare` 钩子（如 `tsdx build`）会失败。

使用 skill 自带脚本（可复制到目标项目 `script/` 或直接调用）：

```bash
node scripts/backup-private-pack.js --scope @bairong --out backup/tarballs
```

脚本按 `package.json` 的 `files` 字段从 `node_modules` 打包，输出 sha256 到 `backup/tarballs/manifest.json`。

## Step 5：生成清单

`backup/manifest.json` 每个包一条记录，字段：

- `name`, `version`
- `sourceDir`, `tarball`, `sha256`
- `git`, `commit`, `monorepoPath`（如有）
- `directDependency`（是否在根 package.json）
- `usage`（在本项目的 import 位置，grep `@bairong/` 汇总）

`backup/backup.md` 包含：目录结构、包表格、维护命令、恢复方式、注意事项。

## Step 6：backup/.gitignore

```gitignore
@{scope}/_repos/
tarballs/.staging-*
```

## 恢复方式（写入 backup.md）

**方式 A — tarball（最快）**

```json
"@bairong/bdx-ui": "file:backup/tarballs/bairong-bdx-ui-3.10.9.tgz"
```

**方式 B — 源码（需先 build）**

```json
"@bairong/bdx-ui": "file:backup/@bairong/bdx-ui-3.10.9"
```

源码使用前在该目录 `npm install && npm run build` 生成 `es/lib`。

## 常见问题

| 问题 | 处理 |
|------|------|
| 源码 `name` 为 `@koi-design/*`，npm 为 `@bairong/*` | 记录于 manifest；改 file: 引用前统一 `package.json` name |
| timo 子包 build:less 引用 monorepo 脚本 | 从 `_repos/timo/scripts/` 拷贝或改 build 脚本路径 |
| `dp_da/...` Git 无权限 | 改用 `fe/public/...` 镜像路径 |
| 仅 tarball、无 Git | 跳过 Step 3–5 源码部分，仍完成 tarball + manifest |

## 脚本

| 脚本 | 用途 |
|------|------|
| [scripts/backup-private-pack.js](scripts/backup-private-pack.js) | 从 node_modules 打 tarball |
| [scripts/backup-private-source.js](scripts/backup-private-source.js) | 按配置从 Git 导出源码 |

首次在新项目使用时：**将 `scripts/` 复制到项目 `script/`**，或带 `--project {root}` 调用。

## 参考

- 百融 @bairong 仓库路径与 monorepo 说明见 [reference-bairong.md](reference-bairong.md)
- 完整示例见 data-service-web 项目的 `backup/` 目录
