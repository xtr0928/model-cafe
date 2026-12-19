# `platform/web/workbench/js/core/api.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/api.js) · 行数 98 · 类 1 · 函数/方法 9

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/api.js`
- **语言/类型**：javascript
- **行数**：98
- **模块用途**：API 客户端：统一错误、超时、取消与 GET 去重。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
API 客户端：统一错误、超时、取消与 GET 去重。
```
</details>

## 类与继承

<a id="cls-0"></a>
### `ApiError`

- **定义位置**：`platform/web/workbench/js/core/api.js:4`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L4)）
- **继承自**：`Error`
- **所属文件**：[`platform/web/workbench/js/core/api.js`](api.js.md)
- **作用**：JavaScript 类 `ApiError`
- **方法**：无


## 函数与方法

<a id="fn-0"></a>
### `request`

- **定义**：`async request(path, options = {})`
- **定义位置**：`platform/web/workbench/js/core/api.js:17`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L17)）
- **种类与所属**：异步函数（顶层/嵌套函数；不涉及类继承）
- **异步**：是（`async def`）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `inflight.get(key) | data ?? {} | promise`
- **作用**：request（返回 `inflight.get(key)`）
- **主要调用**：`has`、`get`、`AbortController`、`setTimeout`、`abort`、`Error`、`addEventListener`、`removeEventListener`、`stringify`、`async`、`fetch`、`ApiError`


<a id="fn-1"></a>
### `onAbort`

- **定义**：`onAbort()`
- **定义位置**：`platform/web/workbench/js/core/api.js:32`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L32)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：on Abort
- **主要调用**：`addEventListener`、`removeEventListener`


<a id="fn-2"></a>
### `promise`

- **定义**：`promise(async ()`
- **定义位置**：`platform/web/workbench/js/core/api.js:44`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L44)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `async (` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `data ?? {}`
- **作用**：promise（返回 `data ?? {}`）
- **主要调用**：`fetch`、`ApiError`、`clearTimeout`、`offSignal`、`text`、`parse`


<a id="fn-3"></a>
### `done`

- **定义**：`done()`
- **定义位置**：`platform/web/workbench/js/core/api.js:78`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L78)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：
  - 无
- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `动态/未显式 return`
- **作用**：done
- **主要调用**：`then`


<a id="fn-4"></a>
### `get`

- **定义**：`get(path, options)`
- **定义位置**：`platform/web/workbench/js/core/api.js:85`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L85)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text ? '?' + text : ''`
- **作用**：get（返回 `text ? '?' + text : ''`）
- **主要调用**：`request`、`qs`、`URLSearchParams`、`entries`、`set`、`String`、`toString`


<a id="fn-5"></a>
### `post`

- **定义**：`post(path, body, options)`
- **定义位置**：`platform/web/workbench/js/core/api.js:86`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L86)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `body` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text ? '?' + text : ''`
- **作用**：post（返回 `text ? '?' + text : ''`）
- **主要调用**：`request`、`qs`、`URLSearchParams`、`entries`、`set`、`String`、`toString`


<a id="fn-6"></a>
### `put`

- **定义**：`put(path, body, options)`
- **定义位置**：`platform/web/workbench/js/core/api.js:87`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L87)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `body` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text ? '?' + text : ''`
- **作用**：put（返回 `text ? '?' + text : ''`）
- **主要调用**：`request`、`qs`、`URLSearchParams`、`entries`、`set`、`String`、`toString`


<a id="fn-7"></a>
### `del`

- **定义**：`del(path, options)`
- **定义位置**：`platform/web/workbench/js/core/api.js:88`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L88)）
- **种类与所属**：箭头函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `path` | `动态（JS）` | — | 参数 | 是 | — |
  | `options` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text ? '?' + text : ''`
- **作用**：del（返回 `text ? '?' + text : ''`）
- **主要调用**：`qs`、`URLSearchParams`、`entries`、`set`、`String`、`toString`


<a id="fn-8"></a>
### `qs`

- **定义**：`qs(params)`
- **定义位置**：`platform/web/workbench/js/core/api.js:90`（[查看源码](../../../../../../../../platform/web/workbench/js/core/api.js#L90)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `params` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text ? '?' + text : ''`
- **作用**：qs（返回 `text ? '?' + text : ''`）
- **主要调用**：`URLSearchParams`、`entries`、`set`、`String`、`toString`
