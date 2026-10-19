# AGENTS.md 编写指南

生成 AGENTS.md 的采集清单、章节粒度与前端增强项。SKILL.md 的 Step 1/2/3 按需加载本文件。

## 目录

- [一、AGENTS.md 是什么、放哪](#一agentsmd-是什么放哪)
- [二、信息采集清单（探测什么 → 得到什么结论）](#二信息采集清单探测什么--得到什么结论)
- [三、章节结构与粒度](#三章节结构与粒度)
- [四、前端项目增强清单](#四前端项目增强清单)
- [五、写作要求](#五写作要求)

---

## 一、AGENTS.md 是什么、放哪

AGENTS.md 是**面向 AI 编程工具与新人开发者**的项目上下文文件：约定放在仓库根的 `AGENTS.md`（部分工具也读 `CLAUDE.md`、`.cursor/rules`、`.agents/`）。它回答四个问题：

1. 这是什么项目、用什么技术栈？
2. 代码怎么组织、新代码放哪、怎么命名？
3. 怎么跑起来、怎么构建、怎么测？
4. 有哪些功能模块、改哪里最稳妥？

与 README 的分工：README 面向"了解与使用/跑起来"；AGENTS.md 面向"动手改代码"。两者可互相引用，避免内容重复。

---

## 二、信息采集清单（探测什么 → 得到什么结论）

| 探测目标 | 常见文件 | 得到的结论 |
|----------|----------|------------|
| 语言/框架 | `package.json`、`requirements.txt`/`pyproject.toml`、`pom.xml`/`build.gradle`、`go.mod`、`Cargo.toml`、`Gemfile` | 主语言、框架与版本 |
| 工程形态 | `pnpm-workspace.yaml`、`lerna.json`、`package.json` 的 `workspaces`、多 `package.json` | 单包 / monorepo、各子包职责 |
| 包管理器 | `pnpm-lock.yaml`、`yarn.lock`、`package-lock.json`、`poetry.lock` | 用哪个包管理器（决定安装命令） |
| 构建/启动 | `package.json` 的 `scripts`、`Makefile`、`vite.config.*`、`webpack.config.*`、`Dockerfile`、`docker-compose.yml` | 安装/启动/构建命令 |
| 编码规范 | `.eslintrc*`、`.prettierrc*`、`tsconfig.json`、`.editorconfig`、`.stylelintrc*`、`commitlint.config.*`、`.husky/` | 风格约束、提交规范、路径别名 |
| 测试 | `vitest.config.*`、`jest.config.*`、`pytest.ini`、`*_test.go`、`tests/` | 测试框架与运行方式 |
| 目录结构 | `src/`、`apps/`、`packages/`、`lib/` 实际层级 | 各目录职责与放置约定 |
| 入口与路由 | `main.ts`/`index.ts`、`router/`、`app/`、`urls.py`、`routes/` | 应用入口、页面/接口注册方式 |
| 请求与状态 | `api/`、`services/`、`request.ts`/`http.ts`、`store/`、`hooks/` | 统一请求封装、状态管理方案 |
| 组件与样式 | `components/`、UI 库依赖（element-plus/antd/…）、`theme/`、全局样式、`tailwind.config.*` | 组件库、样式方案、设计变量 |
| 环境与配置 | `.env*`、`config/`、`settings.py`、CI 配置（`.github/workflows`、`.gitlab-ci.yml`） | 环境变量、构建流水线 |

> 原则：**先看文件再下结论**。依赖清单里没有的技术不要写进技术栈；命令必须能在 `scripts`/`Makefile` 里找到。

---

## 三、章节结构与粒度

| 章节 | 写什么 | 粒度建议 |
|------|--------|----------|
| 项目概览 | 一句话定位 + 服务/包边界 | 2–4 行 |
| 技术栈 | 语言、框架、构建、包管理器、测试、UI 库及版本 | 表格，标注版本出处 |
| 目录结构约定 | 关键目录职责 + "新文件放哪" | 树状 + 每条一句 |
| 编码规范 | lint/format/命名/提交/路径别名 | 可执行条目，指向配置文件 |
| 组件库 & UI 规范 | UI 库、主题、样式方案、复用组件位置 | 前端项目必填 |
| 功能模块地图 | 主要模块 → 入口路径 → 职责 | 指向路由/目录，不展开细节 |
| 构建与运行 | 安装、本地启动、构建、预览命令 | 精确命令，来自 scripts |
| 测试 | 框架、命令、用例位置、约定 | 命令 + 目录 |
| 常见任务指引 | "新增一个页面/接口/组件"该动哪些文件 | 步骤化，最有价值 |

凡细节（如完整规范清单）**指向具体文件路径**，不要在 AGENTS.md 里复制全文。

---

## 四、前端项目增强清单

识别到 Vue / React / Angular 等前端框架时，除通用章节外补齐：

- **组件库**：`element-plus` / `ant-design-vue` / `antd` / `naive-ui` 等，是否按需引入，全局注册位置。
- **状态管理**：Pinia / Vuex / Redux / Zustand / Jotai，store 目录与模块注册方式。
- **路由**：集中式（`router/index` + `router/modules/*`）还是约定式文件路由；新增页面/菜单/权限位的接入点。
- **请求封装**：axios/fetch 实例位置、拦截器、统一错误处理与鉴权、接口文件组织（按模块还是按页面）。
- **样式方案**：scoped / CSS Modules / Tailwind / Less/Sass、BEM 约定、设计 token（间距/色板）。
- **构建工具**：Vite / Webpack / Rspack 及别名（`@` → `src`）、代理与环境变量。
- **目录约定**：页面、公共组件、hooks、utils、api、types、静态资源各自的放置位置。

---

## 五、写作要求

- **可执行**：写"新增页面请在 `src/router/modules/<模块>.ts` 注册"，而不是"注意路由配置"。
- **有出处**：技术栈、命令、约定都能指向仓库真实文件；不确定的标"待补充/需确认"。
- **简短**：只保留能指导改代码的内容；总长度控制在"能一口气读完"，长清单拆到仓库文档再引用。
- **不臆造**：不写依赖里没有的库、`scripts` 里没有的命令、目录里不存在的路径。
- **不重复**：与 README / 现有 `CLAUDE.md` 等重叠的内容改为引用，保持单一信息源。
