# Script Optimizer API - 完整版
# 脚本优化服务 API - V2.7 全功能版

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import os
import json
import hashlib
import time
from datetime import datetime

from app.llm import llm_client
from app.prompts import build_messages
from app.database import get_db, OptimizationRecord
from sqlalchemy.orm import Session

app = FastAPI(
    title="Script Optimizer API",
    description="AI视频脚本优化服务 - V2.7全功能版",
    version="2.7.0"
)

security = HTTPBearer()

# ============== 数据模型 ==============

class ScriptInput(BaseModel):
    script: str = Field(..., description="原始脚本内容", min_length=10)
    style_tags: List[str] = Field(default=[], description="风格标签，如['哥特', '恐怖']")
    duration_limit: Optional[int] = Field(default=None, description="时长限制(秒)")
    output_format: Literal["full", "shot_only", "prompt_only"] = Field(default="full", description="输出格式")
    enable_keyframes: bool = Field(default=True, description="是否生成关键帧提示词")
    enable_style_lib: bool = Field(default=True, description="是否使用美术风格库")

class OptimizationResult(BaseModel):
    request_id: str
    timestamp: str
    input_summary: dict
    optimized_content: str
    processing_time_ms: int

class APIKeyAuth:
    def __init__(self):
        self.api_keys = self._load_api_keys()
    
    def _load_api_keys(self):
        keys_str = os.getenv("API_KEYS", "")
        if keys_str:
            return {k.strip(): {"tier": "standard"} for k in keys_str.split(",")}
        return {"demo-key-001": {"tier": "demo"}}
    
    def verify(self, credentials: HTTPAuthorizationCredentials):
        token = credentials.credentials
        if token not in self.api_keys:
            raise HTTPException(status_code=401, detail="Invalid API Key")
        return self.api_keys[token]

auth = APIKeyAuth()

# ============== 知识库加载 ==============

class KnowledgeBase:
    def __init__(self):
        self.styles = self._load_json("knowledge/styles.json", "styles")
        self.folklore = self._load_json("knowledge/folklore.json", "folklore_horror")
        self.expressions = self._load_json("knowledge/expressions.json", "expression_system")
    
    def _load_json(self, path: str, key: str):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get(key, {})
        except:
            return {}
    
    def match_style(self, tags: List[str]):
        matched = []
        for style_id, style in self.styles.items():
            if isinstance(style, dict) and any(tag in style.get("tags", []) for tag in tags):
                matched.append(style)
        return matched[:3]

kb = KnowledgeBase()

# ============== API端点 ==============

@app.get("/")
async def root():
    return {
        "service": "Script Optimizer API",
        "version": "2.7.0",
        "description": "AI视频脚本优化服务 - V2.7全功能版",
        "endpoints": {
            "optimize": "POST /optimize - 脚本优化",
            "styles": "GET /styles - 美术风格库",
            "folklore": "GET /folklore - 民俗怪谈库",
            "expressions": "GET /expressions - 恐怖表情库"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "knowledge_base": {
            "styles": len(kb.styles),
            "folklore_loaded": bool(kb.folklore),
            "expressions_loaded": bool(kb.expressions)
        },
        "llm_provider": os.getenv("LLM_PROVIDER", "not_configured")
    }

@app.post("/optimize", response_model=OptimizationResult)
async def optimize_script(
    input_data: ScriptInput,
    background_tasks: BackgroundTasks,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    优化视频脚本 - V2.7全功能
    
    输入原始脚本，输出完整优化结果，包含：
    - 分镜表（9列）
    - Shot级详细输出（6要素+9要素Prompt）
    - 关键帧图片生成提示词
    - 技术参数总结
    - 9大维度检查清单
    """
    # 验证API Key
    auth.verify(credentials)
    api_key = credentials.credentials
    
    # 生成请求ID
    request_id = hashlib.md5(f"{time.time()}{api_key}".encode()).hexdigest()[:16]
    
    # 记录开始时间
    start_time = time.time()
    
    try:
        # 构建消息
        messages = build_messages(input_data.script, input_data.style_tags)
        
        # 调用LLM
        optimized_content = await llm_client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=4000
        )
        
        # 计算处理时间
        processing_time = int((time.time() - start_time) * 1000)
        
        # 匹配风格
        matched_styles = []
        if input_data.enable_style_lib:
            matched_styles = kb.match_style(input_data.style_tags)
        
        # 后台保存记录
        background_tasks.add_task(
            save_optimization_record,
            db, request_id, api_key, input_data, optimized_content, processing_time
        )
        
        return OptimizationResult(
            request_id=request_id,
            timestamp=datetime.now().isoformat(),
            input_summary={
                "script_length": len(input_data.script),
                "style_tags": input_data.style_tags,
                "matched_styles": [s.get("name", "") for s in matched_styles],
                "output_format": input_data.output_format,
                "enable_keyframes": input_data.enable_keyframes
            },
            optimized_content=optimized_content,
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

async def save_optimization_record(db: Session, request_id: str, api_key: str, 
                                   input_data: ScriptInput, output: str, processing_time: int):
    """后台保存优化记录"""
    try:
        record = OptimizationRecord(
            id=request_id,
            api_key=api_key[:8] + "...",  # 脱敏存储
            input_script=input_data.script[:500],  # 存储前500字符
            style_tags=input_data.style_tags,
            output_result={"content": output[:1000]},  # 存储前1000字符
            processing_time=str(processing_time)
        )
        db.add(record)
        db.commit()
    except:
        pass

@app.get("/styles")
async def list_styles(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """获取所有美术风格"""
    auth.verify(credentials)
    return {
        "total": len(kb.styles),
        "styles": kb.styles
    }

@app.get("/styles/search")
async def search_styles(
    tag: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """按标签搜索风格"""
    auth.verify(credentials)
    matched = kb.match_style([tag])
    return {
        "query": tag,
        "count": len(matched),
        "results": matched
    }

@app.get("/folklore")
async def get_folklore(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """获取民俗怪谈知识库"""
    auth.verify(credentials)
    return kb.folklore

@app.get("/expressions")
async def get_expressions(
    level: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """获取恐怖表情库"""
    auth.verify(credentials)
    if level:
        levels = kb.expressions.get("levels", {})
        return {
            "query_level": level,
            "data": levels.get(level, {})
        }
    return kb.expressions

@app.get("/docs/markdown")
async def get_docs():
    """获取API文档（Markdown格式）"""
    return {
        "title": "Script Optimizer API 文档",
        "version": "2.7.0",
        "description": "AI视频脚本优化服务",
        "authentication": {
            "type": "Bearer Token",
            "header": "Authorization: Bearer your-api-key"
        },
        "endpoints": [
            {
                "path": "/optimize",
                "method": "POST",
                "description": "脚本优化核心接口",
                "parameters": {
                    "script": "原始脚本内容（必填）",
                    "style_tags": "风格标签列表（可选）",
                    "duration_limit": "时长限制秒数（可选）",
                    "output_format": "输出格式：full/shot_only/prompt_only（默认full）",
                    "enable_keyframes": "是否生成关键帧提示词（默认true）",
                    "enable_style_lib": "是否使用美术风格库（默认true）"
                }
            },
            {
                "path": "/styles",
                "method": "GET",
                "description": "获取所有美术风格"
            },
            {
                "path": "/folklore",
                "method": "GET",
                "description": "获取民俗怪谈知识库"
            },
            {
                "path": "/expressions",
                "method": "GET",
                "description": "获取恐怖表情库",
                "parameters": {
                    "level": "表情等级：1-3/4-6/7-9/10-12（可选）"
                }
            }
        ]
    }

# ============== 启动 ==============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
