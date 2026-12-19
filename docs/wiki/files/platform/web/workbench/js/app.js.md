# `platform/web/workbench/js/app.js`

[← Wiki 首页](../../../../../README.md) · [文件索引](../../../../../files-index.md) · [源码](../../../../../../../platform/web/workbench/js/app.js) · 行数 541 · 类 0 · 函数/方法 19

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/app.js`
- **语言/类型**：javascript
- **行数**：541
- **模块用途**：Model Cafe · Workbench 外壳：导航、顶栏、路由分发、全局命令与快捷键。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
Model Cafe · Workbench 外壳：导航、顶栏、路由分发、全局命令与快捷键。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `applyTheme`

- **定义**：`applyTheme(theme)`
- **定义位置**：`platform/web/workbench/js/app.js:80`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L80)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `theme` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 主题
- **主要调用**：`setItem`、`getElementById`、`String`、`icon`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 主题
```
</details>


<a id="fn-1"></a>
### `toggleTheme`

- **定义**：`toggleTheme()`
- **定义位置**：`platform/web/workbench/js/app.js:93`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L93)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换 Theme
- **主要调用**：`applyTheme`、`toast`


<a id="fn-2"></a>
### `renderRail`

- **定义**：`renderRail()`
- **定义位置**：`platform/web/workbench/js/app.js:99`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L99)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 侧栏
- **主要调用**：`String`、`map`、`comboLabel`、`icon`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 侧栏
```
</details>


<a id="fn-3"></a>
### `renderRailFoot`

- **定义**：`renderRailFoot()`
- **定义位置**：`platform/web/workbench/js/app.js:114`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L114)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：渲染 Rail Foot
- **主要调用**：`harnessList`、`String`、`map`


<a id="fn-4"></a>
### `updateNav`

- **定义**：`updateNav()`
- **定义位置**：`platform/web/workbench/js/app.js:130`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L130)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Nav
- **主要调用**：`querySelectorAll`、`toggle`、`setAttribute`、`removeAttribute`


<a id="fn-5"></a>
### `updateBadges`

- **定义**：`updateBadges()`
- **定义位置**：`platform/web/workbench/js/app.js:140`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L140)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Badges
- **主要调用**：`querySelectorAll`、`String`、`toggle`


<a id="fn-6"></a>
### `updateLivePill`

- **定义**：`updateLivePill()`
- **定义位置**：`platform/web/workbench/js/app.js:149`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L149)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：更新 Live Pill


<a id="fn-7"></a>
### `runCleanups`

- **定义**：`runCleanups()`
- **定义位置**：`platform/web/workbench/js/app.js:156`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L156)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 路由
- **主要调用**：`abort`、`splice`、`fn`、`error`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 路由
```
</details>


<a id="fn-8"></a>
### `handleRoute`

- **定义**：`async handleRoute(match)`
- **定义位置**：`platform/web/workbench/js/app.js:172`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L172)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `match` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：处理 路由
- **主要调用**：`route`


<a id="fn-9"></a>
### `route`

- **定义**：`async route(match)`
- **定义位置**：`platform/web/workbench/js/app.js:190`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L190)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `match` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：路由
- **主要调用**：`getLeaveGuard`、`guard`、`toString`、`replaceState`、`split`、`resolve`、`String`、`runCleanups`、`toast`、`navigate`、`AbortController`、`push`


<a id="fn-10"></a>
### `refreshBoot`

- **定义**：`async refreshBoot()`
- **定义位置**：`platform/web/workbench/js/app.js:254`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L254)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `data`
- **作用**：---------------------------------------------------------------- 数据
- **主要调用**：`get`、`setState`、`renderRailFoot`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 数据
```
</details>


<a id="fn-11"></a>
### `refreshAll`

- **定义**：`async refreshAll()`
- **定义位置**：`platform/web/workbench/js/app.js:264`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L264)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：刷新 All
- **主要调用**：`getLeaveGuard`、`guard`、`error`、`toast`、`allSettled`、`refreshBoot`、`refreshDetect`、`refreshCounts`、`find`、`renderRailFoot`、`handleRoute`


<a id="fn-12"></a>
### `registerGlobalCommands`

- **定义**：`registerGlobalCommands()`
- **定义位置**：`platform/web/workbench/js/app.js:287`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L287)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `cmds`
- **作用**：---------------------------------------------------------------- 命令与快捷键
- **主要调用**：`registerCommands`、`push`、`comboLabel`、`navigate`、`encodeURIComponent`、`setIntent`、`async`、`launchHarness`、`toast`、`refreshDetect`、`renderRailFoot`、`toggleDock`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 命令与快捷键
```
</details>


<a id="fn-13"></a>
### `openKeysHelp`

- **定义**：`openKeysHelp()`
- **定义位置**：`platform/web/workbench/js/app.js:403`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L403)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：打开 Keys Help
- **主要调用**：`Map`、`listBindings`、`has`、`set`、`get`、`push`、`createElement`、`String`、`map`、`comboLabel`、`split`、`registerOverlay`


<a id="fn-14"></a>
### `toggleRail`

- **定义**：`toggleRail()`
- **定义位置**：`platform/web/workbench/js/app.js:433`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L433)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换 Rail
- **主要调用**：`toggle`、`setItem`


<a id="fn-15"></a>
### `toggleDock`

- **定义**：`toggleDock(force)`
- **定义位置**：`platform/web/workbench/js/app.js:443`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L443)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `force` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：切换 Dock
- **主要调用**：`getElementById`、`toggle`、`open`、`close`、`focus`


<a id="fn-16"></a>
### `registerGlobalKeys`

- **定义**：`registerGlobalKeys()`
- **定义位置**：`platform/web/workbench/js/app.js:454`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L454)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：register Global Keys
- **主要调用**：`bindKey`、`openPalette`、`toggleDock`、`toggleTheme`、`refreshAll`、`openKeysHelp`、`toggleRail`、`navigate`


<a id="fn-17"></a>
### `bindTopbar`

- **定义**：`bindTopbar()`
- **定义位置**：`platform/web/workbench/js/app.js:469`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L469)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：绑定 Topbar
- **主要调用**：`getElementById`、`String`、`icon`、`addEventListener`、`openPalette`、`navigate`、`toggleTheme`、`openKeysHelp`、`refreshAll`、`toggleDock`、`toggleRail`、`acts`


<a id="fn-18"></a>
### `init`

- **定义**：`async init()`
- **定义位置**：`platform/web/workbench/js/app.js:496`（[查看源码](../../../../../../../platform/web/workbench/js/app.js#L496)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：---------------------------------------------------------------- 启动
- **主要调用**：`getItem`、`applyTheme`、`toggle`、`renderRail`、`renderRailFoot`、`bindTopbar`、`startKeys`、`registerGlobalCommands`、`registerGlobalKeys`、`mountAssistant`、`updateBadges`、`updateLivePill`

<details><summary>docstring / 说明原文</summary>

```text
---------------------------------------------------------------- 启动
```
</details>
