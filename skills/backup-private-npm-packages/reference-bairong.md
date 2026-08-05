# @bairong 仓库参考（百融内部）

## Git 地址（fe/public 可访问）

| 包 | Git | 备注 |
|----|-----|------|
| bdx-pm | http://git.100credit.cn/fe/public/bdx/bdx-pm.git | 源码 name 可能为 @koi-design/bdx-pm |
| bdx-ui | http://git.100credit.cn/fe/public/bdx/bdx-ui.git | |
| bdx-util | http://git.100credit.cn/fe/public/bdx/bdx-util.git | @koi-design/bdx-util |
| bdx-transform | http://git.100credit.cn/fe/public/bdx/bdx-transform.git | |
| uxd-tools | http://git.100credit.cn/fe/public/uxd/uxd-tools.git | |
| timo-* | http://git.100credit.cn/fe/public/bdx/timo.git | monorepo |
| Recharts | http://git.100credit.cn/fe/public/bdx/wecharts.git | 分支 `recharts` |

## timo monorepo 子路径

| npm 包 | monorepoPath |
|--------|--------------|
| @bairong/timo-core | packages/core |
| @bairong/timo-antd | packages/antd |
| @bairong/timo-render-react | packages/render-react |
| @bairong/timo-transform | packages/transform |

## 构建产物

多数包发布 `dist` + `es` + `lib`，由 `tsc` + `rollup` 生成；`npm install` 拿到的是编译产物，不是 `src/`。

## data-service-web 已备份版本（2026-07-31）

见该项目 `backup/manifest.json`。
