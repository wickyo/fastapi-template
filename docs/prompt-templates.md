# Prompt Templates

这个文档用于沉淀“基于当前骨架继续开发新项目”时可直接复用的提示词。

## 场景 1：基于骨架初始化新项目

```text
基于当前 FastAPI 企业骨架，初始化一个新项目。

项目背景：
- 项目名：xxx-api
- 业务领域：xxx
- 前端项目名：xxx-admin
- 主要功能：A、B、C

请按下面要求处理：

1. 更新项目基础信息
- 修改 README 标题、项目名、profiles 中的 app_name、Docker 服务名
- 保留现有目录结构，不要重做架构

2. 新增业务模块骨架
- 按现有分层结构新增 API / schema / service / repository 基础代码
- 提供 1-2 个真实接口示例
- 需要 token 认证的接口使用 get_current_user

3. 清理残留
- 删除不再使用的占位说明
- 检查 router、文档、依赖是否同步

4. 最后做一次完整审查
- 检查是否还有无用文件和无用依赖
- 给出修改结果和残余建议
```

## 场景 2：新增一个标准业务模块

```text
基于当前项目结构，新增 xxx 业务模块。

要求：
- 按现有分层结构补齐 api / schema / service / repository
- 新增 2 个接口，一个列表接口，一个创建接口
- 创建接口使用 JSON 请求体
- 列表接口使用查询参数
- 需要登录态的接口使用 get_current_user
- 响应统一使用当前 ApiResponse 结构
- 同步更新 router 和 README 中的接口说明
- 最后做一次代码审查，检查是否有不合理的设计
```

## 场景 3：接入 Redis / Mongo 的真实业务封装

```text
基于当前骨架，为 xxx 业务新增非关系型存储封装。

要求：
- 在 stores 目录下新增语义化 store
- 不要写成通用 RedisRepository / MongoRepository
- service 通过 store 调用，不要在 API 层直接操作 Redis / Mongo
- 如有必要，同步补配置和文档说明
```

## 场景 4：新增后台任务

```text
基于当前任务骨架，新增 xxx 后台任务。

要求：
- 在 app/tasks/jobs.py 中补任务实现
- 在 app/tasks/scheduler.py 中注册 APScheduler job
- 如任务依赖数据库或第三方系统，同步更新配置说明
- 不要引入示例性质的假数据逻辑
- 最后检查 worker 运行链路是否完整
```

## 场景 5：做企业级代码审查

```text
请对当前项目做一次完整代码审查。

要求：
- 以企业 FastAPI 项目标准审查
- 优先关注架构设计、依赖边界、目录职责、认证链路、异常处理、配置设计、数据库访问层、任务调度层
- 先给出 findings，按严重程度排序
- 每条问题要带文件定位
- 如果没有阻塞问题，也请给出残余风险和后续优化建议
```

## 推荐方式

最推荐按两步继续：

1. 先新增真实业务模块
2. 再补真实任务、第三方接入和 store 封装
