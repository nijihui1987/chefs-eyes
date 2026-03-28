"""向量 API"""
from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.security import require_admin
from app.models.user import User
from app.schemas.vector import (
    CreateCollectionRequest,
    UpsertRequest,
    UpsertResponse,
    SearchRequest,
    SearchResponse,
    DeleteRequest,
    DeleteResponse,
    CollectionsResponse,
)
from app.services.vector_service import VectorService
from app.services.embedding_service import get_embedding_service


router = APIRouter(prefix="/vector", tags=["向量数据库"])


def get_vector_service():
    """获取向量服务实例"""
    return VectorService()


@router.post("/collections", response_model=UpsertResponse)
async def create_collection(
    request: CreateCollectionRequest,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """创建集合

    Args:
        request: 创建集合请求
        _: 管理员权限验证
        service: 向量服务

    Returns:
        UpsertResponse: 操作结果
    """
    try:
        success = service.create_collection(
            collection_name=request.collection_name,
            vector_size=request.vector_size,
            distance=request.distance,
        )
        return UpsertResponse(success=success, points_count=0)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/collections/{collection_name}")
async def delete_collection(
    collection_name: str,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """删除集合

    Args:
        collection_name: 集合名称
        _: 管理员权限验证
        service: 向量服务

    Returns:
        DeleteResponse: 操作结果
    """
    try:
        success = service.delete_collection(collection_name=collection_name)
        return DeleteResponse(success=success, deleted_count=0)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/collections", response_model=CollectionsResponse)
async def list_collections(
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """获取所有集合名称

    Args:
        _: 管理员权限验证
        service: 向量服务

    Returns:
        CollectionsResponse: 集合列表
    """
    try:
        collections = service.get_collections()
        return CollectionsResponse(collections=collections)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upsert", response_model=UpsertResponse)
async def upsert_vectors(
    request: UpsertRequest,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """插入或更新向量

    Args:
        request: 插入向量请求
        _: 管理员权限验证
        service: 向量服务

    Returns:
        UpsertResponse: 操作结果
    """
    try:
        points = [
            {
                "id": p.id,
                "vector": p.vector,
                "payload": p.payload,
            }
            for p in request.points
        ]
        points_count = service.upsert(
            collection_name=request.collection_name,
            points=points,
        )
        return UpsertResponse(success=True, points_count=points_count)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/search", response_model=SearchResponse)
async def search_vectors(
    request: SearchRequest,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """搜索向量

    Args:
        request: 搜索请求（支持 query 文本或 query_vector 向量）
        _: 管理员权限验证
        service: 向量服务

    Returns:
        SearchResponse: 搜索结果
    """
    try:
        # 如果提供了 query 文本，使用 embedding_service 转为向量
        if request.query:
            embedding_service = get_embedding_service()
            query_vector = embedding_service.embed_text(request.query)
        elif request.query_vector:
            query_vector = request.query_vector
        else:
            raise HTTPException(status_code=400, detail="Either query or query_vector must be provided")

        results = service.search(
            collection_name=request.collection_name,
            query_vector=query_vector,
            limit=request.limit,
            score_threshold=request.score_threshold,
            query_filter=request.query_filter,
        )
        return SearchResponse(results=results)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("", response_model=DeleteResponse)
async def delete_vectors(
    request: DeleteRequest,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """删除向量

    Args:
        request: 删除请求（支持 point_ids 或 filter）
        _: 管理员权限验证
        service: 向量服务

    Returns:
        DeleteResponse: 操作结果
    """
    try:
        if request.point_ids is None and request.filter is None:
            raise HTTPException(status_code=400, detail="Either point_ids or filter must be provided")

        deleted_count = service.delete(
            collection_name=request.collection_name,
            point_ids=request.point_ids,
            filter=request.filter,
        )
        return DeleteResponse(success=True, deleted_count=deleted_count)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/collections/{collection_name}/count")
async def get_collection_count(
    collection_name: str,
    _: User = Depends(require_admin),
    service: VectorService = Depends(get_vector_service),
):
    """获取集合中向量的数量

    Args:
        collection_name: 集合名称
        _: 管理员权限验证
        service: 向量服务

    Returns:
        dict: 向量数量
    """
    try:
        count = service.count(collection_name=collection_name)
        return {"collection_name": collection_name, "count": count}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))