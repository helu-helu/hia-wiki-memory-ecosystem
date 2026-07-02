import sys
import io
import json
from mcp.server.fastmcp import FastMCP
from typing import Optional
from threading import Lock
from pathlib import Path

from hia_wiki_mcp.core.init_wiki import init_wiki as core_init_wiki
from hia_wiki_mcp.core.update_wiki import update_or_create_file
from hia_wiki_mcp.core.search_wiki import search_wiki as core_search_wiki
from hia_wiki_mcp.core.check_duplication import check_duplication as core_check_duplication
from hia_wiki_mcp.core.rotate_wiki import rotate_wiki as core_rotate_wiki
from hia_wiki_mcp.core.build_dashboard import build_dashboard_full
from hia_wiki_mcp.core.check_links import check_and_update_links

mcp = FastMCP("Hia Wiki Memory")
lock = Lock()

@mcp.tool()
def init_wiki(target_dir: str, author: str = "agent") -> str:
    """
    Khởi tạo cấu trúc thư mục bộ nhớ Wiki.
    
    Args:
        target_dir: Đường dẫn thư mục wiki (VD: ./wiki)
        author: Tên tác giả khởi tạo
    """
    core_init_wiki(target_dir, author)
    return f"Đã khởi tạo Wiki tại: {target_dir}"

@mcp.tool()
def update_wiki(wiki_dir: str, tier: str, filename: str, title: str, status: str, content: str, tags: str, author: str = "agent", superseded_by: str = "") -> str:
    """
    Ghi, cập nhật tài liệu mới vào Wiki. Tự động kiểm tra trùng lặp và lưu trữ dạng Vector.
    
    Args:
        wiki_dir: Đường dẫn thư mục wiki
        tier: Phân loại dữ liệu ('hot', 'warm', 'cold')
        filename: Tên file (VD: document.md)
        title: Tiêu đề tài liệu
        status: Trạng thái ('active', 'deprecated', 'superseded')
        content: Nội dung tài liệu định dạng Markdown
        tags: Các thẻ phân loại (VD: 'backend,api')
        author: Tên tác giả
        superseded_by: Nếu deprecated, file nào thay thế?
    """
    result = update_or_create_file(wiki_dir, tier, filename, title, status, content, author, tags, superseded_by)
    return json.dumps(result, ensure_ascii=False)

@mcp.tool()
def search_wiki(wiki_dir: str, query: str, top: int = 5, tags: str = "", include_cold: bool = False) -> str:
    """
    Truy vấn Semantic Search (Tìm kiếm theo ngữ nghĩa) bằng Vector DB.
    
    Args:
        wiki_dir: Đường dẫn thư mục wiki
        query: Câu lệnh tìm kiếm
        top: Số lượng kết quả trả về
        tags: Lọc theo tags (VD: 'api')
        include_cold: Có tìm trong kho lạnh (cold) không
    """
    return core_search_wiki(wiki_dir, query, top, tags, include_cold)

@mcp.tool()
def check_duplication(wiki_dir: str, content: str, threshold: float = 0.5, top_k: int = 3) -> str:
    """
    Kiểm tra xem nội dung chuẩn bị ghi có bị trùng lặp với kiến thức đã có hay không.
    
    Args:
        wiki_dir: Đường dẫn thư mục wiki
        content: Nội dung cần kiểm tra
        threshold: Ngưỡng trùng lặp (Mặc định 0.5)
        top_k: Số lượng kết quả so sánh
    """
    result = core_check_duplication(wiki_dir, content, threshold, top_k)
    return json.dumps(result, ensure_ascii=False)

@mcp.tool()
def rotate_wiki(wiki_dir: str, hot_days: int = 7, warm_days: int = 90, max_hot_files: int = 50, purge_days: int = 30, review_days: int = 60) -> str:
    """
    Bảo trì tự động: Luân chuyển Tier, Dọn rác (Garbage Collection) và Đánh dấu xem xét lại (Rewarm).
    
    Args:
        wiki_dir: Đường dẫn thư mục wiki
        hot_days: Số ngày trước khi file hot chuyển sang warm
        warm_days: Số ngày trước khi file warm chuyển sang cold
        max_hot_files: Số lượng file hot tối đa
        purge_days: Số ngày file bị deprecated trước khi bị xóa vĩnh viễn
        review_days: Số ngày file nằm ở kho lạnh trước khi được gợi ý review
    """
    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout
    try:
        core_rotate_wiki(wiki_dir, hot_days, warm_days, max_hot_files, purge_days, review_days)
    finally:
        sys.stdout = old_stdout
    return new_stdout.getvalue()

@mcp.tool()
def get_wiki_tree(wiki_dir: str) -> str:
    """
    Đọc cấu trúc cốt lõi của Wiki (đọc Master Index và toàn bộ Branches).
    Sử dụng tool này trước khi lưu hoặc tìm kiếm để hiểu bức tranh toàn cảnh của hệ thống.
    
    Args:
        wiki_dir: Đường dẫn đến thư mục Wiki (ví dụ: 'C:/projects/wiki')
    """
    with lock:
        try:
            wiki_path = Path(wiki_dir)
            index_file = wiki_path / "index.md"
            branches_dir = wiki_path / "branches"
            
            result = ["=== MASTER INDEX ==="]
            if index_file.exists():
                with open(index_file, 'r', encoding='utf-8') as f:
                    result.append(f.read())
            else:
                result.append("Chưa có Master Index.")
                
            result.append("\n=== BRANCHES ===")
            if branches_dir.exists():
                for branch in branches_dir.glob("*.md"):
                    result.append(f"\n--- {branch.name} ---")
                    with open(branch, 'r', encoding='utf-8') as f:
                        result.append(f.read())
            else:
                result.append("Chưa có nhánh nào.")
                
            return "\n".join(result)
        except Exception as e:
            return f"Lỗi đọc wiki tree: {str(e)}"

@mcp.tool()
def build_dashboard(wiki_dir: str) -> str:
    """
    Tính toán thống kê và sinh ra file HTML Dashboard siêu trực quan (dashboard.html).
    Sử dụng tool này khi User yêu cầu xem tình trạng, xem dashboard, hoặc quản lý bộ nhớ trực quan.
    
    Args:
        wiki_dir: Đường dẫn đến thư mục Wiki
    """
    with lock:
        try:
            out_file = build_dashboard_full(wiki_dir)
            return json.dumps({
                "status": "success",
                "message": f"Dashboard created successfully at {out_file}",
                "path": out_file
            }, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

@mcp.tool()
def check_links(wiki_dir: str) -> str:
    """
    Quét toàn bộ Master Index và Branches để tìm và đánh dấu ❌ các Broken Links (Link trỏ đến file đã bị xoá).
    
    Args:
        wiki_dir: Đường dẫn đến thư mục Wiki
    """
    with lock:
        try:
            check_and_update_links(wiki_dir)
            return json.dumps({
                "status": "success",
                "message": "Broken links checked and updated."
            }, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

def main():
    # Khởi chạy server qua Standard I/O để tương thích với các Client (Claude Desktop, Cursor, v.v.)
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()
