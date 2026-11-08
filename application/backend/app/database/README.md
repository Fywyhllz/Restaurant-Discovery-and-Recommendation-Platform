# 数据库接口层

- `interface.py`：业务接口，用户和餐厅 ID 是字符串，菜系 ID 是整数。
- `factory.py`：返回 PostgreSQLRepository。
- `postgres_repo.py`：映射最终表结构为前端 API 字段，每个操作独立连接和事务。
- `../db_config.py`：后端和导入脚本共用的环境变量连接配置。

正式建表脚本为根目录 `database/schema_postgresql.sql`，数据为 `data/output/`。初始化、推荐公式和验证方法见根目录 README。启动不会自动建表或写入演示数据。
