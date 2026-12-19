# `platform/web/workbench/js/core/format.js`

[← Wiki 首页](../../../../../../README.md) · [文件索引](../../../../../../files-index.md) · [源码](../../../../../../../../platform/web/workbench/js/core/format.js) · 行数 198 · 类 0 · 函数/方法 17

> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。

## 文件概述

- **路径**：`platform/web/workbench/js/core/format.js`
- **语言/类型**：javascript
- **行数**：198
- **模块用途**：格式化与展示工具。

### 模块 docstring

<details><summary>docstring / 说明原文</summary>

```text
格式化与展示工具。
```
</details>

## 类与继承

本文件未定义类。

## 函数与方法

<a id="fn-0"></a>
### `esc`

- **定义**：`esc(value)`
- **定义位置**：`platform/web/workbench/js/core/format.js:4`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L4)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `String(value == null ? '' : value)`
- **作用**：HTML 转义，防止把动态文本注入 DOM
- **主要调用**：`String`、`replace`


<a id="fn-1"></a>
### `pretty`

- **定义**：`pretty(value, space = 2)`
- **定义位置**：`platform/web/workbench/js/core/format.js:13`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L13)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `space` | `动态（JS）` | `2` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `JSON.stringify(value, null, space) | String(value)`
- **作用**：把对象格式化成可读 JSON 文本
- **主要调用**：`stringify`、`String`


<a id="fn-2"></a>
### `shortId`

- **定义**：`shortId(id, n = 10)`
- **定义位置**：`platform/web/workbench/js/core/format.js:21`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L21)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `id` | `动态（JS）` | — | 参数 | 是 | — |
  | `n` | `动态（JS）` | `10` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `text | text.slice(0, n) + '…' + text.slice(-4)`
- **作用**：缩短 ID，便于界面展示
- **主要调用**：`String`、`slice`


<a id="fn-3"></a>
### `pad`

- **定义**：`pad(n)`
- **定义位置**：`platform/web/workbench/js/core/format.js:27`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L27)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `n` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `String(n).padStart(2, '0')`
- **作用**：pad（返回 `String(n).padStart(2, '0')`）
- **主要调用**：`String`、`padStart`


<a id="fn-4"></a>
### `fmtTime`

- **定义**：`fmtTime(value, withSeconds = true)`
- **定义位置**：`platform/web/workbench/js/core/format.js:31`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L31)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `withSeconds` | `动态（JS）` | `true` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'—' | String(value) | withSeconds ? base + ':' + pad(d.getSeconds()) : base`
- **作用**：把时间值格式化为本地可读时间
- **主要调用**：`Date`、`isNaN`、`getTime`、`String`、`getFullYear`、`pad`、`getMonth`、`getDate`、`getHours`、`getMinutes`、`getSeconds`


<a id="fn-5"></a>
### `fmtClock`

- **定义**：`fmtClock(value)`
- **定义位置**：`platform/web/workbench/js/core/format.js:39`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L39)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'—' | String(value) | pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds())`
- **作用**：fmt Clock（返回 `'—'`）
- **主要调用**：`Date`、`isNaN`、`getTime`、`String`、`pad`、`getHours`、`getMinutes`、`getSeconds`


<a id="fn-6"></a>
### `fmtRelative`

- **定义**：`fmtRelative(value)`
- **定义位置**：`platform/web/workbench/js/core/format.js:46`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L46)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'—' | String(value) | '刚刚' | Math.floor(diff) + ' 秒前' | Math.floor(diff / 60) + ' 分钟前'`
- **作用**：把时间值格式化为相对时间
- **主要调用**：`Date`、`getTime`、`isNaN`、`String`、`now`、`floor`、`fmtTime`


<a id="fn-7"></a>
### `fmtDuration`

- **定义**：`fmtDuration(ms)`
- **定义位置**：`platform/web/workbench/js/core/format.js:60`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L60)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `ms` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'—' | Math.round(n) + ' ms' | (n / 1000).toFixed(1) + ' s' | m + ' 分 ' + s + ' 秒' | Math.floor(m / 60) + ' 小时 ' + (m % 60) + ' 分'`
- **作用**：fmt Duration（返回 `'—'`）
- **主要调用**：`Number`、`round`、`toFixed`、`floor`


<a id="fn-8"></a>
### `fmtBytes`

- **定义**：`fmtBytes(n)`
- **定义位置**：`platform/web/workbench/js/core/format.js:73`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L73)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `n` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `v + ' B' | (v / 1024).toFixed(1) + ' KiB' | (v / 1048576).toFixed(1) + ' MiB' | (v / 1073741824).toFixed(2) + ' GiB'`
- **作用**：fmt Bytes（返回 `v + ' B'`）
- **主要调用**：`Number`、`toFixed`


<a id="fn-9"></a>
### `fmtNumber`

- **定义**：`fmtNumber(n)`
- **定义位置**：`platform/web/workbench/js/core/format.js:81`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L81)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `n` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `Number(n || 0).toLocaleString('zh-CN')`
- **作用**：fmt Number（返回 `Number(n || 0).toLocaleString('zh-CN')`）
- **主要调用**：`Number`、`toLocaleString`


<a id="fn-10"></a>
### `tone`

- **定义**：`tone(value)`
- **定义位置**：`platform/web/workbench/js/core/format.js:90`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L90)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `'ok' | 'bad' | 'warn' | 'info' | ''`
- **作用**：tone（返回 `'ok'`）
- **主要调用**：`String`、`toLowerCase`、`has`


<a id="fn-11"></a>
### `stateLabel`

- **定义**：`stateLabel(value)`
- **定义位置**：`platform/web/workbench/js/core/format.js:111`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L111)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `LABELS[key] || String(value || '—')`
- **作用**：状态 Label（返回 `LABELS[key] || String(value || '—')`）
- **主要调用**：`String`、`toLowerCase`


<a id="fn-12"></a>
### `badge`

- **定义**：`badge(text, cls = '')`
- **定义位置**：`platform/web/workbench/js/core/format.js:116`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L116)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |
  | `cls` | `动态（JS）` | `''` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `raw('<span class="badge ' + esc(cls) + '">' + esc(text || '—') + '</span>')`
- **作用**：生成徽章（返回 `raw('<span class="badge ' + esc(cls) + '">' + es`）
- **主要调用**：`raw`、`esc`


<a id="fn-13"></a>
### `stateBadge`

- **定义**：`stateBadge(value, opts = {})`
- **定义位置**：`platform/web/workbench/js/core/format.js:120`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L120)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `value` | `动态（JS）` | — | 参数 | 是 | — |
  | `opts` | `动态（JS）` | `{}` | 参数 | 否 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `raw(`
- **作用**：状态 生成徽章（返回 `raw(`）
- **主要调用**：`String`、`tone`、`stateLabel`、`raw`、`esc`


<a id="fn-14"></a>
### `copyText`

- **定义**：`copyText(text)`
- **定义位置**：`platform/web/workbench/js/core/format.js:131`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L131)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `navigator.clipboard.writeText(value) | Promise.resolve() | Promise.reject(err)`
- **作用**：复制 Text（返回 `navigator.clipboard.writeText(value)`）
- **主要调用**：`String`、`writeText`、`createElement`、`appendChild`、`select`、`execCommand`、`resolve`、`reject`、`remove`


<a id="fn-15"></a>
### `diffHtml`

- **定义**：`diffHtml(text)`
- **定义位置**：`platform/web/workbench/js/core/format.js:151`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L151)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `text` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `raw('<div class="diff">' + rows.join('') + '</div>')`
- **作用**：统一的 unified diff 渲染（输入是 git 风格的 diff 文本）。
- **主要调用**：`String`、`split`、`exec`、`Number`、`startsWith`、`push`、`esc`、`raw`、`join`

<details><summary>docstring / 说明原文</summary>

```text
统一的 unified diff 渲染（输入是 git 风格的 diff 文本）。
```
</details>


<a id="fn-16"></a>
### `mentionsId`

- **定义**：`mentionsId(message, id)`
- **定义位置**：`platform/web/workbench/js/core/format.js:187`（[查看源码](../../../../../../../../platform/web/workbench/js/core/format.js#L187)）
- **种类与所属**：函数（顶层/嵌套函数；不涉及类继承）
- **参数**：

  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |
  |---|---|---|---|---|---|
  | `message` | `动态（JS）` | — | 参数 | 是 | — |
  | `id` | `动态（JS）` | — | 参数 | 是 | — |

- **输出类型**：标注 `动态（JavaScript 无静态类型）`；静态推断 `false | re.test(String(message || ''))`
- **作用**：mentions Id（返回 `false`）
- **主要调用**：`String`、`get`、`clear`、`replace`、`RegExp`、`set`、`test`
