# FastAPI Enterprise Skeleton

一个适合企业项目起步的 FastAPI 骨架模板。

当前版本已经去掉所有示例业务代码，只保留基础设施层，方便后续直接基于提示词继续开发真实项目。

## 保留的基础能力

- FastAPI 应用入口
- JWT 登录、注册、当前用户获取
- MySQL / Redis / MongoDB 连接管理
- 统一响应结构
- 全局异常处理
- 日志系统
- Alembic 迁移基线
- APScheduler 任务框架骨架
- Docker / Docker Compose 基线

## 当前目录

```text
app/
  api/            HTTP 接口层
  common/         日志、异常、响应、安全
  config/         配置加载与校验
  db/             MySQL / Redis / MongoDB 连接管理
  dependencies/   FastAPI 依赖函数
  integrations/   第三方接入预留目录
  models/         ORM 模型
  repositories/   关系型数据访问
  schemas/        Pydantic 模型
  services/       业务逻辑层
  stores/         非关系型业务语义封装预留目录
  tasks/          后台任务骨架
  main.py         应用入口
alembic/
docs/
profiles/
tests/
```

## 已移除的示例内容

已经删除：

- `articles` 示例业务模块
- PLC 示例集成
- 示例任务 job
- Redis SessionStore 示例
- Mongo 审计与 PLC telemetry 示例

现在保留的是“可直接继续开发”的企业骨架，而不是“模板 + demo 业务”。

## 配置方式

仓库中保留：

- `profiles/development.example.toml`
- `profiles/production.example.toml`

实际运行时请准备真实配置文件：

- `profiles/development.toml`
- `profiles/production.toml`

配置选择规则：

1. `APP_PROFILE_FILE`
2. `APP_ENV`
3. 默认 `profiles/development.toml`

说明：

- `APP_ENV` 只负责选择 profile 文件
- `settings.environment` 由当前加载的 profile 文件名推导
- profile 文件里不再重复写 `app_env`

## 启动

开发环境：

```bash
uvicorn app.main:app --reload
```

生产环境示例：

```bash
APP_ENV=production uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Windows PowerShell：

```powershell
$env:APP_ENV="development"
uvicorn app.main:app --reload
```

```powershell
$env:APP_ENV="production"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Docker Compose

当前 `docker-compose.yml` 只保留 3 个角色：

- `api`
- `worker`
- `migrate`

默认直接连接外部或云端数据库，不再内置本地 MySQL / Redis / MongoDB 容器。

启动：

```bash
docker compose up -d
```

执行迁移：

```bash
docker compose --profile migrate run --rm migrate
```

## 认证说明

当前模板保留的是最小 JWT 主链路：

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`

需要认证的业务接口后续统一通过：

- `app.dependencies.auth.get_current_user`

来注入当前用户。

## Alembic

Alembic 用于维护 MySQL 表结构版本。

常用命令：

```bash
alembic upgrade head
alembic revision --autogenerate -m "init schema"
alembic downgrade -1
```

## APScheduler

`app/tasks/` 目前只保留任务框架骨架：

- `scheduler.py` 负责注册调度器
- `runner.py` 负责启动任务进程
- `jobs.py` 作为后续任务实现入口

模板默认不注册任何业务 job。具体项目落地时再按需添加。

## 下一步推荐

最推荐按两步继续：

1. 基于当前骨架新增业务模块
2. 再补真实任务、第三方集成和非关系型存储封装

相关提示词模板见 [prompt-templates.md](/C:/Users/17816/Desktop/trae-template/1/docs/prompt-templates.md)。
