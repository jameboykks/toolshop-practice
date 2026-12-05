# Bài đọc buổi 4 - Test chập chờn, gỡ lỗi, săn lỗi trên BUGGY, AI

Buổi học ngày 25/11. Đọc lại trước khi làm Sprint 3 và chuẩn bị vấn đáp, khoảng 40 phút. Mọi ví dụ trong bài đã chạy thật trên Toolshop PROD và BUGGY ngày 24/11/2026.

Sau bài này, em làm được:

1. Nhận ra 5 nguyên nhân phổ biến của test chập chờn (flaky) và chữa không cần `sleep`.
2. Gỡ lỗi theo trình tự bằng thông báo lỗi, trace và chế độ có giao diện.
3. Chạy bộ test trên BUGGY, phân loại từng test đỏ, siết assertion để bắt lỗi thật.
4. Viết báo cáo lỗi mà người khác tái hiện được.
5. Dùng AI để viết test và biết phải soát những gì.

## 0. Chuẩn bị và cách chạy

### 0.1 Lấy bài giải các buổi trước

Bài buổi 4 dùng page object của buổi 1 (`HomePage`, `ProductPage`, `CartPage`, `LoginPage`):

```bash
git fetch lop
git checkout lop/bai-giai -- pages tests/buoi1/test_b1_pom.py
```

### 0.2 Các file của buổi

| File | Bài | Trạng thái ban đầu |
|---|---|---|
| `clinic/test_clinic.py` | B4.1: phòng khám, 5 "bệnh nhân" test chập chờn | Lúc xanh lúc đỏ |
| `tests/buoi4/test_b4_loose.py` | B4.3 - B4.4: 7 test assertion lỏng | Xanh trên cả PROD lẫn BUGGY: đó là vấn đề |
| `docs/BUG_REPORT.md` | B4.5: mẫu báo cáo lỗi | Mẫu trống |
| `tests/buoi4/test_b4_ai_contact.py` | B4.6: em tạo, AI viết | Chưa có |

### 0.3 Hai môi trường, hai terminal

Buổi này chạy cùng bộ test trên 2 môi trường. Mở 2 terminal trong VS Code (nút `+` ở khung terminal):

**Terminal 1: PROD** (như mọi buổi, đọc `.env`):

```bash
pytest tests/buoi4 -v
```

**Terminal 2: BUGGY**, đặt 3 biến môi trường một lần, rồi chạy:

```bash
# macOS, Linux
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX=/#
pytest tests/buoi4 -v
```

```powershell
# Windows PowerShell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest tests/buoi4 -v
```

Biến đặt trong shell thắng giá trị trong `.env` (`conftest.py` dòng 20 - 28), nên terminal 2 chạy BUGGY, terminal 1 vẫn chạy PROD. Đóng terminal 2 là hết BUGGY.

Chạy lần đầu, trước khi làm gì: `pytest tests/buoi4 -v` ra `7 passed` ở **cả hai** terminal.

## 1. Test chập chờn

Test chập chờn (flaky) là test lúc xanh lúc đỏ dù code không đổi. Nó nguy hiểm hơn test đỏ hẳn: dần dần cả nhóm quen "đỏ thì chạy lại", và đến khi có lỗi thật thì không ai tin CI nữa.

### 1.1 Năm nguyên nhân phổ biến

| Nguyên nhân | Dấu hiệu | Cách chữa |
|---|---|---|
| Đọc trang trước khi nó cập nhật | Đọc ra dữ liệu cũ. Chạy từng bước thì xanh | Chờ đúng điều kiện bằng `expect(...)` hoặc chờ phản hồi mạng |
| Chờ theo đồng hồ | Có `sleep`. Xanh trên máy nhanh, đỏ trên máy chậm, trên CI | Bỏ `sleep`, chờ sự kiện |
| Phụ thuộc thứ tự | Chạy cả file thì xanh, chạy riêng hoặc song song thì đỏ | Mỗi test tự chuẩn bị dữ liệu bằng fixture |
| Dữ liệu cố định, dùng lại | Lần đầu xanh, các lần sau đỏ | Dữ liệu duy nhất mỗi lần chạy: email có uuid |
| Bất đồng bộ chồng nhau | Nhiều request, phản hồi về lộn thứ tự | Mỗi thao tác chờ phản hồi của nó, rồi chờ giao diện vẽ xong |

Phòng khám (`clinic/test_clinic.py`) có đúng 5 bệnh nhân, mỗi bệnh nhân một nguyên nhân. Chạy thật ngày 24/11:

| Bệnh nhân | Pytest in khi đỏ | Nguyên nhân |
|---|---|---|
| 1 tìm "hammer" | `AssertionError: ['Combination Pliers', 'Pliers', 'Bolt Cutters', ...]` | Đọc danh sách trước khi kết quả tìm về: đây là danh sách trang chủ |
| 2 sắp xếp + `sleep(0.5)` | Xanh cả 4 lần trên máy nhanh | Chờ theo đồng hồ: mạng chậm hơn 0,5 giây là đỏ |
| 3 biến toàn cục `CART_ID` | `{"message":"Cart not found"}`, URL `.../carts/None` | Chạy riêng hoặc `-n 2` thì test A chưa chạy, `CART_ID` vẫn là `None` |
| 4 email cố định | Lần 1 xanh; lần 2 `{"email":["A customer with this email address already exists."]}`, `409` | Email đã được đăng ký ở lần chạy trước |
| 5 thanh trượt 85 lần | `AssertionError: [14.15, 12.01, 48.41, ...]` | 85 request, đọc giá khi lưới chưa vẽ lại |

### 1.2 Hàm nào chờ, hàm nào không

| Không chờ, đọc ngay | Có chờ |
|---|---|
| `locator.inner_text()`, `all_inner_texts()` | `expect(locator).to_have_text(...)` |
| `locator.count()` | `expect(locator).to_have_count(n)` |
| `locator.is_visible()` | `expect(locator).to_be_visible()` |
| `assert` của Python | `click()`, `fill()`: tự chờ phần tử hiện, ổn định, bấm được |

Trước khi bấm, Playwright tự chờ phần tử: có trong trang, hiển thị, đứng yên, không bị che, được bật. `expect()` thử lại đến khi đúng hoặc hết thời gian chờ (repo đặt 15 giây vì Toolshop là site dùng chung).

### 1.3 Công cụ chờ đúng sự kiện

```python
# Chờ phần tử báo hiệu xong mà Toolshop cung cấp
home.search("hammer")
expect(home.search_completed).to_be_visible()
names = home.product_names.all_inner_texts()      # giờ mới đọc

# Chờ phản hồi mạng của chính thao tác vừa làm
with page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
    home.sort_by("price,desc")
expect(home.sorting_completed).to_be_visible()

# Lấy dữ liệu từ phản hồi rồi chờ giao diện hiển thị đúng dữ liệu đó
with page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None) as last:
    page.keyboard.press("PageDown")
expected = [p["name"] for p in last.value.json()["data"]]
expect(home.product_names).to_have_text(expected)
```

`PRODUCT_LIST` là regex có sẵn trong `pages/home_page.py` dòng 6 (bài đọc buổi 2 mục 7.1). Cách cuối đáng nhớ: phản hồi về rồi nhưng giao diện còn cần một nhịp để vẽ lại. Chờ đúng thứ mình sắp kiểm.

Toolshop có 3 phần tử báo hiệu xong: `search_completed`, `sorting_completed`, `filter_completed`.

### 1.4 Một chuyện có thật trên Toolshop

Khi chạy song song, test tìm kiếm từng đỏ khoảng 1 lần trong 3: danh sách đọc được là danh sách trang chủ, dù Toolshop đã báo tìm xong.

```
mở trang ------------------------------------------------------>
   tìm "saw" ------------------------------------------------->
   [kết quả tìm "saw" về trước, hiện Wood Saw, Circular Saw]
   [danh sách trang chủ (gửi lúc mở trang) về muộn, GHI ĐÈ kết quả]
```

Đây vừa là lỗi của ứng dụng (lẽ ra phải bỏ request cũ khi người dùng tìm), vừa là bài học cho test: phải chờ trang sẵn sàng. Cách chữa trong repo: `HomePage.open()` chờ phản hồi danh sách đầu tiên rồi mới trả về (`pages/home_page.py`, hàm `open`).

### 1.5 Chạy lại có chữa được flaky không

`--reruns 1` giúp chịu được một lần mạng chập chờn. Nó **che mất** race condition thật của ứng dụng, test phụ thuộc thứ tự, và dữ liệu dùng chung bị sửa. Test nào lần nào cũng cần chạy lại thì đó là lỗi, của test hoặc của ứng dụng.

## 2. Gỡ lỗi theo trình tự

Khi một test đỏ, đi theo thứ tự:

1. **Đọc thông báo lỗi.** Lỗi assertion (sai giá trị) hay timeout (không tìm thấy, không chờ được)? Dòng `E` cho biết locator nào, mong gì, nhận gì.
2. **Mở trace.** Trên CI: tải artifact (buổi 3). Ở máy: chạy với `--tracing on`, rồi `playwright show-trace test-results/<thư-mục>/trace.zip`.
3. **Tái hiện có giao diện.** `pytest -k <tên> --headed --slowmo 500`. Test chỉ đỏ trên một trình duyệt thì thêm `--browser webkit`.
4. **Dừng tại chỗ nghi ngờ.** `PWDEBUG=1 pytest -k <tên>` mở Playwright Inspector, hoặc chèn `page.pause()` tạm thời.
5. **Chạy lại đúng các test đỏ.** `pytest --lf -x`.
6. **Phân loại.** Lỗi của test, lỗi môi trường, hay lỗi của ứng dụng. Chỉ loại cuối vào báo cáo lỗi.

Trace Viewer có:

| Phần | Cho xem |
|---|---|
| Thanh thời gian phía trên | Bước nào mất bao lâu |
| Danh sách hành động (cột trái) | Từng lệnh của test, lệnh đỏ được đánh dấu |
| Ảnh Before, After | Trang trông thế nào trước và sau mỗi bước |
| Network | Mọi request: phương thức, URL, body, mã trạng thái |
| Console | Lỗi JavaScript của trang |

Ví dụ trong bài B4.2: chạy `pytest tests/buoi1 -k b1_7 --tracing on` sinh 2 thư mục trong `test-results/`, một cho `price-asc`, một cho `price-desc`. Mở trace, tab Network: chọn sắp xếp làm trình duyệt gửi `QUERY /products` với body `{"page":"0","sort":"price,asc",...}`.

## 3. Bảy nguyên tắc viết test

1. Một test, một hành vi. Tên test nói được hành vi đó: `test_<chức_năng>_<kịch_bản>_<kết_quả>`.
2. Độc lập: chạy một mình được, đảo thứ tự được, chạy song song được.
3. Ba khối rõ ràng: chuẩn bị, hành động, kiểm tra.
4. Kiểm thứ người dùng thấy (chữ, số dòng, URL), không kiểm cấu trúc trang.
5. Không dùng `if`, `for` để quyết định có kiểm hay không. Dữ liệu khác nhau thì dùng parametrize.
6. Dữ liệu tự tạo, duy nhất, không dùng tài khoản chung để ghi.
7. Mock để tạo tình huống khó tạo bằng dữ liệu thật, không mock để test xanh.

Dấu hiệu test yếu: assert luôn đúng, test không có assert, `try/except` nuốt lỗi, `pytest.skip` khi dữ liệu không như mong đợi, kiểm `status in (200, 201, 204)` khi đã biết chắc là 201.

## 4. Săn lỗi trên BUGGY

### 4.1 Chạy cùng bộ test trên môi trường khác

Mục 0.3: đặt 3 biến `BASE_URL`, `API_URL`, `ROUTE_PREFIX` rồi chạy y nguyên bộ test. Thêm bằng chứng cho test đỏ:

```bash
pytest tests/buoi4 --tracing retain-on-failure --screenshot only-on-failure
```

Không sửa test giữa hai lần chạy. Khác biệt môi trường được xử lý bằng biến môi trường và fixture, không bao giờ nằm trong test.

### 4.2 Đỏ trên BUGGY chưa chắc là lỗi

| Khác biệt | PROD | BUGGY | Repo xử lý thế nào |
|---|---|---|---|
| Đường dẫn trang | `/auth/login` | `/#/auth/login` | `ROUTE_PREFIX=/#`, ghép trong `BasePage.open()` |
| Dữ liệu đăng ký | `address` là object | `address`, `city`, `country`, `postcode` để phẳng | `register_user()` thử cả hai kiểu |
| Bộ dữ liệu | 50 sản phẩm, id chuỗi | 26 sản phẩm, id số | Assertion không dùng con số tuyệt đối |
| API giỏ hàng | có `/carts` | không có | Ghi nhận là khác môi trường |
| Nơi lưu token | localStorage | sessionStorage | Ghi nhận là khác môi trường |

Test viết "thô" gọi thẳng `page.goto("/auth/login")` sẽ đỏ trên BUGGY, còn bản dùng page object thì không. Đó là lợi ích của việc mọi điều hướng đi qua một chỗ.

### 4.3 Phân loại mỗi test đỏ

| Loại | Điều kiện | Tính điểm đồ án? |
|---|---|---|
| Lỗi thật | Xanh trên PROD, đỏ trên BUGGY, hành vi sai so với nghiệp vụ, có bằng chứng | Có |
| Khác dữ liệu | Số lượng, id, tên sản phẩm khác | Không. Sửa assertion cho bớt phụ thuộc dữ liệu |
| Khác môi trường | Đường dẫn, API thiếu, nơi lưu token | Không |
| Test sai, site chậm | Timeout, 502, assertion viết sai | Không. Sửa test hoặc chạy lại có trace |

Nhiều test đỏ vì cùng một lỗi thì chỉ tính một lỗi.

### 4.4 Bộ test xanh trên BUGGY là đang bỏ sót

BUGGY cố ý có lỗi. 7 test trong `tests/buoi4/test_b4_loose.py` xanh trên cả PROD lẫn BUGGY, dù BUGGY có lỗi ở đúng 7 chức năng đó: assertion còn lỏng. Cách sửa là **siết assertion**, không phải viết thêm test cho đủ số.

Ví dụ: sau khi thêm sản phẩm vào giỏ, Toolshop hiện một thông báo.

```python
# Lỏng: thông báo nào hiện ra cũng xanh, kể cả thông báo lỗi
expect(product.toast.first).to_be_visible()

# Chặt: chỉ xanh khi đúng nội dung thông báo thành công
expect(product.toast.first).to_have_text("Product added to shopping cart.")
```

Câu hỏi để siết từng assertion:

- Test này chứng minh đúng điều gì? Nếu hệ thống trả sai giá trị, test có đỏ không?
- Kiểm "có hiện ra" hay kiểm "hiện đúng nội dung"?
- Kiểm tổng hay kiểm từng dòng?
- Có cách nào kiểm mà không dựa vào con số cố định? Ví dụ hỏi API `total` và `per_page` rồi suy ra giao diện phải có nút trang sau.

Siết xong, mỗi test phải: **vẫn xanh trên PROD**, **đỏ trên BUGGY**, và **thông báo lỗi nói rõ sai ở đâu**.

Ngoại lệ: chức năng không có lỗi thì test siết đúng vẫn xanh trên BUGGY. Ví dụ phân trang: BUGGY vẫn bấm sang trang sau được, chỉ có nút "Next" không mang `data-test`. Test đỏ vì không tìm thấy `data-test` là khác môi trường, không phải lỗi.

### 4.5 Báo cáo lỗi

Mỗi lỗi trong `docs/BUG_REPORT.md` có đủ:

| Trường | Viết gì |
|---|---|
| Mã lỗi | `BUG-001` |
| Chức năng | Tìm kiếm, giỏ hàng, đăng nhập, ... |
| Các bước tái hiện | Đánh số, ai đọc cũng làm lại được bằng tay |
| Kết quả mong đợi | Theo nghiệp vụ, đối chiếu PROD |
| Kết quả thực tế | Trên BUGGY, ghi đúng chữ, đúng số |
| Test phát hiện | `tests/...::test_...` |
| Bằng chứng | Ảnh chụp hoặc trace, đặt trong `docs/screenshots/` |

Ảnh chụp lúc đỏ nằm ở `test-results/<thư-mục-của-test>/test-failed-1.png` khi chạy với `--screenshot only-on-failure`.

Tiêu chuẩn của một báo cáo tốt: người khác làm theo các bước của em và tái hiện được. Ở công ty, báo cáo lỗi không tái hiện được sẽ bị trả lại.

## 5. AI trong kiểm thử tự động

### 5.1 Playwright MCP

MCP (Model Context Protocol) cho phép trợ lý AI điều khiển một trình duyệt thật: mở trang, đọc cấu trúc trang, bấm, gõ. Nhờ vậy AI đề xuất locator dựa trên trang thật thay vì đoán. Cần Node.js bản LTS (`python tools/doctor.py` có dòng Node.js [OK]).

VS Code với GitHub Copilot, tạo `.vscode/mcp.json`, rồi mở Copilot Chat ở chế độ Agent:

```json
{ "servers": { "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] } } }
```

Claude Code: `claude mcp add playwright npx @playwright/mcp@latest`.

Không có các công cụ trên thì dùng chatbot bất kỳ: dán đoạn HTML của form (F12, chuột phải vào thẻ `<form>`, Copy, Copy outerHTML) cùng yêu cầu.

### 5.2 Soát code AI viết

| Kiểm | AI hay làm sai |
|---|---|
| Locator | Dùng class CSS, XPath, `text=` thay vì data-test hoặc role |
| Chờ | Chèn `sleep` hoặc `wait_for_timeout` |
| Assertion | Chỉ kiểm "hiện ra", không kiểm nội dung |
| Bịa | Data-test hoặc endpoint không tồn tại |
| Cấu trúc | Bỏ qua page object, viết locator thẳng trong test |
| Kiến thức nghiệp vụ | Không biết quy tắc riêng, ví dụ ô đính kèm của form liên hệ Toolshop chỉ nhận tệp rỗng (0 byte); tệp có nội dung bị báo `File should be empty.` |

### 5.3 Giới hạn và rủi ro

- AI không biết nghiệp vụ và dữ liệu test của nhóm. Nó viết test "xanh" mà không chứng minh gì.
- Không dán mật khẩu, token, khoá thật vào AI.
- Code AI viết phải được soát như code của người: chạy cả trên PROD lẫn BUGGY trước khi tin.

Cách làm cho đồ án: commit bản AI sinh ra nguyên vẹn, soát, sửa, commit lần hai. Trong README ghi bảng: AI viết gì, sai ở đâu, em sửa thế nào và vì sao.

## 6. Lỗi thường gặp

| Gặp | Nguyên nhân | Sửa |
|---|---|---|
| Terminal 2 vẫn chạy PROD | Đặt biến bằng `set` (cmd) trong PowerShell, hoặc quên `export` | PowerShell dùng `$env:TEN="..."`; bash dùng `export TEN=...` |
| Mọi test đỏ trên BUGGY ở bước mở trang | Quên `ROUTE_PREFIX=/#` | Đặt thêm biến này |
| `AttributeError: 'HomePage' object has no attribute 'price_slider_max'` | Chưa khai báo locator thanh trượt | Thêm vào `HomePage.__init__` (dòng TODO B2/B4) |
| Bệnh nhân 2 "chữa" bằng `sleep(2)` | Vẫn chờ theo đồng hồ, chỉ ít đỏ hơn | Chờ phản hồi + `sorting_completed`. Đề trừ 0,25 điểm mỗi `sleep` |
| Siết xong test đỏ cả trên PROD | Chữ mong đợi gõ sai (thiếu dấu chấm cuối, sai hoa thường) | Copy đúng chữ từ PROD |
| Siết xong vẫn xanh trên BUGGY | Assertion vẫn chưa chạm chỗ sai | Hỏi lại "nếu sai thì test có đỏ không?" |

## 7. Đếm lại và tự kiểm tra

Cuối buổi:

```bash
for i in 1 2 3; do pytest clinic -q -n 2; done    # 6 passed cả 3 lần
pytest tests/buoi4 -v                              # terminal PROD: xanh
pytest tests/buoi4 -v                              # terminal BUGGY: 6 test siết đỏ, test f xanh
grep -rnE "^\s*time\.sleep\(|\.wait_for_timeout\(" clinic tests pages   # không in gì
```

Câu hỏi tự kiểm tra:

1. `inner_text()` và `expect(...).to_have_text()` khác nhau ở đâu?
2. Kể 3 điều Playwright chờ trước khi bấm một nút.
3. Chạy song song làm tăng test chập chờn qua những cơ chế nào?
4. Chạy lại test bị đỏ có chữa được flaky không? Nó có thể che giấu điều gì?
5. Một test đỏ trên BUGGY vì trang đăng nhập trắng. Đó là lỗi thật hay khác môi trường? Em kiểm chứng thế nào?
6. Chọn một test của nhóm em đang xanh trên BUGGY. Assertion nào có thể siết chặt hơn?
7. CI xanh nhưng người dùng vẫn báo lỗi. Em rà soát từ đâu?

## 8. Liên hệ đồ án

- Đề mục 3.11 Flaky test, 3.12 Regression trên BUGGY (1,5 điểm, cao nhất), 3.13 Cách tính lỗi, mục 6 Sử dụng AI.
- Câu vấn đáp 11, 13, 14, 15, 16.
- Bài về nhà (Sprint 3): `docs/sprint-3.md` trong repo lớp.

## 9. Đọc thêm

- Gỡ lỗi: https://playwright.dev/python/docs/debug
- Trace Viewer: https://playwright.dev/python/docs/trace-viewer
- Auto-waiting: https://playwright.dev/python/docs/actionability
- Playwright MCP: https://github.com/microsoft/playwright-mcp
- pytest-rerunfailures: https://pypi.org/project/pytest-rerunfailures/
