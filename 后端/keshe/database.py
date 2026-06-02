from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool

# 1. 数据库连接 URL
# MySQL配置（推荐）
SQLALCHEMY_DATABASE_URL = "mysql+aiomysql://root:1234@localhost:3306/campus_gate"
# SQLite配置（备选）
# SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
# PostgreSQL配置（备选）
# SQLALCHEMY_DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/dbname"

# 2. 创建异步引擎（优化连接池配置）
# 检测是否为MySQL，使用不同的连接池配置
if "mysql" in SQLALCHEMY_DATABASE_URL:
    engine = create_async_engine(
        SQLALCHEMY_DATABASE_URL,
        echo=False,  # 生产环境关闭SQL日志
        future=True,
        pool_pre_ping=True,  # 连接前检查有效性
        pool_size=20,  # MySQL连接池大小
        max_overflow=40,  # MySQL最大溢出连接数
        pool_recycle=3600,  # MySQL连接回收时间（秒）
    )
else:
    # SQLite配置
    engine = create_async_engine(
        SQLALCHEMY_DATABASE_URL,
        echo=False,
        future=True,
        pool_pre_ping=True,
    )

# 3. 创建异步 SessionLocal
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# 4. 声明基类
Base = declarative_base()

# 5. 依赖注入：获取数据库会话
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# 6. 创建表
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# 7. 关闭数据库连接
async def close_db():
    await engine.dispose()
