# Script Optimizer API
# 脚本优化服务 API - V2.7 全功能版

AI视频脚本优化服务，支持分镜生成、Shot级输出、Seedance Prompt优化、关键帧提示词生成。

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/William0702/Script-optimization.git
cd script-optimizer-api
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的API Keys和LLM配置
```

### 3. Docker部署（推荐）

```bash
cd docker
docker-compose up -d
```

### 4. 裸机部署（无Docker）

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量并启动
export API_KEYS="your-key"
export LLM_API_KEY="your-openai-key"
cd app && uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. 验证服务

```bash
curl http://localhost:8000/health
```

## API文档

启动服务后访问：`http://localhost:8000/docs`

## 核心功能

- **脚本优化** (`POST /optimize`): 输入原始脚本，输出完整优化结果
- **美术风格库** (`GET /styles`): 13种暗黑卡通风格
- **民俗怪谈库** (`GET /folklore`): 中式恐怖符号与仪式
- **恐怖表情库** (`GET /expressions`): 1-12级表情等级系统

## 使用示例

```bash
# 优化脚本
curl -X POST http://localhost:8000/optimize \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "script": "你的脚本内容...",
    "style_tags": ["哥特", "恐怖"],
    "enable_keyframes": true
  }'
```

## 认证

所有API端点需要Bearer Token认证：

```
Authorization: Bearer your-api-key
```

API Keys在 `.env` 文件的 `API_KEYS` 变量中配置，多个key用逗号分隔。

## 版本信息

- 当前版本：V2.7.0
- 更新日期：2026-04-06
- 核心特性：自然语言描述9要素格式确立为唯一标准

## 许可证

MIT License
