# 提交信息规范

## 格式

```
<type>(<scope>): [dayNN] <阶段> <做了什么>

<可选正文：1~3 行，写关键逻辑、学生重点看哪里、顺带改了什么>
```

### type

| type | 含义 |
|---|---|
| `feat` | 新功能 / 新接口 |
| `fix` | 修复 bug |
| `refactor` | 重构，不改变行为 |
| `docs` | 文档、讲义、注释 |
| `chore` | 配置、依赖、.gitignore 等杂项 |
| `test` | 测试 |
| `perf` | 性能优化 |
| `style` | 代码格式，不影响逻辑 |

### scope（模块，可省略）

| scope | 对应代码 |
|---|---|
| `chat` | `app/services/chat.py` |
| `auth` | `app/services/auth.py` |
| `admin` | `app/services/admin.py` |
| `realtime` | `app/services/realtime.py` |
| `models` | `app/models/` |
| `routers` | `app/routers/` |
| `schemas` | `app/schemas.py` |
| `ai-worker` | `workers/ai.py` |
| `infra` | `infrastructure/` |
| `common` | `common/` |
| `deps` | `pyproject.toml` / `uv.lock` |

一次提交跨多个模块时，scope 写主要的那个，其余写在正文里。

### [dayNN]

- `feat` / `fix` / `refactor` **必填**，两位数字，如 `[day04]`
- 其他 type 可省略

### 描述

- 用中文写清楚"做了什么"，阶段照常写（如 `阶段三`）
- 不写 `编码实现`、`上午`、`下午`

## 示例

```
feat(chat): [day04] 阶段三 轮次结算：AI 回复落库并更新会话状态

同时在 admin 中补充轮次结算后的状态查询；ai-worker 调整返回值。
```

```
feat(models): [day04] 阶段三 新增人工工单表及工单状态枚举
feat(ai-worker): [day04] 阶段二 调用 AI Service 生成回复
fix(chat): [day05] 修复消息切分时末尾空串未过滤的问题
chore: 新增仓库根 .gitignore，忽略 IDE/缓存/密钥
```

## 学生怎么用

```bash
git log --oneline --grep day04          # 看某一天的全部提交
git log --oneline --grep "(chat)"       # 看某个模块的演进
git show <commit>                        # 看某次提交的具体改动
```

## 讲师本地启用（只需一次）

```bash
git config commit.template .gitmessage   # git commit 时自动带出格式模板
git config core.hooksPath .githooks      # 启用格式校验，不合格直接拒绝
```
