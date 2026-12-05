# Buổi 4 (25/11) - Flaky, gỡ lỗi, săn lỗi trên BUGGY, AI - Phiếu thực hành

Làm theo cặp: một bạn gõ, một bạn đọc phiếu và soát. Xong mỗi bài thì đổi vai. Đây là buổi "đi làm thật": chẩn đoán test hỏng, đọc bằng chứng, săn lỗi, viết báo cáo lỗi.

Mục tiêu cuối buổi: phòng khám xanh 3 lần liền khi chạy song song; 7 test trong `tests/buoi4/test_b4_loose.py` xanh trên PROD; trên BUGGY 6 test đỏ vì 6 lỗi thật, test f vẫn xanh (BUGGY không có lỗi ở chức năng đó).

Lý thuyết của từng bài nằm trong bài đọc `bai-doc/buoi-4-flaky-bug-ai.md`, số mục ghi ở đầu mỗi bài.

## 0. Chuẩn bị (5 phút)

1. Mở VS Code, mở thư mục `toolshop-practice`, mở terminal, bật môi trường ảo.
2. Lấy bài giải buổi 1 nếu chưa có:

   ```bash
   git fetch lop
   git checkout lop/bai-giai -- pages tests/buoi1/test_b1_pom.py
   ```

3. **Mở terminal thứ hai** (nút `+` ở khung terminal), bật môi trường ảo, đặt 3 biến BUGGY:

   ```bash
   # macOS, Linux
   export BASE_URL=https://with-bugs.practicesoftwaretesting.com
   export API_URL=https://api-with-bugs.practicesoftwaretesting.com
   export ROUTE_PREFIX=/#
   ```

   ```powershell
   # Windows PowerShell
   $env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
   $env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
   $env:ROUTE_PREFIX="/#"
   ```

   Đặt tên 2 terminal cho khỏi nhầm: chuột phải vào tab terminal, **Rename**, gõ `PROD` và `BUGGY`. Kiểm: `echo $BASE_URL` (PowerShell: `echo $env:BASE_URL`) ở terminal BUGGY phải ra `https://with-bugs...`.

4. Chạy thử ở **cả hai** terminal: `pytest tests/buoi4 -v`. Đúng: `7 passed` ở cả hai.

### Các file của buổi

| File | Bài | Dòng (file gốc) |
|---|---|---|
| `clinic/test_clinic.py` | B4.1 | Bệnh nhân 1: 20 - 25; 2: 29 - 35; 3: 39 - 51; 4: 55 - 57; 5: 61 - 70 |
| `pages/home_page.py` | B4.1, B4.4 | Dòng `# TODO B2/B4` (19 file gốc, 27 sau khi lấy bài giải buổi 1) |
| `tests/buoi4/test_b4_loose.py` | B4.3, B4.4 | Mỗi chỗ cần sửa có chữ `LOOSE`: dòng 28, 37, 45, 54, 62, 71, 79 |
| `docs/BUG_REPORT.md` | B4.5 | Mẫu có sẵn |
| `tests/buoi4/test_b4_ai_contact.py` | B4.6 | Em tạo mới |

### Luật buổi này

1. Chữa test chập chờn **không dùng `sleep`**, không dùng `wait_for_timeout`, không tăng `--reruns`.
2. Siết assertion, **không viết thêm test** cho đủ số, không assert số lượng tuyệt đối.
3. Không sửa test giữa lần chạy PROD và BUGGY: khác môi trường xử lý bằng biến môi trường.

---

## B4.1 - Phòng khám flaky (20 phút, bài đọc mục 1)

**Bước 1. Quan sát bệnh.** Ở terminal PROD:

```bash
for i in 1 2 3; do pytest clinic -q; done                                     # macOS / Linux
1..3 | % { pytest clinic -q }                                                 # Windows PowerShell
pytest clinic/test_clinic.py::test_patient3_b_add_product_to_the_same_cart -q  # chạy riêng
pytest clinic -q -n 2                                                         # chạy song song
```

**Bước 2. Điền bảng** (đọc kỹ dòng `E` của từng test đỏ):

| Bệnh nhân | Triệu chứng (khi nào đỏ? pytest in gì?) | Nguyên nhân | Cách chữa (không dùng sleep) |
|---|---|---|---|
| 1 tìm "hammer" | | | |
| 2 sắp xếp | | | |
| 3 giỏ hàng | | | |
| 4 đăng ký | | | |
| 5 thanh trượt | | | |

**Bước 3. Chữa trong file**, từng bệnh nhân một, chạy lại sau mỗi lần chữa.

<details><summary>Gợi ý chẩn đoán</summary>

- Bệnh nhân 1: danh sách trong dòng lỗi là kết quả tìm "hammer", hay là danh sách trang chủ (bắt đầu bằng Combination Pliers)? Hàm `all_inner_texts()` có chờ không? Toolshop có phần tử báo tìm xong: `home.search_completed`.
- Bệnh nhân 2: `sleep(0.5)` có thể xanh trên máy em. Mạng chậm hơn 0,5 giây thì sao? Chờ phản hồi: `with page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):` (import `PRODUCT_LIST` từ `pages.home_page`), rồi chờ `home.sorting_completed`.
- Bệnh nhân 3: dòng lỗi có URL `.../carts/None`. Biến `CART_ID` do test nào gán? Chạy riêng test B thì sao? Chữa bằng một fixture tạo giỏ cho từng test.
- Bệnh nhân 4: dòng lỗi `409 ... already exists`. Email nào chỉ dùng được một lần? `conftest.py` có hàm `new_email()`.
- Bệnh nhân 5: 85 lần bấm là 85 request, phản hồi về không theo thứ tự. Thêm locator `self.price_slider_max = page.get_by_role("slider").nth(1)` vào `HomePage` (dòng TODO B2/B4). Bấm `PageDown` (mỗi lần 20 đô) 4 lần, mỗi lần chờ phản hồi bằng `with page.expect_response(...) as last:`. Rồi lấy tên sản phẩm trong `last.value.json()["data"]` và chờ lưới hiện đúng các tên đó: `expect(home.product_names).to_have_text([...])`. Giá tối đa thành 20 thay vì 15.

</details>

**Đạt khi:** `for i in 1 2 3; do pytest clinic -q -n 2; done` ra `6 passed` cả 3 lần, và lệnh sau không in gì:

```bash
grep -rnE "^\s*time\.sleep\(|\.wait_for_timeout\(" clinic
```

## B4.2 - Đọc trace (8 phút, bài đọc mục 2)

```bash
pytest tests/buoi1 -k b1_7 --tracing on
```

Lệnh tạo 2 thư mục trong `test-results/` (một cho `price-asc`, một cho `price-desc`). Mở trace của thư mục `price-asc`:

```bash
playwright show-trace test-results/tests-buoi1-test-b1-pom-py-test-b1-7-sort-by-price-orders-products-chromium-price-asc/trace.zip
```

Đường dẫn dài: kéo file `trace.zip` từ cửa sổ thư mục thả vào terminal sau chữ `playwright show-trace `.

Trả lời 3 câu:

1. Khi chọn sắp xếp, trình duyệt gửi request nào, phương thức gì, body là gì? (tab **Network**, bấm dòng `products` mới nhất)
2. Bước nào của test mất nhiều thời gian nhất? (thanh thời gian phía trên)
3. Ở bước đọc giá, trang lúc đó đã có phần tử `sorting_completed` chưa? (chọn bước, tab **After**)

## B4.3 - Chạy trên BUGGY (3 phút, bài đọc mục 4.1 - 4.2)

Ở cả hai terminal: `pytest tests/buoi4 -v`.

Kết quả: `7 passed` ở cả PROD lẫn BUGGY. BUGGY có lỗi ở đúng 7 chức năng này. **Bộ test xanh trên BUGGY nghĩa là assertion còn lỏng.**

## B4.4 - Siết 7 assertion (25 phút, bài đọc mục 4.3 - 4.4)

**Mở:** `tests/buoi4/test_b4_loose.py`. Mỗi test có một dòng chú thích `LOOSE` chỉ chỗ lỏng và gợi ý câu hỏi.

Với từng test, sửa assertion để:

- vẫn **xanh trên PROD**,
- **đỏ trên BUGGY**,
- thông báo lỗi nói rõ sai ở đâu.

Chạy luân phiên: sửa một test, chạy `pytest tests/buoi4 -k b4_a -v` ở terminal PROD (phải xanh), rồi ở terminal BUGGY (phải đỏ). Đổi `b4_a` theo test đang làm.

| Test | Dòng | Gợi ý siết | Đỏ trên BUGGY chưa? | Thông báo lỗi trên BUGGY |
|---|---|---|---|---|
| a toast | 28 | Thông báo nói gì? | | |
| b giỏ hàng | 35 - 37 | Đọc đơn giá trước khi thêm (như B1.4); kiểm từng dòng, không chỉ tổng | | |
| c tìm không thấy | 45 | Người dùng có được báo vì sao lưới trống không? (`home.no_results`) | | |
| d đăng nhập trống | 54 | Các ô báo lỗi gì? (`login.email_error`, `login.password_error`) | | |
| e nhãn header | 62 - 63 | Đọc chữ trên menu và nút | | |
| f duyệt hết sản phẩm | 68 - 71 | Xem gợi ý dưới | | |
| g API tìm kiếm | 79 | Mọi kết quả đều là cờ lê? | | |

Chữ mong đợi copy đúng từ PROD (dấu chấm cuối, hoa thường): chạy PROD với assertion sai, đọc dòng `Actual value`.

<details><summary>Gợi ý cho test f</summary>

Không đếm "phải có 50 sản phẩm" (BUGGY chỉ 26). Hỏi API: thêm tham số `api` vào hàm, `meta = api.get("/products", params={"page": 1}).json()`. Nếu `meta["total"] > meta["per_page"]`, bấm nút trang sau phải ra sản phẩm khác.

Test f là **bẫy**: siết đúng thì test này **vẫn xanh trên BUGGY**. BUGGY vẫn có phân trang, chỉ có nút "Next" không mang `data-test="pagination-next"`. Dùng `get_by_test_id("pagination-next")` thì đỏ trên BUGGY, nhưng đó là khác môi trường, không phải lỗi. Locator trong `HomePage` phải tìm được nút ở cả hai nơi: `page.get_by_test_id("pagination-next").or_(page.locator(".pagination-next a"))`.

</details>

**Đạt khi:** terminal PROD `pytest tests/buoi4/test_b4_loose.py -v` ra `7 passed`; terminal BUGGY ra `6 failed, 1 passed` (test f xanh).

**Phân loại khi test đỏ trên BUGGY** (chỉ cột 1 được tính điểm đồ án):

| Lỗi thật | Khác dữ liệu | Khác môi trường | Test sai, site chậm |
|---|---|---|---|
| Xanh PROD, đỏ BUGGY, hành vi sai so với nghiệp vụ | Số lượng, id, tên khác | Đường dẫn, kiểu dữ liệu đăng ký, nơi lưu token | Timeout, 502, assertion viết sai |

## B4.5 - Viết báo cáo lỗi (10 phút, bài đọc mục 4.5)

1. Ở terminal BUGGY chạy để có ảnh chụp:

   ```bash
   pytest tests/buoi4 --screenshot only-on-failure --tracing retain-on-failure
   ```

   Ảnh ở `test-results/<thư-mục-của-test>/test-failed-1.png`.

2. Chọn 2 lỗi em bắt được ở B4.4, viết vào `docs/BUG_REPORT.md` đúng mẫu: bảng tổng ở đầu, mỗi lỗi một mục có các bước tái hiện đánh số, mong đợi, thực tế (đúng chữ, đúng số), test phát hiện, bằng chứng.
3. Đổi file với nhóm bên cạnh. Họ làm theo "Steps to reproduce" của em **bằng tay** trên https://with-bugs.practicesoftwaretesting.com. Tái hiện được thì đạt.

## B4.6 - AI viết test, người kiểm (10 phút, bài đọc mục 5)

Chọn một trong ba cách (cách 1, 2 cần Node.js: `python tools/doctor.py` có dòng Node.js [OK]):

1. **VS Code + GitHub Copilot + Playwright MCP:** tạo `.vscode/mcp.json` như dưới, mở Copilot Chat ở chế độ Agent.
2. **Claude Code:** `claude mcp add playwright npx @playwright/mcp@latest`.
3. **Chatbot bất kỳ:** mở https://practicesoftwaretesting.com/contact, F12, chuột phải vào thẻ `<form>`, **Copy**, **Copy outerHTML**, dán vào chatbot cùng yêu cầu.

```json
{ "servers": { "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] } } }
```

Yêu cầu gửi AI:

> Mở https://practicesoftwaretesting.com/contact. Viết test pytest-playwright (Python) kiểm tra: gửi form khi chưa chọn Subject thì hiện lỗi "Subject is required". Dùng ContactPage trong thư mục pages/ của tôi.

1. Lưu bản AI sinh ra **nguyên vẹn** vào `tests/buoi4/test_b4_ai_contact.py`, commit: `git commit -m "AI draft: contact subject test"`.
2. Chạy. Soát theo bảng, sửa, chạy lại cho xanh, commit lần 2.

| Kiểm | AI làm gì? | Em sửa thành |
|---|---|---|
| Locator (test id > role > label > CSS, không XPath) | | |
| Có `sleep` / `wait_for_timeout` không? | | |
| Assertion kiểm đúng chữ, hay chỉ "hiện ra"? | | |
| Có bịa data-test, hàm hay endpoint không tồn tại không? (đối chiếu `pages/contact_page.py`) | | |
| Có dùng page object không? | | |

**Thử thách:** viết thêm test: đính kèm một tệp `.txt` có nội dung rồi gửi, phải thấy `File should be empty.` (ô đính kèm của Toolshop chỉ nhận tệp rỗng 0 byte; AI thường không biết điều này). Dùng fixture `tmp_path` của pytest để tạo tệp. Không viết test gửi form thành công: gửi thật là tạo tin nhắn rác trên site dùng chung.

---

## Kiểm tra cuối buổi

```bash
for i in 1 2 3; do pytest clinic -q -n 2; done           # 6 passed cả 3 lần
pytest tests/buoi4 -v                                     # terminal PROD: xanh hết
pytest tests/buoi4/test_b4_loose.py -v                    # terminal BUGGY: 6 failed, f passed
grep -rnE "^\s*time\.sleep\(|\.wait_for_timeout\(" clinic tests pages   # không in gì
```

Windows PowerShell thay lệnh `grep`: `Select-String -Path clinic\*.py,tests\*\*.py,pages\*.py -Pattern "^\s*time\.sleep\(|\.wait_for_timeout\("`.

---

## Bài về nhà = Sprint 3 đồ án (hạn cô Nga thông báo)

Hướng dẫn từng bước: `docs/sprint-3.md` trong repo lớp.

1. Job BUGGY trong `ci.yml` của repo nhóm (`continue-on-error: true`, `SPRINT: sprint5-with-bugs`, `ROUTE_PREFIX: /#`).
2. `docs/BUG_REPORT.md`: ít nhất 3 lỗi thật, mục tiêu 5 lỗi (1,5 điểm).
3. Mục "Sử dụng AI" trong README: bảng AI viết gì, sai ở đâu, em sửa gì.
4. README hoàn chỉnh theo đề mục 4.
5. Mỗi thành viên ôn câu hỏi vấn đáp (đề mục 7).
