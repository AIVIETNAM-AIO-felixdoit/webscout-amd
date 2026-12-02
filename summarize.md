# Tóm tắt phiên làm việc với Claude (30/11 – 03/12/2026)

File này tóm tắt toàn bộ quá trình làm Match 4 của AMD AI League trên lablab. Mục đích: mở trên máy khác là biết repo đang ở đâu và làm tiếp được ngay.

## 1. Bối cảnh

- Cuộc thi: [AMD AI League trên lablab](https://lablab.build/ai-hackathons/amd-lablab-ai-academy-challenge), diễn ra từ 01/09 đến 01/12/2026, thi cá nhân.
- Đã bỏ lỡ Match 1–3, chỉ làm **Match 4 "Intelligent Web Information Retrieval"**. Mục tiêu là nộp đầy đủ để nhận **chứng chỉ tham gia**.
- Song song đã cày các khóa trên AMD AI Academy: xong lab và quiz "AI Agents 101" cùng vài bộ quiz khác. Bài lab chạy vLLM với Qwen3-30B-A3B trên MI300X, có Pydantic-AI và MCP.

## 2. Trạng thái hiện tại

- **Đã nộp bài** vào ngày 01/12/2026. Form nộp chỉ báo hoàn thành **70%**, vì để trống ô Docker image của Mini Challenge 2/3/4.
- **Hackathon đã khóa** từ 02/12, không sửa bài được nữa.
- Nếu một thời gian nữa vẫn chưa nhận chứng chỉ, hỏi ban tổ chức trên Discord của lablab.

## 3. Sản phẩm: WebScout

Đây là một AI agent tìm thông tin trên web. Người dùng hỏi bằng ngôn ngữ thường, có thể đưa kèm URL bắt đầu. Agent chạy vòng ReAct: đọc trang qua MCP `mcp-server-fetch`, đi theo link, đọc trang dài theo từng đoạn, rồi trả lời kèm URL nguồn. Nếu không có URL, agent tìm qua DuckDuckGo trước.

| File / thư mục | Nội dung |
|---|---|
| `web_agent.py` | Lõi agent: Pydantic-AI 1.65.0, MCP fetch và time, CLI |
| `app.py` | Giao diện Gradio (`--share`, `--port`) |
| `eval.py`, `eval_questions.json` | Benchmark 6 câu, chấm theo từ khóa, ghi kết quả ra `results.md` |
| `results.md` | 6/6 câu đúng, chạy Qwen3.8-27B qua AMD Token Lab |
| `results_mi300x_vllm.md` | 5/6 câu đúng, chạy vLLM tự host Qwen3-30B-A3B trên MI300X |
| `demo_tokenlab.ps1`, `demo_groq.ps1` | Script mở app trên Windows, cổng 7860 |
| `match4_web_agent.ipynb` | Notebook chạy trên máy có MI300X |
| `media/` | Video demo (1:51) và slide PDF |
| `SUBMISSION.md` | Nội dung đã điền vào form lablab |
| `mc4/` | Container offline cho Mini Challenge 4 (Qwen3-1.7B dùng transformers). **Chưa build và chưa test**, file weights không có trong git |

### Chọn nơi chạy model (biến môi trường `PROVIDER`)

- `vllm` (mặc định): `http://127.0.0.1:8000/v1`. Dùng `127.0.0.1`, không dùng `localhost`, vì `localhost` bị phân giải ra IPv6 và gây lỗi kết nối.
- `tokenlab`: `https://api.tokenlab.amd.com/v1`, cần biến `TOKENLAB_API_KEY`. Key miễn phí có hạn 30 ngày, giới hạn 20 request/phút, và thỉnh thoảng trả lỗi 503 (code đã tự retry).
- `groq`: model `qwen/qwen3.8-27b`, cần biến `GROQ_API_KEY`. Gói miễn phí chỉ cho khoảng 7K token đầu vào mỗi phút, nên code giảm còn tối đa 3 trang, mỗi trang 2500 ký tự.

## 4. Chạy trên máy mới

```bash
git clone https://github.com/AIVIETNAM-AIO-felixdoit/webscout-amd.git
cd webscout-amd
python -m venv .venv
# Windows: .venv\Scripts\activate    |  Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# Đặt key (KHÔNG commit key vào repo)
#   Windows: setx TOKENLAB_API_KEY "..."   (mở terminal mới để key có hiệu lực)
#   Linux:   export TOKENLAB_API_KEY=...
# Rồi chạy:
PROVIDER=tokenlab python app.py          # giao diện tại http://127.0.0.1:7860
PROVIDER=tokenlab python eval.py         # chạy benchmark
```

Trên Windows thì chạy `.\demo_tokenlab.ps1` cho nhanh. Key cũ nằm trong biến môi trường của máy cũ, sang máy mới phải đặt lại.

## 5. Những bài học cần nhớ

- **Môi trường notebook của AMD AI Academy chỉ được dùng cho khóa học** ("Course Use Only"). Dùng nó cho việc khác có thể bị khóa tài khoản, nên không chạy bài thi trên đó. Cài package vào Python hệ thống ở đó từng làm sập Jupyter; nếu cần cài thì dùng venv.
- Xin credit AMD Developer Cloud mất 3–5 ngày làm việc, phải xin sớm.
- **Các Mini Challenge chấm bằng Docker image public:**
  - Image phải build từ `rocm/pytorch:rocm10.0_ubuntu26.04_py3.14_pytorch_release_2.13.0` (khoảng 29 GiB).
  - Image chạy không có mạng, nên weights của model phải nằm sẵn trong image, và phải chạy được trên GPU.
  - Với MC4, image phải ghi kết quả ra `/app/output/<find-id>_output.json` dạng `{"answer": ..., "source_urls": [...]}`.
  - Build và test mất vài giờ, cần khoảng 45 GB ổ trống. Nên làm từ đầu cuộc thi, không để đến phút cuối.
  - Không đưa API key vào image public.

## 6. Sự cố ổ C bị đầy (02/12)

- Nguyên nhân: Docker Desktop lưu toàn bộ dữ liệu trong file `docker_data.vhdx` trên ổ C. File này phình lên 57 GB khi tải image ROCm, ổ C hết chỗ và containerd bị crash (SIGBUS).
- Đã xử lý: xóa dữ liệu Docker (gồm cả dữ liệu Supabase local của `plantogether-backend`), rồi chuyển nơi lưu sang `D:\DockerData`. Cài đặt nằm ở mục `CustomWslDistroDir` trong `%APPDATA%\Docker\settings-store.json`.
- Lưu ý: file `settings-store.json` phải lưu ở dạng UTF-8 **không BOM**. Nếu có BOM, Docker báo lỗi và không khởi động.
- Với `plantogether-backend`: chạy `supabase start` để tải lại image, rồi seed hoặc migrate lại database.

## 7. Có thể làm tiếp

- Hoàn thiện `mc4/` thành Docker image chạy thật, để dùng cho cuộc thi sau có cách chấm tương tự.
- Thêm trình duyệt headless (Playwright MCP) cho các trang dùng nhiều JavaScript, thêm cache, và đọc nhiều trang song song.
