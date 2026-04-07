# 架构约定

## 目标

这套骨架的目标是提供稳定、清晰、可扩展的企业项目起步结构，而不是预置具体业务实现。

当前版本已经删除所有示例业务代码，只保留基础设施与最小认证链路。

## 分层职责

### `app/api`

负责：

- 路由注册
- 参数接收
- 调用 service
- 返回统一响应

不负责：

- 复杂业务逻辑
- 直接写 SQL
- 直接操作 Redis / Mongo 原始命令

### `app/dependencies`

放 FastAPI 依赖函数。

当前主要保留：

- `auth.py`

默认认证依赖：

- `get_current_user`

### `app/common`

放跨模块稳定复用的公共能力：

- 日志
- 异常
- 响应
- JWT
- 密码哈希
- 错误码

### `app/config`

只负责配置加载与校验。

约定：

- `get_settings()` 是统一入口
- 配置对象通过缓存复用
- 代码内统一依赖 `get_settings()`，不依赖散落的全局配置常量

### `app/db`

只负责数据库和客户端生命周期管理：

- MySQL engine / session
- Redis client
- Mongo client

不承载业务语义。

### `app/repositories`

只处理关系型数据库访问。

适合放：

- 查询
- 新增
- 更新
- ORM 相关数据访问

### `app/stores`

预留给非关系型业务语义封装。

当前模板只保留目录，不预置示例实现。后续例如：

- SessionStore
- AuditLogStore
- CacheStore

都适合放这里。

### `app/services`

放业务逻辑层，负责：

- 业务规则
- 协调 repository / store
- 事务边界

当前模板只保留：

- `AuthService`

### `app/tasks`

放后台任务框架。

当前只保留骨架：

- `scheduler.py`
- `runner.py`
- `jobs.py`

不预置任何业务 job。

## 模板内核

当前视为模板内核的能力：

- 应用启动
- 配置加载
- JWT 认证
- MySQL 异步访问
- 统一响应
- 全局异常处理
- 日志系统
- Alembic 迁移基线
- APScheduler 任务骨架

## 已去除的内容

为了让模板更适合新项目起步，已经移除：

- articles 示例业务模块
- PLC 示例集成
- 示例 job
- Redis SessionStore 示例
- Mongo 审计示例

## 后续开发建议

最推荐的方式是：

1. 先保留现有分层结构
2. 按业务域新增真实模块
3. 只有当业务规模明显膨胀时，再考虑升级为 `modules/` 目录组织

也就是说，先保证“边界正确”，再考虑“目录进一步模块化”。
