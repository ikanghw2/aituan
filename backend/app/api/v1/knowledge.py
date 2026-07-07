import re
import requests
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, Body, Form
import os
import time
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.knowledge import KnowledgeDocument
from app.api.v1.auth import get_current_user
from app.schemas.common import ApiResponse
from app.services.ai_service import generate_document, chat_with_ai
from app.services.knowledge_service import build_knowledge_context, create_rag_prompt
from app.services.dify_knowledge_service import sync_upload_document, sync_delete_document
from typing import Optional

router = APIRouter(prefix="/knowledge", tags=["知识库"])

UPLOAD_DIR = "uploads/knowledge"


@router.get("/", response_model=ApiResponse)
def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(KnowledgeDocument).filter(KnowledgeDocument.is_active == 1)
    if category:
        query = query.filter(KnowledgeDocument.category == category)
    query = query.order_by(KnowledgeDocument.created_at.desc())

    total = query.count()
    docs = query.offset((page - 1) * page_size).limit(page_size).all()

    return ApiResponse(data={
        "items": [{
            "id": d.id,
            "title": d.title,
            "doc_type": d.doc_type,
            "summary": d.summary,
            "tags": d.tags,
            "category": d.category,
            "file_size": d.file_size,
            "created_at": d.created_at,
        } for d in docs],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    })


@router.post("/upload", response_model=ApiResponse)
def upload_document(
    file: UploadFile = File(...),
    category: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传知识库文档"""
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Save file
    file_ext = file.filename.split(".")[-1].lower() if "." in file.filename else "txt"
    file_name = f"{current_user.id}_{int(time.time())}.{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, file_name)

    content = file.file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Map file extension to document type
    ext_to_type = {
        "txt": "txt", "md": "markdown", "pdf": "pdf",
        "doc": "word", "docx": "word",
        "jpg": "image", "jpeg": "image", "png": "image",
    }
    doc_type = ext_to_type.get(file_ext, "other")

    # Extract text content based on file type
    text_content = ""
    if file_ext in ["txt", "md"]:
        text_content = content.decode("utf-8", errors="replace")
    elif file_ext == "docx":
        try:
            from docx import Document as DocxDoc
            import io
            docx_doc = DocxDoc(io.BytesIO(content))
            text_content = "\n".join(p.text for p in docx_doc.paragraphs)
        except:
            pass

    # Generate summary using AI
    summary = ""
    if text_content:
        try:
            summary = generate_document("summary", f"请为以下文档生成不超过100字的摘要：\n{text_content[:2000]}")
        except:
            pass

    doc = KnowledgeDocument(
        title=file.filename,
        doc_type=doc_type,
        content=text_content[:50000] if text_content else None,
        file_path=file_path,
        file_size=len(content),
        summary=summary[:500] if summary else None,
        tags=tags,
        category=category or "其他",
        created_by=current_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Sync to Dify Dataset
    try:
        sync_result = sync_upload_document(doc.title, text_content or "")
        if "error" not in sync_result:
            doc.dify_doc_id = str(sync_result.get("result", {}).get("document", {}).get("id", ""))
            db.commit()
    except Exception as e:
        pass  # Dify sync failure should not block local save

    return ApiResponse(data={
        "id": doc.id,
        "title": doc.title,
        "summary": doc.summary,
        "category": doc.category,
    }, message="上传成功")


@router.delete("/{doc_id}", response_model=ApiResponse)
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    # Sync delete from Dify Dataset
    if doc.dify_doc_id:
        try:
            sync_delete_document(doc.dify_doc_id)
        except:
            pass

    doc.is_active = 0
    db.commit()
    return ApiResponse(message="删除成功")


def _extract_text(html: str) -> str:
    """从 HTML 提取纯文本"""
    text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _fetch_page(url: str) -> tuple[str, str, str]:
    """获取网页，返回 (html, text, title)"""
    resp = requests.get(url, timeout=30, headers={
        "User-Agent": "Mozilla/5.0 (compatible; AI-Tuanwei-Bot/1.0)"
    })
    resp.raise_for_status()
    if resp.encoding and resp.encoding.lower() in ("iso-8859-1", "ascii"):
        resp.encoding = resp.apparent_encoding
    html = resp.text
    text = _extract_text(html)
    title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.DOTALL | re.IGNORECASE)
    title = title_match.group(1).strip() if title_match else url
    return html, text, title


def _extract_links(html: str, base_url: str) -> list[str]:
    """提取页面内同域名链接"""
    from urllib.parse import urljoin, urlparse
    base_parsed = urlparse(base_url)
    links = set()
    for m in re.finditer(r'''<a[^>]+href=["']([^"']+)["']''', html, re.IGNORECASE):
        href = m.group(1).strip()
        full_url = urljoin(base_url, href.split('#')[0])
        parsed = urlparse(full_url)
        # 只保留同域名、http(s) 的链接
        if parsed.scheme in ('http', 'https') and parsed.netloc == base_parsed.netloc:
            # 去掉 fragment，保留 query
            clean = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            if parsed.query:
                clean += f"?{parsed.query}"
            links.add(clean)
    return list(links)


def _crawl(url: str, depth: int, visited: set[str], max_pages: int) -> list[dict]:
    """递归爬取网页"""
    if depth < 1 or len(visited) >= max_pages:
        return []
    if url in visited:
        return []

    visited.add(url)
    results = []

    try:
        html, text, title = _fetch_page(url)
        if text and len(text) >= 30:
            results.append({"url": url, "title": title, "text": text[:50000]})

        # 递归爬取子层级
        if depth > 1 and len(visited) < max_pages:
            links = _extract_links(html, url)
            time.sleep(0.5)  # 礼貌延迟
            for link in links:
                if link not in visited and len(visited) < max_pages:
                    try:
                        sub_results = _crawl(link, depth - 1, visited, max_pages)
                        results.extend(sub_results)
                    except Exception:
                        continue
    except Exception:
        pass

    return results


@router.post("/web-import", response_model=ApiResponse)
def import_web_page(
    url: str = Body(..., embed=True),
    category: str = Body("其他"),
    tags: str = Body(""),
    depth: int = Body(1, ge=1, le=3),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """导入网页内容到知识库（支持多层爬取）"""
    visited: set[str] = set()
    pages = _crawl(url, depth, visited, max_pages=50)

    if not pages:
        raise HTTPException(status_code=400, detail="无法提取网页内容")

    # 合并所有页面内容
    title = pages[0]["title"]
    combined_parts = []
    for p in pages:
        header = f"=== {p['title']} ===\n来源: {p['url']}\n"
        combined_parts.append(f"{header}{p['text']}")
    combined_text = "\n\n".join(combined_parts)
    combined_text = combined_text[:100000]  # 总限制 10 万字符

    # AI 生成摘要（用首页内容）
    summary = ""
    try:
        summary = generate_document("abstract", pages[0]["text"][:2000])
    except:
        pass

    # 记录爬取信息到 tags
    crawl_info = f"网页(深度{depth}, {len(pages)}页)"
    final_tags = tags or crawl_info

    doc = KnowledgeDocument(
        title=title,
        doc_type="web",
        content=combined_text,
        summary=summary[:500] if summary else None,
        tags=final_tags,
        category=category,
        created_by=current_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Sync to Dify Dataset
    try:
        sync_result = sync_upload_document(doc.title, combined_text)
        if "error" not in sync_result:
            doc.dify_doc_id = str(sync_result.get("result", {}).get("document", {}).get("id", ""))
            db.commit()
    except:
        pass

    return ApiResponse(data={
        "id": doc.id,
        "title": doc.title,
        "summary": doc.summary,
        "category": doc.category,
        "content_length": len(combined_text),
        "pages_crawled": len(pages),
        "depth": depth,
    }, message=f"网页导入成功，爬取 {len(pages)} 页，共 {len(combined_text)} 字符")


@router.post("/search", response_model=ApiResponse)
def search_knowledge(
    query: str = Body(..., embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """搜索知识库（基于关键词匹配）"""
    docs = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.is_active == 1,
        KnowledgeDocument.content.like(f"%{query}%"),
    ).limit(10).all()

    results = []
    for doc in docs:
        # Find the relevant snippet
        content = doc.content or ""
        idx = content.find(query)
        start = max(0, idx - 100) if idx >= 0 else 0
        end = min(len(content), idx + 200) if idx >= 0 else min(200, len(content))
        snippet = content[start:end] if idx >= 0 else content[:200]

        results.append({
            "id": doc.id,
            "title": doc.title,
            "snippet": snippet,
            "category": doc.category,
        })

    return ApiResponse(data=results)
