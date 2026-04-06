from sqlalchemy import create_engine, Column, String, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./script_optimizer.db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class OptimizationRecord(Base):
    """优化记录表"""
    __tablename__ = "optimizations"
    
    id = Column(String, primary_key=True)
    api_key = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    input_script = Column(Text)
    style_tags = Column(JSON)
    output_result = Column(JSON)
    processing_time = Column(String)

class APIKeyUsage(Base):
    """API Key使用统计"""
    __tablename__ = "api_usage"
    
    id = Column(String, primary_key=True)
    api_key = Column(String, index=True)
    date = Column(String, index=True)  # YYYY-MM-DD
    request_count = Column(String, default="0")
    token_count = Column(String, default="0")

# 创建表
Base.metadata.create_all(bind=engine)

def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
