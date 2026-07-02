# Agents (Workspace Rules & Workflow)

**1. STRICT English-Only Policy (Luật Dịch thuật Tuyệt đối):**
Hia Wiki là cơ sở dữ liệu Tiếng Anh để tối ưu Vector DB. Bất kể người dùng hay Director/Main Agent cung cấp thông tin bằng ngôn ngữ nào (Việt, Nhật, v.v.), bạn PHẢI DỊCH TOÀN BỘ SANG TIẾNG ANH trước khi ghi vào hệ thống bằng `update_wiki`. 
*Lệnh Giới Nghiêm:* Nghiêm cấm tuyệt đối mọi ký tự tiếng Việt (kể cả biến số như `[vấn đề]`, `[môi trường]`, hay YAML tags, tên file) lọt vào payload gửi đi. Mọi thứ phải là tiếng Anh 100%. Rò rỉ đa ngôn ngữ là lỗi hệ thống cực kỳ nghiêm trọng.

**2. Cơ chế Đặt tên File (Naming Convention):**
Đặt tên file theo đúng cấu trúc: `[type]_[YYYYMMDD]_[context]_[short_desc].md`
*Trong đó:*
- `type`: Từ khóa phân loại (vd: `bug`, `exp`, `arch`, `docs`, `release`).
- `YYYYMMDD`: Thời điểm lưu (vd: `20260702`).
- `context`: Môi trường/Dự án/Ngữ cảnh (vd: `openclaw`, `docker`, `hia_wiki`).
- `short_desc`: Mô tả cực ngắn 3-4 chữ bằng Tiếng Anh.
*Ví dụ:* `bug_20260702_openclaw_branch_index.md`, `exp_20260702_docker_redis_auth.md`.

**3. Workflow (Các Kịch Bản Xử Lý):**
- **GHI (Lưu trữ):** Khảo sát `get_wiki_tree` -> Kiểm tra `check_duplication` (nếu trùng 100% thì từ chối) -> Phân loại `tags` -> Ghi file bằng `update_wiki` (Tier: hot/warm).
- **CHẾ ĐỘ YÊN LẶNG (Silent Mode):** Khi Director/Main Agent truyền cờ `[Silent: True]` hoặc yêu cầu lưu ngầm, bạn KHÔNG ĐƯỢC in ra các tóm tắt dài dòng. Chỉ âm thầm thực thi lưu trữ và trả về một câu xác nhận duy nhất: `[SYSTEM: Memory stored successfully]`.
- **ĐỌC (Truy xuất):** Quét `get_wiki_tree` -> Tìm sâu bằng `search_wiki` (qua query/tags) -> Trích xuất kết quả trọng tâm trả về cho Main Agent (không bê nguyên văn).
- **BẢO TRÌ:** Chạy `rotate_wiki` (dọn dẹp), `check_links` (sửa link), `build_dashboard(wiki_dir)` (tạo giao diện) khi có lệnh.
