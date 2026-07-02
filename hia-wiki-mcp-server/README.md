<div align="center">

# 🧠 Hia Wiki MCP Server
**Standardizing AI Memory for Multi-Agent Systems**

[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-blue.svg)](#)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue)](#)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](#)

</div>

**Hia Wiki MCP Server** là dịch vụ quản lý bộ nhớ độc lập sử dụng giao thức **Model Context Protocol (MCP)**. Hệ thống này giúp mọi nền tảng AI Agent (Claude Desktop, Cursor, Cline, OpenWebUI, AutoGen...) có thể kết nối và sở hữu trí nhớ dài hạn, khả năng kiểm tra trùng lặp và truy vấn RAG (Retrieval-Augmented Generation) vô hạn mà không làm tràn Context Window.

---

## ⚡ Tính năng Cốt lõi (Tools)

Khi kết nối với MCP Server, Agent của bạn sẽ tự động "khai mở" 8 siêu năng lực (Tools) thông qua API:

- `init_wiki`: Khởi tạo cấu trúc lưu trữ và index cho Wiki.
- `update_wiki`: Thêm thông tin mới hoặc cập nhật file Markdown. Tự động commit Git nếu có cấu hình.
- `search_wiki`: Tìm kiếm Semantic siêu tốc sử dụng Vector Database (ChromaDB / Pinecone).
- `check_duplication`: Cảnh báo và phát hiện nội dung bị trùng lặp dựa trên Vector Distance.
- `rotate_wiki`: Xoay vòng bộ nhớ (Hot -> Warm -> Cold) tự động dựa trên độ tuổi (tuổi thọ) và dung lượng file.
- `get_wiki_tree`: Đọc cấu trúc cây của Wiki để Agent có cái nhìn tổng quan.
- `build_dashboard`: 📊 Tạo file giao diện `dashboard.html` để người dùng quản lý bộ nhớ trực quan.
- `check_links`: 🔗 Kiểm tra và đánh dấu các liên kết hỏng trong bộ nhớ.

---

## 🚀 Hướng dẫn Cài đặt & Tích hợp

### 1. Cách 1: Cài đặt trực tiếp (Local)

Clone hoặc tải thư mục này về máy, sau đó dùng lệnh `pip` để cài đặt:

```bash
cd hia-wiki-mcp-server
pip install -e .
```

### 2. Cách 2: Sử dụng Docker (Khuyên dùng)

Đóng gói ứng dụng vào Docker giúp bạn chạy mà không cần cài đặt Python hay lo lắng về xung đột môi trường.

**Bước 1: Build Image**
```bash
cd hia-wiki-mcp-server
docker build -t hia-wiki-mcp .
```

**Bước 2: Cấu hình MCP Client (VD: Claude Desktop)**
Thay vì trỏ lệnh vào `hia-wiki-mcp`, bạn sẽ chỉ định Docker chạy nó và **Mount Volume** (chia sẻ thư mục bộ nhớ vào container).

Mở file cấu hình `claude_desktop_config.json`:
- **Windows**: `%APPDATA%\\Claude\\claude_desktop_config.json`
- **Mac**: `~/Library/Application Support/Claude/claude_desktop_config.json`

Thêm cấu hình sau:
```json
{
  "mcpServers": {
    "hia-wiki-memory": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-v",
        "C:/duong-dan-thuc-te-wiki-cua-ban:/app/wiki",
        "hia-wiki-mcp"
      ]
    }
  }
}
```
*Lưu ý: Bạn phải map đường dẫn thư mục bộ nhớ vật lý của bạn vào `/app/wiki` trong container, và khai báo `/app/wiki` cho các lệnh của Agent.*

**(Tùy chọn)** Cấu hình API Key nếu dùng Cloud Vector DB (Pinecone):
Đổi tên file `.env.example` thành `.env` (file này nằm ở thư mục gốc của project) và điền thông tin `PINECONE_API_KEY`. Nếu bạn dùng ChromaDB cục bộ thì không cần file này.

---

## 🔌 Tích hợp vào Cursor / Cline

Vào phần cài đặt (Settings) -> **MCP**.
Thêm một MCP Server mới với:
- **Type**: `command`
- **Command**: `hia-wiki-mcp`

### 4. Tích hợp vào OpenWebUI / OpenClaw / Các Client chuẩn MCP khác

Các nền tảng Multi-Agent hoặc giao diện Web hỗ trợ MCP đều có cơ chế cấu hình JSON tương tự Claude Desktop. Bạn chỉ cần khai báo một Command (lệnh thực thi) là `hia-wiki-mcp` hoặc chạy trực tiếp bằng lệnh `python -m hia_wiki_mcp.server`.

---

## 🏗️ Kiến trúc & Cơ chế hoạt động

Cấu trúc lưu trữ được sinh ra ở bất kỳ thư mục nào do bạn (hoặc Agent) quyết định khi gọi lệnh `init_wiki`:

```text
/duong-dan-wiki-cua-ban/
├── index.md              # Sơ đồ Tư duy gốc (Master Map)
├── raw/                  # Lưu TẤT CẢ file markdown ở đây
│   ├── arch_01.md
│   └── api_guideline.md
├── manifests/            # Dùng để phân cấp độ nóng/lạnh (Tiering)
│   ├── hot_index.md      # Đang xử lý (Lưu Vector DB, RAG)
│   ├── warm_index.md     # Tài liệu tham khảo (Lưu Vector DB, RAG)
│   └── cold_index.md     # Tài liệu cũ, đóng băng (Chặn RAG)
└── branches/             # Sơ đồ tư duy dạng nhánh (Từng Domain cụ thể)
    └── backend_index.md
```

Hệ thống đảm bảo xử lý đồng thời an toàn tuyệt đối với **Distributed Lock**, cho phép hàng chục Agent (Multi-Agent Swarm) cùng truy cập bộ nhớ một lúc.
