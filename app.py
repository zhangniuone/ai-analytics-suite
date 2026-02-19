"""
AI Analytics Suite - All-in-One AI Business Intelligence Platform
合并了7个商业分析相关项目
"""
import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from openai import OpenAI

app = FastAPI(
    title="AI Analytics Suite",
    description="All-in-one AI analytics - Brand Monitoring, Competitor Analysis, Market Research, Trends & More"
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", os.getenv("DEEPSEEK_API_KEY")))

# ============ 分析类型枚举 ============
class AnalysisType(str):
    BRAND_MONITOR = "brand_monitor"
    COMPETITOR = "competitor"
    MARKET_RESEARCH = "market_research"
    TREND = "trend"
    REPUTATION = "reputation"
    DATA_ANALYZE = "data_analyze"
    KEYWORD = "keyword"

# ============ 统一请求模型 ============
class AnalyticsRequest(BaseModel):
    analysis_type: str
    topic: str
    data: Optional[dict] = None
    timeframe: str = "current"
    depth: str = "standard"
    language: str = "en"

class AnalyticsResponse(BaseModel):
    analysis_type: str
    summary: str
    insights: dict
    recommendations: List[str]
    usage: dict

# ============ 品牌监控 ============
class BrandMonitorRequest(BaseModel):
    brand_name: str
    keywords: List[str]
    platforms: List[str] = ["twitter", "news", "social"]
    time_range: str = "7d"

@app.post("/api/brand/monitor")
async def monitor_brand(request: BrandMonitorRequest):
    """Monitor brand mentions and sentiment"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Monitor brand {request.brand_name} with keywords {request.keywords} on {request.platforms}"}],
        response_format={"type": "json_object"},
        max_tokens=2000
    )
    result = json.loads(response.choices[0].message.content)
    return {"brand": request.brand_name, **result}

# ============ 竞品分析 ============
class CompetitorRequest(BaseModel):
    company_name: str
    industry: str
    competitors: List[str]
    focus_areas: List[str] = ["products", "pricing", "marketing"]

@app.post("/api/competitor/analyze")
async def analyze_competitor(request: CompetitorRequest):
    """Comprehensive competitor analysis"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Analyze {request.company_name} vs {request.competitors} in {request.industry}"}],
        response_format={"type": "json_object"},
        max_tokens=2500
    )
    return {"analysis": json.loads(response.choices[0].message.content)}

# ============ 市场研究 ============
class MarketResearchRequest(BaseModel):
    industry: str
    target_market: str
    product: str
    scope: str = "overview"

@app.post("/api/market/research")
async def market_research(request: MarketResearchRequest):
    """Deep market research and analysis"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Research market for {request.product} in {request.target_market}"}],
        response_format={"type": "json_object"},
        max_tokens=2500
    )
    return json.loads(response.choices[0].message.content)

# ============ 趋势分析 ============
class TrendRequest(BaseModel):
    domain: str
    data_points: List[dict]
    timeframe: str = "12m"
    forecast: bool = True

@app.post("/api/trend/analyze")
async def analyze_trend(request: TrendRequest):
    """Analyze trends and make predictions"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Analyze trends in {request.domain} over {request.timeframe}"}],
        response_format={"type": "json_object"},
        max_tokens=2000
    )
    return json.loads(response.choices[0].message.content)

# ============ 声誉分析 ============
class ReputationRequest(BaseModel):
    entity: str  # brand, person, product
    sources: List[str] = ["news", "social", "reviews"]

@app.post("/api/reputation/analyze")
async def analyze_reputation(request: ReputationRequest):
    """Analyze online reputation"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Analyze reputation of {request.entity} from {request.sources}"}],
        response_format={"type": "json_object"},
        max_tokens=2000
    )
    return {"reputation": json.loads(response.choices[0].message.content)}

# ============ 数据分析 ============
class DataAnalyzeRequest(BaseModel):
    data: dict
    analysis_goal: str
    metrics: List[str] = None

@app.post("/api/data/analyze")
async def analyze_data(request: DataAnalyzeRequest):
    """General data analysis"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Analyze this data for {request.analysis_goal}: {json.dumps(request.data)}"}],
        response_format={"type": "json_object"},
        max_tokens=2000
    )
    return json.loads(response.choices[0].message.content)

# ============ 关键词研究 ============
class KeywordRequest(BaseModel):
    topic: str
    platform: str = "google"
    intent: str = "informational"
    num_keywords: int = 20

@app.post("/api/keyword/research")
async def research_keywords(request: KeywordRequest):
    """SEO keyword research"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"Research keywords for {request.topic} on {request.platform}"}],
        response_format={"type": "json_object"},
        max_tokens=2000
    )
    return json.loads(response.choices[0].message.content)

# ============ 综合分析入口 ============
@app.post("/api/analyze", response_model=AnalyticsResponse)
async def analyze(request: AnalyticsRequest):
    """Unified analytics entry point"""
    prompts = {
        "brand_monitor": f"Monitor and analyze brand mentions",
        "competitor": f"Conduct competitive analysis",
        "market_research": f"Research market conditions",
        "trend": f"Analyze trends and patterns",
        "reputation": f"Assess reputation and sentiment",
        "data_analyze": f"Analyze the provided data",
        "keyword": f"Research keywords and SEO opportunities",
    }
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": "You are a business intelligence expert."},
                  {"role": "user", "content": f"{prompts.get(request.analysis_type, 'Analyze')}: {request.topic}"}],
        response_format={"type": "json_object"},
        max_tokens=2500
    )
    
    result = json.loads(response.choices[0].message.content)
    return AnalyticsResponse(
        analysis_type=request.analysis_type,
        summary=result.get("summary", ""),
        insights=result.get("insights", {}),
        recommendations=result.get("recommendations", []),
        usage={"tokens": response.usage.total_tokens}
    )

@app.get("/")
async def root():
    return {
        "service": "AI Analytics Suite",
        "version": "1.0.0",
        "merged_projects": 7,
        "capabilities": [
            "Brand Monitoring & Sentiment",
            "Competitor Analysis",
            "Market Research",
            "Trend Analysis & Forecasting",
            "Reputation Management",
            "Data Analysis",
            "Keyword Research (SEO)"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8001)))
