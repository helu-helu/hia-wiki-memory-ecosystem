# Hia Wiki Sub-Agent

Dự án này là lớp **Agent (Thủ thư)** bao bọc bên ngoài `hia-wiki-mcp-server`.
Nhiệm vụ của dự án này là biến MCP Tools thô cứng thành một thực thể chủ động, có khả năng tư duy, tự động sắp xếp và tự động kiểm tra trùng lặp bộ nhớ mà không cần Main Agent phải trực tiếp nhúng tay vào.

## 🎯 Cấu trúc Dự án

```text
hia-wiki-memory-agent/
├── prompts/
│   └── librarian_system_prompt.md  # Kịch bản tư duy của Agent Thủ thư
├── examples/                       # Các ví dụ tích hợp
└── README.md
```

## 🚀 Hướng dẫn tích hợp vào Openclaw & Claude (Multi-Agent System)

Do bạn đang sử dụng **Openclaw** làm nền tảng chính và có định hướng dùng **Claude** trong tương lai, quy trình tích hợp Thủ thư (Librarian) này cực kỳ linh hoạt vì cả hai đều hỗ trợ Native MCP.

### A. Tích hợp trên Openclaw (Hiện tại)

Để tạo ra "Thủ thư" trên Openclaw, bạn làm theo 3 bước sau:

### Bước 1: Kết nối MCP Server
Đảm bảo hệ thống của bạn đã được kết nối với `hia-wiki-mcp-server` (thông qua Docker hoặc cài trực tiếp). Agent cần phải có quyền truy cập vào các công cụ: `init_wiki`, `update_wiki`, `get_wiki_tree`, v.v.

### Bước 2: Bơm "Linh hồn" cho Agent trên Openclaw
1. Trong giao diện Openclaw, tạo một Agent mới và đặt tên là `Librarian` (hoặc Thủ Thư).
2. Tại phần **System Prompt / Agent Instructions**, hãy **Copy toàn bộ nội dung** của file `prompts/librarian_system_prompt.md` và dán vào đó.
3. Liên kết các công cụ từ `hia-wiki-mcp` vào danh sách Tool được phép sử dụng của Agent này.

### Bước 3: Thử nghiệm
Bây giờ, bạn (hoặc Main Agent của bạn) có thể tag tên Thủ thư và ra lệnh:
> *"@Librarian Hãy lưu toàn bộ log lỗi hôm nay vào bộ nhớ dự án X nhé."*

Librarian sẽ tự động phân tích câu lệnh của bạn, gọi tool `get_wiki_tree`, tự tạo tag, tự check trùng lặp, tự gọi `update_wiki`, sau đó báo cáo:
> *"Đã xử lý xong. Nội dung được lưu vào nhanh `bug_logs` (Tier: hot). Không phát hiện trùng lặp."*

### B. Tích hợp trên Claude Desktop / Claude Projects (Tương lai)

Claude hỗ trợ sử dụng MCP cực kỳ mượt mà. Tuy nhiên, Claude Desktop hiện tại hoạt động theo kiểu một "Single Agent" mặc định. Để giả lập "Thủ thư":

1. **Kết nối MCP:** Thêm cấu hình Docker của `hia-wiki-mcp` vào file `claude_desktop_config.json` (như đã hướng dẫn ở project MCP).
2. **Dùng Custom Project / Custom Instructions:**
   - Nếu bạn dùng **Claude Projects**, hãy tạo một Project mới (VD: "Memory System"). 
   - Mở file `prompts/librarian_system_prompt.md`, copy toàn bộ nội dung và dán vào phần **Custom Instructions** của Project đó.
3. **Thử nghiệm:** Chat với Claude trong Project đó. Nó sẽ lập tức hoá thân thành Thủ thư và tự động gọi các Tools thay vì đóng vai trò chat thông thường!

## 🧑‍💻 Tích hợp vào Framework Code (CrewAI / LangChain)

Nếu bạn tự code hệ thống Multi-Agent bằng Python, quy trình như sau:
1. Định nghĩa một Agent mới trong code.
2. Gắn bộ công cụ MCP Server vào `tools` của Agent đó (Sử dụng thư viện `langchain-mcp` hoặc tương tự).
3. Load file `prompts/librarian_system_prompt.md` làm System Message.
4. Giao task cho Agent này dưới dạng `LibrarianTask(description="Lưu lại cấu trúc hệ thống này...")`.
