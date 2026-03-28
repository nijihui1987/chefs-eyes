"""向量模块 Pydantic Schema"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class VectorPoint(BaseModel):
    """向量点"""
    id: str = Field(..., description="向量 ID")
    vector: list[float] = Field(..., description="向量数据")
    payload: dict[str, Any] = Field(default_factory=dict, description="额外负载数据")


class UpsertRequest(BaseModel):
    """插入/更新向量请求"""
    collection_name: str = Field(..., description="集合名称")
    points: list[VectorPoint] = Field(..., description="向量点列表")


class SearchRequest(BaseModel):
    """向量搜索请求"""
    collection_name: str = Field(..., description="集合名称")
    query: str | None = Field(default=None, description="查询文本（将自动转为向量）")
    query_vector: list[float] | None = Field(default=None, description="查询向量")
    limit: int = Field(default=10, ge=1, le=100, description="返回数量")
    score_threshold: float | None = Field(default=None, description="分数阈值")
    query_filter: dict | None = Field(default=None, description="查询过滤器")


class DeleteRequest(BaseModel):
    """删除向量请求"""
    collection_name: str = Field(..., description="集合名称")
    point_ids: list[str] | None = Field(default=None, description="向量 ID 列表")
    filter: dict | None = Field(default=None, description="过滤器条件（空对象表示删除所有）")


class CreateCollectionRequest(BaseModel):
    """创建集合请求"""
    collection_name: str = Field(..., description="集合名称")
    vector_size: int = Field(..., ge=1, description="向量维度")
    distance: str = Field(default="COSINE", description="距离度量方式: COSINE, EUCLID, DOT")


class VectorSearchResult(BaseModel):
    """向量搜索结果"""
    id: str
    score: float
    payload: dict[str, Any]


class UpsertResponse(BaseModel):
    """插入/更新响应"""
    success: bool
    points_count: int


class SearchResponse(BaseModel):
    """搜索响应"""
    results: list[VectorSearchResult]


class DeleteResponse(BaseModel):
    """删除响应"""
    success: bool
    deleted_count: int


class CollectionInfo(BaseModel):
    """集合信息"""
    name: str
    vectors_count: int
    status: str = "green"


class CollectionsResponse(BaseModel):
    """集合列表响应"""
    collections: list[CollectionInfo]