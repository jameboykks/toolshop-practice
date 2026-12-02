# Câu hỏi vấn đáp đồ án Automation Testing

Ngân hàng câu hỏi cho buổi vấn đáp: 16 câu trong đề (mục 7) và câu hỏi cuối mỗi buổi học (slide quiz và phần "Tự kiểm tra" của bài đọc), kèm ý trả lời mong đợi. Nhãn ở mỗi câu ghi buổi và mục bài đọc để ôn.

Bấm vào dòng **Ý trả lời mong đợi** / **Đáp án** dưới mỗi câu để mở đáp án. Bản HTML (có nút hiện / ẩn mọi đáp án): tải [cau-hoi-van-dap.html](cau-hoi-van-dap.html) (nút Download raw file), mở bằng trình duyệt.

## Phần A. 16 câu vấn đáp trong đề (mục 7)

### Playwright và Pytest

**A1. Playwright giao tiếp với trình duyệt thế nào, khác gì WebDriver?**

Ôn: Ch.1 - 4

<details><summary>Ý trả lời mong đợi</summary>

- Playwright giữ một kết nối mở tới trình duyệt và gửi lệnh qua giao thức riêng của trình duyệt (với Chromium là Chrome DevTools Protocol). WebDriver gửi từng lệnh HTTP qua một chương trình trung gian (chromedriver, geckodriver).
- Hệ quả: nhanh hơn; nghe được sự kiện của trang (request mạng, console), nên làm được `page.route`, `expect_response`; tự chờ phần tử ngay trong thư viện.
- Playwright mở nhiều context (phiên độc lập) trong một trình duyệt, rẻ hơn mở nhiều trình duyệt.

</details>

**A2. Auto-wait chờ những điều kiện gì trước khi thao tác?**

Ôn: Buổi 4, mục 1.2

<details><summary>Ý trả lời mong đợi</summary>

- Trước khi bấm: phần tử có trong trang, hiển thị, đứng yên (không đang chuyển động), không bị phần tử khác che, được bật (không disabled). Khi gõ còn chờ ô cho phép nhập.
- `expect(...)` thử lại đến khi đúng hoặc hết thời gian chờ (repo đặt 15 giây).
- Không chờ: `inner_text()`, `all_inner_texts()`, `count()`, `is_visible()`.

</details>

**A3. Phân biệt browser, context, page; vì sao mỗi test nên có context riêng?**

Ôn: Buổi 2, mục 8.1

<details><summary>Ý trả lời mong đợi</summary>

- Browser: một tiến trình trình duyệt. Context: một phiên độc lập, cookie và localStorage riêng, giống cửa sổ ẩn danh. Page: một tab trong context.
- Mỗi test một context để không để lại giỏ hàng, phiên đăng nhập cho test khác: test độc lập, chạy riêng hay song song đều được. Tạo context chỉ mất vài mili giây.

</details>

**A4. Các scope của fixture; nhóm dùng scope nào, vì sao?**

Ôn: Buổi 2, mục 6.2; Đề mục 3.4

<details><summary>Ý trả lời mong đợi</summary>

- `function` (mặc định): tạo lại mỗi test, cho thứ cần cách ly (page, giỏ hàng). `module`: mỗi file. `session`: một lần cho cả phiên chạy, cho thứ đắt và chỉ đọc (API context, tài khoản, token, storage state).
- Repo mẫu: `api`, `test_user`, `auth_token`, `auth_state` là session; `logged_in_page`, `new_cart` là function.
- Chạy `-n 4`: fixture session chạy một lần mỗi worker, tức 4 lần.

</details>

**A5. assert của Python khác expect() của Playwright ở đâu?**

Ôn: Buổi 4, mục 1.2; Buổi 1, B1.2

<details><summary>Ý trả lời mong đợi</summary>

- `assert` kiểm một lần, ngay lúc chạy tới dòng đó. `expect` thử lại đến khi đúng hoặc hết thời gian chờ.
- Thông báo lỗi của `expect` ghi locator, giá trị mong đợi, giá trị thực tế (`Actual value`).
- Dùng `assert` cho giá trị đã có sẵn trong Python (phản hồi API, danh sách đã đọc xong); dùng `expect` cho thứ trên trang.
- Ví dụ: `assert home.product_names.count() == 0` có thể sai vì `count()` đếm ngay; `expect(home.product_names).to_have_count(0)` thì chờ.

</details>

### Thiết kế bộ kiểm thử

**A6. Vì sao Page Object không chứa assertion? Thiết kế BasePage của nhóm ra sao?**

Ôn: Buổi 1, mục 3 - 4; Đề mục 3.1

<details><summary>Ý trả lời mong đợi</summary>

- Page object mô tả trang (locator, hành động); test quyết định thế nào là đúng. Cùng một trang, test khác nhau mong đợi khác nhau: test thêm vào giỏ mong thông báo thành công, test lỗi mong thông báo lỗi. Assert trong page object thì không viết được test thứ hai.
- Chờ để đồng bộ (ví dụ `HomePage.open()` chờ danh sách đầu tiên về) không phải assert: nó không phán đúng sai.
- BasePage: phần chung mọi trang (header, giỏ hàng, toast), `open()` ghép `ROUTE_PREFIX` với `path`, các hàm đi tới trang khác trả về page object.

</details>

**A7. Vì sao ưu tiên data-test hơn CSS class? Nếu website đổi toàn bộ CSS class, nhóm phải sửa bao nhiêu chỗ?**

Ôn: Buổi 1, mục 6 và 8

<details><summary>Ý trả lời mong đợi</summary>

- CSS class phục vụ giao diện, đổi khi đổi kiểu dáng. `data-test` sinh ra cho kiểm thử, ổn định. Thứ tự ưu tiên của đề: test id, role, label / placeholder, CSS, hạn chế XPath.
- Đổi toàn bộ CSS class mà giữ data-test: **0 chỗ**.
- Đổi một data-test (ví dụ `product-name`): chỉ các dòng trong `pages/`, ở repo mẫu là 2 dòng, 0 dòng trong test. Chứng minh: `grep -rn "product-name" pages/ tests/`.

</details>

**A8. storage_state tiết kiệm gì và có rủi ro gì? Vì sao test ghi dữ liệu phải dùng tài khoản riêng?**

Ôn: Buổi 2, mục 8.2 và 6.1; Đề mục 2, 3.4

<details><summary>Ý trả lời mong đợi</summary>

- Đăng nhập qua giao diện một lần mỗi phiên, lưu cookie và localStorage ra file; mỗi test mở context mới từ file đó: tiết kiệm một lần đăng nhập cho mỗi test.
- Rủi ro: token hết hạn giữa phiên; file chứa token không được commit.
- Tài khoản mẫu cả lớp dùng chung: test ghi dữ liệu (giỏ hàng, hồ sơ) trên đó làm kết quả phụ thuộc người khác, chập chờn. Đăng nhập sai nhiều lần làm khoá tài khoản cho cả lớp (PROD khoá sau 3 lần sai).

</details>

**A9. BDD mang lại lợi ích gì và phải đánh đổi gì?**

Ôn: Buổi 3, mục 1 và 3.4; Đề mục 3.7

<details><summary>Ý trả lời mong đợi</summary>

- Được: Product Owner, Dev, Tester hiểu giống nhau (Three Amigos); kịch bản là tài liệu luôn đúng vì nó chạy được; một kịch bản nhiều dòng dữ liệu (`Scenario Outline` + `Examples`).
- Mất: thêm một tầng gián tiếp giữa yêu cầu và code; kho step phình to, khó tìm, dễ trùng; dễ thành "Gherkin hoá từng cú click".
- Vì vậy đề chỉ yêu cầu một luồng nghiệp vụ viết BDD.

</details>

**A10. Khi nào nên kiểm thử qua API thay vì giao diện?**

Ôn: Buổi 2, mục 1; Đề mục 3.5

<details><summary>Ý trả lời mong đợi</summary>

- Kiểm logic, mã lỗi, phân quyền, cấu trúc dữ liệu: ví dụ 401 khi không có token, 422 khi form đăng ký rỗng, mật khẩu từng bị lộ bị từ chối.
- Chuẩn bị dữ liệu cho test giao diện: tạo tài khoản, giỏ hàng, lấy token rồi tiêm vào trình duyệt.
- Giá trị lâu dài là ổn định và cô lập logic, không phải tốc độ: đo trên Toolshop, có ngày test API chậm hơn test giao diện (site công cộng).

</details>

**A11. Chọn một lỗi trong BUG_REPORT.md: assertion nào bắt được lỗi đó, vì sao assertion lỏng hơn sẽ bỏ sót?**

Ôn: Buổi 4, mục 4.4 - 4.5; Đề mục 3.12 - 3.13

<details><summary>Ý trả lời mong đợi</summary>

- Ví dụ giá dòng trong giỏ trên BUGGY là 0: `assert cart.line_totals() == [pytest.approx(unit * 2)]` bắt được (pytest in `unit 14.15, lines [0.0]`). Assertion lỏng `assert cart.total_value() > 0` vẫn xanh trên BUGGY.
- Ví dụ thông báo thêm vào giỏ: `to_have_text("Product added to shopping cart.")` bắt được thông báo lỗi; `to_be_visible()` thì thông báo nào hiện cũng xanh.
- Câu hỏi để siết: nếu hệ thống trả sai, test có đỏ không? Kiểm nội dung hay chỉ "hiện ra"? Kiểm từng dòng hay chỉ tổng?

</details>

### CI/CD và flaky test

**A12. Vì sao cần fail-fast: false và tên artifact riêng cho từng trình duyệt?**

Ôn: Buổi 3, mục 4.2; Đề mục 3.9 - 3.10

<details><summary>Ý trả lời mong đợi</summary>

- `fail-fast: false`: một trình duyệt đỏ không huỷ các trình duyệt khác đang chạy, giữ đủ kết quả để so (lỗi chỉ ở WebKit hay ở cả ba?).
- Tên riêng (`report-${{ matrix.browser }}`): 3 job cùng tên `report` thì bước upload báo trùng tên, mất báo cáo.
- Kèm `if: always()`: bước upload chạy cả khi test đỏ, đúng lúc cần báo cáo nhất.

</details>

**A13. Một test chỉ lỗi trên WebKit: chẩn đoán theo trình tự nào?**

Ôn: Buổi 4, mục 2; Buổi 3, mục 6

<details><summary>Ý trả lời mong đợi</summary>

- Đọc lỗi ở bước Run tests của job `test (webkit)`: sai giá trị hay timeout?
- Tải artifact `report-webkit`, mở `report.html`, mở trace của test đỏ.
- So với cùng test trên Chromium: bước nào khác, thời gian chờ, phần tử, request mạng.
- Tái hiện ở máy: `pytest -k <tên> --browser webkit --headed --slowmo 500`.
- Phân loại: lỗi test (chờ chưa đúng sự kiện), lỗi môi trường, hay lỗi ứng dụng trên WebKit.

</details>

**A14. Chạy song song làm tăng flaky test qua những cơ chế nào? Nhóm chọn số tiến trình trong CI ra sao, vì sao?**

Ôn: Buổi 4, mục 1.4; Buổi 2, mục 9; Đề mục 3.11

<details><summary>Ý trả lời mong đợi</summary>

- Máy bận hơn, mọi thứ chậm hơn, lộ race condition. Ví dụ thật trên Toolshop: danh sách trang chủ về muộn ghi đè kết quả tìm kiếm.
- Test phụ thuộc thứ tự bị tách sang worker khác (phòng khám, bệnh nhân 3: URL `/carts/None`).
- Fixture session chạy mỗi worker một lần: dữ liệu cố định trùng nhau (email đã tồn tại, 409).
- Nhiều luồng cùng sửa dữ liệu dùng chung.
- CI dùng `-n 2`: máy GitHub có 2 nhân, Toolshop trong job cũng cần CPU; nhiều luồng hơn tự tạo test chập chờn.

</details>

**A15. Retry có giải quyết được flaky test không, có thể che giấu điều gì?**

Ôn: Buổi 4, mục 1.5

<details><summary>Ý trả lời mong đợi</summary>

- Không. `--reruns 1` chỉ giúp chịu một lần mạng chập chờn.
- Che giấu: race condition thật của ứng dụng, test phụ thuộc thứ tự, dữ liệu dùng chung bị sửa.
- Test lần nào cũng cần chạy lại mới xanh là đang có lỗi, của test hoặc của ứng dụng.

</details>

**A16. CI xanh nhưng người dùng vẫn báo lỗi: rà soát từ đâu?**

Ôn: Buổi 4, mục 4.4

<details><summary>Ý trả lời mong đợi</summary>

- Có test nào chạm chức năng đó không? Nếu có, assertion có đủ chặt không (ví dụ 7 test lỏng xanh trên cả BUGGY)?
- Dữ liệu và môi trường test có giống người dùng không (CI dùng Toolshop tự dựng, dữ liệu mẫu)?
- Trình duyệt, thiết bị của người dùng có nằm trong ma trận không?
- Test có bị skip, bị rerun che đi không?
- Viết test tái hiện lỗi đó trước, thấy đỏ, rồi mới sửa.

</details>

## Phần B. Câu hỏi cuối mỗi buổi

### Buổi 1 (04/11): Page Object Model

**Q1.1. Vì sao locator đặt trong `__init__` mà không đặt trong từng hàm?**

Ôn: Quiz; A6, A7

<details><summary>Đáp án</summary>

Khai báo một chỗ, đổi một chỗ. Locator của Playwright "lười": chưa tìm gì cho tới khi gọi `click`, `fill`, `expect`, nên khai báo hết trong `__init__` không tốn gì và không bị cũ.

</details>

**Q1.2. Hành động nào nên trả về `self`, hành động nào trả về page object khác?**

Ôn: Quiz; Tự kiểm tra; A6

<details><summary>Đáp án</summary>

Ở lại trang thì trả về `self` (`search`, `add_to_cart`, `login`); sang trang khác thì trả về page object của trang đó (`open_product` trả về ProductPage, `go_to_cart` trả về CartPage). Nhờ vậy viết được chuỗi và test đọc như kịch bản.

</details>

**Q1.3. Toolshop đổi `product-name` (hoặc đổi toàn bộ CSS class, giữ data-test): bộ test sửa mấy chỗ? Chứng minh bằng grep.**

Ôn: Quiz; Tự kiểm tra; A7

<details><summary>Đáp án</summary>

Đổi `product-name`: 2 dòng trong `pages/`, 0 dòng trong test (`grep -rn "product-name" pages/ tests/buoi1/test_b1_pom.py` ra 2 dòng; bản "mì ống" ban đầu có 9 dòng code). Đổi CSS class giữ data-test: 0 chỗ.

</details>

**Q1.4. Một ví dụ trên Toolshop cho thấy vì sao page object không nên chứa assertion.**

Ôn: Tự kiểm tra; A6

<details><summary>Đáp án</summary>

Nếu `add_to_cart()` tự kiểm thông báo "Product added to shopping cart." thì không viết được test kiểm trường hợp thêm vào giỏ báo lỗi, và trên BUGGY nó đỏ ở page object chứ không ở test, khó đọc. Page object chỉ làm thao tác; test quyết định thế nào là đúng.

</details>

**Q1.5. Vì sao `HomePage.open()` được phép chờ mà vẫn không vi phạm quy tắc "không assert trong page object"?**

Ôn: Tự kiểm tra; A6, A14

<details><summary>Đáp án</summary>

Chờ phản hồi danh sách đầu tiên là đồng bộ, không phán đúng sai: nó chỉ đợi trang sẵn sàng (tránh race condition danh sách trang chủ ghi đè kết quả tìm). Assertion là kiểm hệ thống làm đúng hay sai, việc đó thuộc về test.

</details>

### Buổi 2 (11/11): API, chặn và giả lập mạng

**Q2.1. `assert response.ok` và `assert response.status == 201` khác nhau thế nào?**

Ôn: Tự kiểm tra; A10

<details><summary>Đáp án</summary>

`ok` đúng với mọi mã 2xx; `== 201` chỉ đúng với 201. Biết rõ mã (tạo mới là 201) thì kiểm mã cụ thể, chặt hơn, bắt được lỗi server trả sai mã.

</details>

**Q2.2. Vì sao test API của nhóm không nên kiểm `total == 50`?**

Ôn: Quiz; Tự kiểm tra; A11

<details><summary>Đáp án</summary>

PROD có 50 sản phẩm, BUGGY 26, và site dùng chung còn đổi theo ngày. Test đó đỏ trên BUGGY mà hệ thống không sai, không được tính lỗi. Kiểm cấu trúc và hành vi, không kiểm con số.

</details>

**Q2.3. Chạy `pytest -n 4`, fixture `test_user` chạy mấy lần? Vì sao email phải ngẫu nhiên?**

Ôn: Tự kiểm tra; A4, A14

<details><summary>Đáp án</summary>

4 lần, mỗi worker là một phiên pytest riêng. Email cố định thì worker thứ hai nhận 409 "A customer with this email address already exists."

</details>

**Q2.4. Vì sao route phải đăng ký trước khi mở trang?**

Ôn: Quiz; Tự kiểm tra

<details><summary>Đáp án</summary>

Route chỉ chặn request gửi đi sau khi nó có mặt. Mở trang rồi thì request tải trang đã đi. Test chặn ảnh nên ghi lại URL bị chặn và kiểm danh sách không rỗng, để chứng minh route chạy thật.

</details>

**Q2.5. Glob `**/products?*` có bắt được request tải danh sách sản phẩm trên PROD không?**

Ôn: Tự kiểm tra

<details><summary>Đáp án</summary>

Không. PROD tải bằng `QUERY /products`, điều kiện nằm trong thân request, URL không có dấu `?`. Repo dùng regex `/products(\?.*)?$` bắt được cả PROD lẫn BUGGY (`GET /products?...`), và nhờ `$` không bắt nhầm `/products/search`.

</details>

**Q2.6. `storage_state` tiết kiệm được gì, và có rủi ro gì?**

Ôn: Tự kiểm tra; A8

<details><summary>Đáp án</summary>

Tiết kiệm một lần đăng nhập cho mỗi test. Rủi ro: token hết hạn giữa phiên; file chứa token không được commit.

</details>

**Q2.7. Kể hai tình huống nên kiểm thử qua API thay vì qua giao diện.**

Ôn: Tự kiểm tra; A10

<details><summary>Đáp án</summary>

Kiểm logic, mã lỗi, phân quyền (401 khi không token, 422 khi form rỗng); chuẩn bị dữ liệu nhanh cho test giao diện (tạo tài khoản, giỏ hàng, lấy token).

</details>

**Q2.8. Test GitHub đỏ vì "rate limit exceeded": lỗi của ai? Vì sao không kiểm số sao cố định?**

Ôn: Quiz; Tự kiểm tra

<details><summary>Đáp án</summary>

Không phải lỗi test: giới hạn của hệ thống bên ngoài (60 lượt mỗi giờ cho cả IP khi không có token); sửa bằng token cá nhân. Số sao đổi mỗi ngày, kiểm con số thì test đỏ dù GitHub không sai: kiểm kiểu và dấu.

</details>

### Buổi 3 (18/11): BDD và GitHub Actions

**Q3.1. `Scenario Outline` khác `Scenario` ở đâu? `search.feature` sinh ra mấy test?**

Ôn: Tự kiểm tra; A9

<details><summary>Đáp án</summary>

Scenario Outline chạy một kịch bản nhiều lần, mỗi dòng `Examples` một lần, `<keyword>` được thay bằng giá trị trong bảng. `search.feature` sinh 4 test: 3 dòng Examples cộng 1 Scenario thường.

</details>

**Q3.2. `target_fixture` dùng để làm gì?**

Ôn: Quiz; Tự kiểm tra; A9

<details><summary>Đáp án</summary>

Biến giá trị một bước trả về thành fixture cho các bước sau. Ví dụ bước mở sản phẩm trả về ProductPage tên `product_page`; bước thêm vào giỏ nhận `product_page` và trả về đơn giá `unit_price` cho bước so giá. Quên thì báo `fixture 'product_page' not found`.

</details>

**Q3.3. Vì sao step definition không nên chứa locator mới?**

Ôn: Tự kiểm tra; A6, A7

<details><summary>Đáp án</summary>

Locator chỉ nằm một chỗ trong `pages/`; giao diện đổi thì sửa page object, không sửa từng step. Step chỉ diễn đạt nghiệp vụ và gọi page object.

</details>

**Q3.4. Vì sao `fail-fast: false` và tên artifact riêng cho từng trình duyệt?**

Ôn: Quiz; Tự kiểm tra; A12

<details><summary>Đáp án</summary>

Một trình duyệt đỏ không huỷ hai trình duyệt kia, giữ đủ thông tin để so. 3 job cùng tên artifact thì bước upload báo trùng.

</details>

**Q3.5. Bỏ `if: always()` ở bước upload thì chuyện gì xảy ra khi có test đỏ?**

Ôn: Tự kiểm tra; A12

<details><summary>Đáp án</summary>

Bước upload bị bỏ qua khi bước test đỏ, mất báo cáo và trace đúng lúc cần nhất.

</details>

**Q3.6. Vì sao CI không test thẳng vào practicesoftwaretesting.com?**

Ôn: Quiz; Tự kiểm tra

<details><summary>Đáp án</summary>

Cloudflare chặn trình duyệt chạy trên máy của GitHub (thử ngày 02/11: 41/59 test Chromium đỏ vì trang kiểm tra bot). Ngoài ra dữ liệu dùng chung làm kết quả không lặp lại được. Mỗi job CI tự dựng Toolshop bằng Docker, dữ liệu sạch mỗi lần.

</details>

**Q3.7. Một test chỉ đỏ trên WebKit: em mở những gì, theo thứ tự nào?**

Ôn: Tự kiểm tra; A13

<details><summary>Đáp án</summary>

Job `test (webkit)`, bước Run tests đọc lỗi; tải artifact `report-webkit`, mở `report.html`; mở trace của test đỏ; so với cùng test trên Chromium; tái hiện ở máy với `--browser webkit --headed`.

</details>

### Buổi 4 (25/11): Flaky, gỡ lỗi, BUGGY, AI

**Q4.1. `inner_text()` và `expect(...).to_have_text()` khác nhau ở đâu?**

Ôn: Quiz; Tự kiểm tra; A2, A5

<details><summary>Đáp án</summary>

Cái đầu đọc ngay một lần; cái sau thử lại đến khi đúng hoặc hết thời gian chờ (15 giây trong repo).

</details>

**Q4.2. Kể 3 điều Playwright chờ trước khi bấm một nút.**

Ôn: Tự kiểm tra; A2

<details><summary>Đáp án</summary>

Có trong trang, hiển thị, đứng yên, không bị che, được bật (chọn 3).

</details>

**Q4.3. Chạy song song làm tăng test chập chờn qua những cơ chế nào?**

Ôn: Tự kiểm tra; A14

<details><summary>Đáp án</summary>

Máy bận lộ race condition (danh sách trang chủ ghi đè kết quả tìm); test phụ thuộc thứ tự bị tách worker (bệnh nhân 3); dữ liệu cố định trùng nhau (bệnh nhân 4); nhiều luồng cùng sửa dữ liệu dùng chung.

</details>

**Q4.4. Chạy lại test đỏ có chữa được flaky không? Nó che giấu điều gì?**

Ôn: Quiz; Tự kiểm tra; A15

<details><summary>Đáp án</summary>

Không. Che giấu race condition thật, test phụ thuộc thứ tự, dữ liệu dùng chung bị sửa.

</details>

**Q4.5. Một lỗi làm 4 test đỏ thì tính mấy lỗi?**

Ôn: Quiz; A11

<details><summary>Đáp án</summary>

1 lỗi (đề mục 3.13).

</details>

**Q4.6. Test đỏ trên BUGGY vì trang đăng nhập trắng: lỗi thật hay khác môi trường? Kiểm chứng thế nào?**

Ôn: Tự kiểm tra; A11

<details><summary>Đáp án</summary>

Chưa biết. Kiểm `ROUTE_PREFIX=/#` đã đặt chưa: thiếu thì BUGGY không có trang `/auth/login`, đó là khác môi trường (thử ngày 24/11: chỉ đúng test đăng nhập đỏ, `TimeoutError` ở nút đăng nhập). Mở trace xem URL; mở bằng tay `/#/auth/login` trên BUGGY.

</details>

**Q4.7. Một test đang xanh trên BUGGY. Làm sao biết assertion có thể siết chặt hơn, và siết theo hướng nào?**

Ôn: Tự kiểm tra; A11

<details><summary>Đáp án</summary>

Hỏi: nếu hệ thống trả sai, test có đỏ không? Hướng siết: kiểm nội dung thay vì "hiện ra"; kiểm từng dòng thay vì tổng; hỏi API (`total`, `per_page`) để suy ra giao diện phải có gì thay vì đếm con số cố định.

</details>

**Q4.8. CI xanh nhưng người dùng vẫn báo lỗi: rà soát từ đâu?**

Ôn: Tự kiểm tra; A16

<details><summary>Đáp án</summary>

Có test chạm chức năng đó không, assertion có đủ chặt không, dữ liệu và môi trường test có giống người dùng không, trình duyệt của người dùng có trong ma trận không, có test bị skip hay rerun che đi không.

</details>

---

Soạn ngày 25/11/2026 từ đề đồ án (mục 7), slide quiz và phần "Tự kiểm tra" trong 4 bài đọc. Câu A1 thuộc Ch.1 - 4; các câu còn lại có trong 4 buổi Ch.5 - 8 (nhãn ở mỗi câu ghi buổi và mục bài đọc để ôn).
