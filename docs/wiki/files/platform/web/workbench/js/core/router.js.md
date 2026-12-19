# `platform/web/workbench/js/core/router.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/router.js) · 行数 73 · 类 0 · 函数/方法 8

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/router.js`
- **语言/类型**：javascript
- **行数**：73
- **模块用途**：哈希路由：#/runs/run_x?tab=timeline。支持 :param 占位。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
哈希路由：#/runs/run_x?tab=timeline。支持 :param 占位。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `defineRoute`

- **定义**：`defineRoute(pattern, view)`
- **定义位置**：`platform/web/workbench/js/core/router.js:4`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L4)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `pattern` | `动态（JS）` | — | 参数 | 是 | — |
  | `view` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'([^/]+)'`
- **作用**：define 路由（返回 `'([^/]+)'`）
- **主要调用**：`replace`、`push`、`split`、`filter`、`RegExp`


<a id="fn-1"></a>
### `parseHash`

- **定义**：`parseHash(hash)`
- **定义位置**：`platform/web/workbench/js/core/router.js:19`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L19)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `hash` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `{ path, query: new URLSearchParams(queryPart || '') }`
- **作用**：解析 Hash（返回 `{ path, query: new URLSearchParams(queryPart || `）
- **主要调用**：`String`、`replace`、`split`、`startsWith`、`URLSearchParams`


<a id="fn-2"></a>
### `resolve`

- **定义**：`resolve(hash)`
- **定义位置**：`platform/web/workbench/js/core/router.js:26`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L26)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `hash` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `null | { name: route.name, pattern: route.pattern, path, params, query, view: route.view }`
- **作用**：resolve（返回 `null`）
- **主要调用**：`parseHash`、`exec`、`forEach`、`decodeURIComponent`


<a id="fn-3"></a>
### `navigate`

- **定义**：`navigate(path, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/router.js:45`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L45)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：导航
- **主要调用**：`startsWith`、`split`、`replaceState`、`dispatchEvent`、`HashChangeEvent`


<a id="fn-4"></a>
### `startRouter`

- **定义**：`startRouter(onRoute)`
- **定义位置**：`platform/web/workbench/js/core/router.js:57`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L57)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `onRoute` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：启动 Router
- **主要调用**：`addEventListener`、`onRoute`、`resolve`


<a id="fn-5"></a>
### `routesList`

- **定义**：`routesList()`
- **定义位置**：`platform/web/workbench/js/core/router.js:62`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L62)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `routes`
- **作用**：routes List（返回 `routes`）


<a id="fn-6"></a>
### `setLeaveGuard`

- **定义**：`setLeaveGuard(fn)`
- **定义位置**：`platform/web/workbench/js/core/router.js:68`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L68)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `fn` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：set Leave Guard


<a id="fn-7"></a>
### `getLeaveGuard`

- **定义**：`getLeaveGuard()`
- **定义位置**：`platform/web/workbench/js/core/router.js:71`（[查看源码](../../../../../../../../platform/web/workbench/js/core/router.js#L71)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `leaveGuard`
- **作用**：get Leave Guard（返回 `leaveGuard`）
