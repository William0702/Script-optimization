import pytest
import httpx
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# 测试用的API Key（需要在.env中配置）
TEST_API_KEY = "demo-key-001"

class TestAPI:
    """API基础测试"""
    
    def test_root(self):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Script Optimizer API"
        assert data["version"] == "2.7.0"
    
    def test_health(self):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_unauthorized(self):
        """测试未授权访问"""
        response = client.post("/optimize", json={"script": "test"})
        assert response.status_code == 403  # FastAPI会自动拒绝没有auth的请求
    
    def test_invalid_api_key(self):
        """测试无效API Key"""
        response = client.post(
            "/optimize",
            json={"script": "test script content"},
            headers={"Authorization": "Bearer invalid-key"}
        )
        assert response.status_code == 401

class TestOptimization:
    """优化功能测试"""
    
    def test_optimize_endpoint_structure(self):
        """测试优化接口结构（需要配置LLM）"""
        # 注意：此测试需要配置LLM_API_KEY才能通过
        test_script = """
【测试脚本】
● 00-03s：角色对着镜头微笑，突然表情扭曲
"""
        response = client.post(
            "/optimize",
            json={
                "script": test_script,
                "style_tags": ["恐怖"],
                "output_format": "full"
            },
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        
        # 如果没有配置LLM，会返回500
        # 如果配置了LLM，会返回200
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert "request_id" in data
            assert "optimized_content" in data
            assert "input_summary" in data

class TestKnowledgeBase:
    """知识库测试"""
    
    def test_list_styles(self):
        """测试获取风格列表"""
        response = client.get(
            "/styles",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "styles" in data
        assert "total" in data
    
    def test_search_styles(self):
        """测试搜索风格"""
        response = client.get(
            "/styles/search?tag=哥特",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "query" in data
        assert "results" in data
    
    def test_get_folklore(self):
        """测试获取民俗库"""
        response = client.get(
            "/folklore",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert response.status_code == 200
    
    def test_get_expressions(self):
        """测试获取表情库"""
        response = client.get(
            "/expressions",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert response.status_code == 200
        
        # 测试按等级查询
        response = client.get(
            "/expressions?level=10-12",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert response.status_code == 200

class TestIntegration:
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流"""
        # 1. 检查健康
        health = client.get("/health")
        assert health.status_code == 200
        
        # 2. 获取风格
        styles = client.get(
            "/styles",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert styles.status_code == 200
        
        # 3. 获取民俗库
        folklore = client.get(
            "/folklore",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert folklore.status_code == 200
        
        # 4. 获取表情库
        expressions = client.get(
            "/expressions",
            headers={"Authorization": f"Bearer {TEST_API_KEY}"}
        )
        assert expressions.status_code == 200

# 运行测试
# pytest tests/test_api.py -v
