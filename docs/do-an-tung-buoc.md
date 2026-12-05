# Đồ án cuối kỳ - làm từng bước đến điểm tối đa

Hướng dẫn này đi theo đúng **đề v4** (file "Yêu cầu đồ án cuối kỳ" cô Nga gửi), từng mục một. Mỗi bước ghi: đề yêu cầu gì, làm gì, gõ lệnh gì, và thấy gì là đạt.

Các bước này đã được làm trọn trên một repo nhóm mẫu ngày 01/12/2026: cả bộ 37 test xanh trên PROD, CI xanh cả 3 trình duyệt; chạy nguyên bộ trên BUGGY bắt được 9 lỗi thật (đủ 1,5 điểm tiêu chí 9 khi có từ 5 lỗi).

Làm trong **repo nhóm** (`toolshop-automation-<tên nhóm>`). Code bài giải các buổi lấy từ **repo thực hành** (`toolshop-practice` của em) rồi chép sang.

## 0. Bản đồ điểm

Điểm nhóm (8,0):

| # | Tiêu chí | Điểm | Đủ điểm khi | Bước |
|---|---|---|---|---|
| 1 | Page Object | 1,0 | Mỗi trang một lớp, có `BasePage`, locator là thuộc tính, không assert trong `pages/`, `data-test` đặt trong `conftest.py` | 2 |
| 2 | Test giao diện | 1,5 | Từ 12 test, đủ 6 nhóm chức năng, có test thanh trượt, tải tệp lên, tab mới | 3 |
| 3 | Data-driven và fixture | 0,5 | 2 test `parametrize` (1 đọc file JSON/CSV); 2 scope; `storage_state`; 3 marker | 4 |
| 4 | Test API | 1,0 | Từ 5 test bằng `APIRequestContext`: 2 phương thức, 1 lỗi 4xx, 1 kiểm cấu trúc JSON, 1 có token | 5 |
| 5 | Route / Mocking | 0,5 | 1 test chặn tài nguyên, 1 test giả lập phản hồi và kiểm giao diện | 6 |
| 6 | BDD | 0,5 | 1 luồng nghiệp vụ, có `Scenario Outline` + `Examples`, step gọi page object | 7 |
| 7 | Git / GitHub | 0,5 | Repo công khai, `.gitignore` đúng, `main` được bảo vệ, từ 3 Pull Request đã merge có mô tả và kết quả CI, ai cũng có commit | 8 |
| 8 | CI/CD và artifact | 1,0 | 3 trigger, 3 trình duyệt, `fail-fast: false`, báo cáo HTML, trace, artifact riêng từng trình duyệt, rerun, giới hạn tiến trình | 9 |
| 9 | Regression trên BUGGY | 1,5 | Job BUGGY, `docs/BUG_REPORT.md` có **từ 5 lỗi thật** | 10 |

Điểm vấn đáp cá nhân (2,0): trả lời câu hỏi về thiết kế và khái niệm (đề mục 7). Xem bước 13.

Điểm trừ (bước 12 có lệnh kiểm từng cái):

| Vi phạm | Trừ |
|---|---|
| URL viết cứng trong code | 1,0 cả nhóm |
| Commit `test-results/`, `.venv/`, `__pycache__/` | 0,5 cả nhóm |
| `time.sleep()` | 0,25 mỗi lần, tối đa 1,0 |
| Đổi mật khẩu tài khoản dùng chung | 1,0 cả nhóm |

## 1. Chuẩn bị (10 phút)

### 1.1 Lấy bài giải buổi 1 - 4 về repo thực hành

Bài giải cả 4 buổi đã có trên nhánh `bai-giai` của repo lớp. Trong thư mục **repo thực hành**:

```bash
git remote add lop https://github.com/jameboykks/toolshop-practice.git   # chỉ làm lần đầu, báo "already exists" thì bỏ qua
git fetch lop
git checkout lop/bai-giai -- pages tests clinic data .github/workflows/ci.yml
pytest tests/buoi1 tests/buoi3 tests/buoi4 -n 4        # xanh hết
```

Bản em tự làm vẫn nằm trong lịch sử commit. Muốn so: `git diff HEAD -- tests`.

### 1.2 Mở repo nhóm, tạo nhánh

```bash
cd <thư mục repo nhóm>
git checkout main
git pull
git checkout -b feature/<tên-em>-hoan-thien
source .venv/bin/activate                 # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -n 4                               # xem nhóm đang có gì, xanh bao nhiêu
```

### 1.3 Hình dạng repo nhóm khi xong (đề mục 4)

```
.github/workflows/ci.yml
.github/PULL_REQUEST_TEMPLATE.md
pages/          base_page.py home_page.py product_page.py cart_page.py login_page.py contact_page.py account_page.py
tests/ui/       test_search.py test_filter.py test_product.py test_cart.py test_auth.py
                test_contact_account.py test_navigation.py test_network.py
tests/api/      test_products_api.py test_users_api.py test_carts_api.py
tests/bdd/      features/shopping.feature  test_shopping_bdd.py
data/           search_keywords.json
docs/           BUG_REPORT.md  screenshots/
toolshop/       docker-compose.yml nginx.conf start.sh
conftest.py  pytest.ini  requirements.txt  .gitignore  .env.example  README.md
```

Tên file test trong `tests/ui/` chỉ là gợi ý, nhóm đặt khác được. Tên **hàm** test phải theo quy tắc của đề: `test_<chức_năng>_<kịch_bản>_<kết_quả_mong_đợi>`.

## 2. Page Object (tiêu chí 1, đề mục 3.1)

### 2.1 Kiểm khung có sẵn

`conftest.py` và `pages/` chép ở Sprint 1 đã đúng luật. Kiểm 3 điều:

```bash
grep -n "set_test_id_attribute" conftest.py     # phải thấy 1 dòng, trong fixture autouse scope session
grep -n "test_id" pytest.ini                    # KHÔNG in gì (đề: pytest.ini không có tuỳ chọn này)
grep -rnE "expect\(|assert " pages/             # KHÔNG in gì (không assert trong page object)
```

Windows PowerShell: `Select-String -Path conftest.py -Pattern "set_test_id_attribute"`, `Select-String -Path pytest.ini -Pattern "test_id"`, `Select-String -Path pages\*.py -Pattern "expect\(|assert "`.

### 2.2 Thêm locator và hàm mới vào `HomePage`

Bước 3 cần bộ lọc, thanh trượt, phân trang và link mở tab mới. Mở `pages/home_page.py` của repo nhóm.

**(a)** Trong `__init__`, ngay dưới dòng `self.product_prices = ...`, thêm (nếu có dòng `# TODO B2/B4` thì thay dòng đó):

```python
        # Filters and slider (spec 3.2)
        self.filter_completed = page.get_by_test_id("filter_completed")
        self.price_slider_max = page.get_by_role("slider").nth(1)
        # Next page. PROD: <button data-test="pagination-next">. BUGGY: <li class="pagination-next"><a>
        # without data-test. Test id first, CSS as fallback, so the same page object works on both.
        self.pagination_next = page.get_by_test_id("pagination-next").or_(page.locator(".pagination-next a"))
        # Footer link that opens a new tab (spec 3.2). By role, not test id: the Toolshop used in CI
        # (Docker 2.5) has "GitHub repo" without data-test, the public site has "GitHub Source code...".
        self.footer_github = page.get_by_role("link", name=re.compile(r"^GitHub"))
```

Nút trang sau: trên BUGGY nút này **không có** `data-test="pagination-next"` (phân trang vẫn chạy bình thường). Chỉ dùng `get_by_test_id` thì test đỏ trên BUGGY mà không phải lỗi, nên dùng `.or_(...)` để có phương án dự phòng.

Link GitHub ở chân trang tìm theo **role**, không theo `data-test`: Toolshop chạy trong CI (Docker) là bản cũ, link này không có `data-test`. Dùng `get_by_test_id("footer-learn-github")` thì xanh trên máy nhưng đỏ cả 3 trình duyệt trên CI. Đúng thứ tự ưu tiên của đề: không có test id thì dùng role.

**(b)** Ngay trên hàm `def prices(self)`, thêm 4 hàm:

```python
    def filter_by_category(self, category: str):
        """Tick a category checkbox in the sidebar, e.g. "Hammer"."""
        self.page.get_by_label(category, exact=True).check()
        return self

    def lower_max_price(self, presses: int) -> list[str]:
        """Press PageDown on the right slider handle (each press = 20 dollars).

        Every press reloads the product list. Returns the product names of the last response,
        so the test can wait for the grid to show exactly those products.
        """
        self.price_slider_max.focus()
        for _ in range(presses):
            with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None) as last:
                self.page.keyboard.press("PageDown")
        return [p["name"] for p in last.value.json()["data"]]

    def go_to_next_page(self):
        """Click the next-page control and wait for the new product list."""
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            self.pagination_next.click()
        return self

    def open_github_in_new_tab(self):
        """Click the GitHub link in the footer and return the new tab (a Playwright Page)."""
        with self.page.context.expect_page() as new_tab:
            self.footer_github.click()
        return new_tab.value
```

`PRODUCT_LIST` đã khai báo ở đầu file (`re.compile(r"/products(\?.*)?$")`). Nếu file của nhóm chưa có, chép dòng đó từ `pages/home_page.py` của repo thực hành.

Thử nhanh: `python -c "import pages.home_page"` không báo lỗi là được.

## 3. Test giao diện (tiêu chí 2, đề mục 3.2)

Đề: từ 12 test, đủ 6 nhóm chức năng, và mỗi tình huống **thanh trượt, tải tệp lên, tab mới** có ít nhất 1 test. Tải tệp xuống là điểm cộng, không bắt buộc (điểm cuối tối đa vẫn là 10).

### 3.1 Bảng 17 test giao diện + 3 test route

Cột "Lấy từ" là bài giải trong repo thực hành (sau bước 1.1). Chép hàm sang file của repo nhóm, **đổi tên** cho đúng quy tắc, giữ docstring 3 ý.

| File repo nhóm | Tên hàm trong repo nhóm | Nhóm chức năng | Lấy từ |
|---|---|---|---|
| `tests/ui/test_search.py` | `test_search_keyword_shows_only_matching_products` | Danh sách, tìm kiếm | B1.1 `test_b1_1_...` |
| | `test_search_unknown_keyword_shows_no_results_message` | Danh sách, tìm kiếm | B1.2 |
| | `test_sort_by_price_orders_products` | Danh sách, tìm kiếm | B1.7 |
| | `test_catalogue_next_page_shows_other_products` | Danh sách, tìm kiếm | B4.4 `test_b4_f_home_lists_products` (bản mới trên `bai-giai`) |
| `tests/ui/test_filter.py` | `test_filter_category_hammer_shows_only_hammers` | Bộ lọc | **Mới, mục 3.2** |
| | `test_price_slider_max_20_shows_only_products_up_to_20` | Bộ lọc (**thanh trượt**) | **Mới, mục 3.2** |
| `tests/ui/test_product.py` | `test_product_add_quantity_three_updates_cart_badge` | Chi tiết sản phẩm | B1.3 |
| | `test_product_add_to_cart_shows_success_message` | Chi tiết sản phẩm | B4.4 `test_b4_a_...` |
| `tests/ui/test_cart.py` | `test_cart_line_price_equals_unit_price_times_quantity` | Giỏ hàng | B1.4 |
| | `test_cart_continue_shopping_returns_to_product_list` | Giỏ hàng | B1.6, **thêm 1 dòng chờ** (mục 3.4) |
| `tests/ui/test_auth.py` | `test_login_unknown_email_shows_invalid_credentials` | Xác thực | B1.5 `test_b1_5_login_wrong_password_shows_error` |
| | `test_login_empty_form_shows_required_errors` | Xác thực | B1.5 thứ hai |
| `tests/ui/test_contact_account.py` | `test_contact_empty_form_shows_required_errors` | Liên hệ | Test smoke số 4 của Sprint 1 |
| | `test_contact_attachment_with_content_is_rejected` | Liên hệ (**tải tệp lên**) | B4.6 `tests/buoi4/test_b4_ai_contact.py` |
| | `test_account_logged_in_user_sees_own_name` | Tài khoản | B2.12 `test_b2_12_logged_in_page_shows_user_menu` |
| `tests/ui/test_navigation.py` | `test_header_labels_are_spelled_correctly` | Điều hướng | B4.4 `test_b4_e_...` |
| | `test_footer_github_link_opens_in_new_tab` | Điều hướng (**tab mới**) | **Mới, mục 3.3** |
| `tests/ui/test_network.py` | 3 test route | Xem bước 6 | B2.7, B2.8, B2.9 |

Không tính 3 test route, phần giao diện có 17 test. Đề cần 12, thừa vẫn tốt hơn thiếu: một test đỏ vì site chậm không kéo nhóm xuống dưới 12.

Đầu mỗi file, gắn marker cho cả file:

```python
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui
```

Test quan trọng nhất (mỗi nhóm chức năng 1 test) gắn thêm `@pytest.mark.smoke` ngay trên `def`. Các test còn lại gắn `@pytest.mark.regression`.

### 3.2 Test mới: bộ lọc và thanh trượt

Tạo `tests/ui/test_filter.py`:

```python
"""UI - filters and the price slider (spec 3.2, group "bo loc", situation "thanh truot")."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_filter_category_hammer_shows_only_hammers(page):
    """Goal: the category filter narrows the grid.
    Precondition: none.
    Expected: after ticking "Hammer", every product name contains "hammer"."""
    home = HomePage(page).open().filter_by_category("Hammer")
    expect(home.filter_completed).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names, "the filter returned no products"
    assert all("hammer" in n.lower() for n in names), names


def test_price_slider_max_20_shows_only_products_up_to_20(page):
    """Goal: the price slider limits the maximum price.
    Precondition: none (the slider starts at 1 - 100).
    Expected: after 4 x PageDown the slider reads 20 and every price on the grid is <= 20."""
    home = HomePage(page).open()
    expected_names = home.lower_max_price(presses=4)
    expect(home.price_slider_max).to_have_attribute("aria-valuenow", "20")
    expect(home.product_names).to_have_text(expected_names)  # grid shows the last response
    prices = home.prices()
    assert prices and all(p <= 20 for p in prices), prices
```

Vì sao không kéo chuột: kéo thanh trượt bằng chuột phụ thuộc kích thước màn hình và trình duyệt. Phím `PageDown` mỗi lần giảm đúng 20 đô, chạy giống nhau trên Chromium, Firefox, WebKit. Đây là bệnh nhân 5 của phòng khám buổi 4.

```bash
pytest tests/ui/test_filter.py -v          # 2 passed
```

### 3.3 Test mới: tab mới

Tạo `tests/ui/test_navigation.py`:

```python
"""UI - header and footer (spec 3.2, situation "tab moi")."""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_header_labels_are_spelled_correctly(page):
    """Goal: the main controls carry the right labels.
    Precondition: none.
    Expected: the menu link reads "Contact" and the search button reads "Search"."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")


def test_footer_github_link_opens_in_new_tab(page):
    """Goal: an external link opens in a new tab and the shop stays open.
    Precondition: none.
    Expected: a second tab opens on the Toolshop GitHub repository, the first tab keeps the shop."""
    home = HomePage(page).open()
    github_tab = home.open_github_in_new_tab()
    expect(github_tab).to_have_url(re.compile(r"github\.com/testsmith-io/practice-software-testing"))
    expect(home.product_names.first).to_be_visible()
    github_tab.close()
```

`expect_page()` phải bọc **quanh** cú bấm (đã làm trong `open_github_in_new_tab`): bấm trước rồi mới chờ thì có thể lỡ mất sự kiện tab mới.

```bash
pytest tests/ui/test_navigation.py -v      # 2 passed
```

### 3.4 Test tải tệp lên, tài khoản, và một dòng phải thêm ở giỏ hàng

**Tải tệp lên.** Toolshop chỉ nhận tệp **rỗng** (0 byte). Test nên kiểm quy tắc đó: tệp có nội dung bị từ chối. Chép từ `tests/buoi4/test_b4_ai_contact.py` (bài giải B4.6) sang `tests/ui/test_contact_account.py`, sửa assertion cuối cho chặt hơn (đúng **một** lỗi, không phải "có chứa"):

```python
@pytest.mark.regression
def test_contact_attachment_with_content_is_rejected(page, tmp_path):
    """Goal: upload a file with the contact form; the rule "only empty files" is enforced.
    Precondition: a .txt file that contains text, all other fields valid (subject "Webmaster").
    Expected: exactly one error, "File should be empty."."""
    note = tmp_path / "note.txt"
    note.write_text("not empty")
    contact = ContactPage(page).open().fill_form("QA", "Bot", "qa@example.com", "webmaster", MESSAGE)
    contact.attach(note).submit()
    expect(contact.errors).to_have_text(["File should be empty."])
```

`MESSAGE` khai báo một lần ở đầu file: `MESSAGE = "Automated test message from our group, long enough to pass the validation rule."`

Không viết test gửi form thành công trên site công khai: mỗi lần chạy là một tin nhắn rác trên site cả thế giới dùng chung.

**Tài khoản.** Chép B2.12, đổi tên, dùng fixture `logged_in_page` (đây là phần `storage_state` của tiêu chí 3):

```python
@pytest.mark.regression
def test_account_logged_in_user_sees_own_name(logged_in_page):
    """Goal: reuse a saved login (storage_state, fixture auth_state in conftest.py).
    Precondition: the group's own account, logged in once per session.
    Expected: the account page opens with title "My account" and the menu shows "QA Bot"."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")
```

**Giỏ hàng, B1.6.** Bài giải B1.6 bấm "Add to cart" rồi mở giỏ ngay. Khi chạy song song, máy bận, giỏ chưa kịp có hàng, test đỏ lúc có lúc không (test chập chờn thật, đã gặp khi chạy `-n 4`). Thêm một dòng chờ badge:

```python
def test_cart_continue_shopping_returns_to_product_list(page):
    """Goal: the shopper can go back to the shop from the cart.
    Precondition: one product in the cart.
    Expected: after "Continue Shopping" the product grid is visible again."""
    product = HomePage(page).open().open_product("Hammer").add_to_cart()
    expect(product.cart_quantity).to_have_text("1")  # wait until the cart has the item, then open it
    cart = product.go_to_cart()
    expect(cart.product_titles.first).to_have_text("Hammer")
    cart.continue_shopping.click()
    expect(HomePage(page).product_names.first).to_be_visible()
```

### 3.5 Chạy và kiểm luật

```bash
pytest tests/ui -n 4                        # xanh hết
grep -rnE "get_by_|locator\(" tests/        # KHÔNG in gì: locator chỉ nằm trong pages/
```

Windows PowerShell: `Select-String -Path tests\*\*.py -Pattern "get_by_|locator\("`.

Đề yêu cầu mỗi test chạy độc lập: chạy thử 1 test bất kỳ một mình, ví dụ `pytest tests/ui/test_cart.py -k continue`, phải xanh.

## 4. Data-driven, fixture, marker (tiêu chí 3, đề mục 3.3 - 3.4)

| Đề yêu cầu | Repo nhóm có ở đâu |
|---|---|
| 2 test `parametrize` | `test_sort_by_price_orders_products` (2 kiểu sắp xếp), `test_protected_or_missing_resource_returns_4xx` (401, 404) |
| 1 test đọc file JSON/CSV | `test_search_api_returns_only_matching_names` đọc `data/search_keywords.json` (bước 5) |
| 2 scope | `conftest.py`: `api`, `test_user`, `auth_state` là `session`; `logged_in_page`, `new_cart` là `function` |
| Đăng nhập 1 lần, dùng lại `storage_state` | `auth_state` (session) lưu file; `logged_in_page` tạo context mới từ file đó; `test_account_logged_in_user_sees_own_name` dùng nó |
| 3 marker, chạy được `pytest -m smoke` | `pytest.ini`: `smoke`, `regression`, `ui`, `api`, `bdd` |

Kiểm:

```bash
pytest -m smoke                       # khoảng 5 - 7 test, xanh
pytest -m api --collect-only -q       # liệt kê test API
pytest --markers | head -8            # thấy smoke, regression, ui, api, bdd
```

Mở `pytest.ini`, dòng `markers` phải có đủ marker nhóm dùng. Dùng marker chưa khai báo thì pytest báo lỗi ngay (`--strict-markers`).

## 5. Test API (tiêu chí 4, đề mục 3.5)

Chép từ `tests/buoi2/test_b2_api.py`, đổi tên, chia 3 file:

| File repo nhóm | Hàm | Lấy từ | Đáp ứng đề |
|---|---|---|---|
| `tests/api/test_products_api.py` | `test_status_endpoint_returns_toolshop` | B2.1 | |
| | `test_products_first_page_has_pagination_and_product_shape` | B2.2 | Cấu trúc, kiểu dữ liệu JSON |
| | `test_search_api_returns_only_matching_names` | B2.3 | Đọc dữ liệu từ file JSON |
| | `test_protected_or_missing_resource_returns_4xx` | B2.4a | Lỗi 4xx |
| `tests/api/test_users_api.py` | `test_register_empty_body_returns_422_with_field_errors` | B2.4b | Lỗi 4xx, phương thức POST |
| | `test_register_response_does_not_expose_password` | B2.5b | |
| | `test_login_with_own_account_returns_bearer_token` | **Mới, dưới đây** | POST |
| | `test_users_me_with_token_returns_own_profile` | B2.5a | Có token |
| `tests/api/test_carts_api.py` | `test_cart_add_product_quantity_two_is_stored` (và fixture `new_cart`) | B2.6 | POST và GET |

`data/search_keywords.json` phải có 4 từ khoá `pliers`, `hammer`, `saw`, `wrench` (bản trên `bai-giai` đã có).

File test nằm ở `tests/api/` nên dòng `Path(__file__).parents[2] / "data"` vẫn trỏ đúng thư mục gốc repo, giữ nguyên.

Test mới cho `tests/api/test_users_api.py`:

```python
def test_login_with_own_account_returns_bearer_token(api, test_user):
    """Goal: POST /users/login gives a token to a registered user.
    Precondition: the group's own account (fixture test_user).
    Expected: 200, token_type "bearer" and a non-empty access_token."""
    response = api.post("/users/login", data={"email": test_user["email"], "password": test_user["password"]})
    assert response.status == 200, response.text()
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]
```

Sửa thông báo lỗi của `test_register_response_does_not_expose_password` để bằng chứng ở bước 10 đọc được ngay:

```python
    body = response.json()
    assert "password" not in body, f"the response returns the password field: {body.get('password')!r}"
```

Đầu mỗi file API: `pytestmark = [pytest.mark.api, pytest.mark.regression]`; riêng test `/status` gắn thêm `@pytest.mark.smoke`.

```bash
pytest tests/api -v                        # 13 passed
grep -rn "import requests" tests           # KHÔNG in gì (đề cấm thư viện requests)
```

## 6. Route / Mocking (tiêu chí 5, đề mục 3.6)

Chép 3 test B2.7, B2.8, B2.9 từ `tests/buoi2/test_b2_network.py` sang `tests/ui/test_network.py`, bỏ tiền tố `b2_x` trong tên:

| Hàm | Đáp ứng đề |
|---|---|
| `test_home_without_images_still_lists_products` | Chặn tài nguyên (ảnh) |
| `test_home_with_empty_product_list_shows_no_results` | Giả lập danh sách rỗng, kiểm giao diện |
| `test_home_when_product_api_fails_page_stays_usable` | Giả lập lỗi 500, kiểm giao diện |

Chép cả `EMPTY_PAGE` ở đầu file. `PRODUCT_LIST` import từ page object: `from pages.home_page import PRODUCT_LIST, HomePage`.

```bash
pytest tests/ui/test_network.py -v         # 3 passed
```

## 7. BDD (tiêu chí 6, đề mục 3.7)

Đề gợi ý luồng "tìm kiếm → giỏ hàng → thanh toán". Ghép bài B3 thành một luồng: tìm, mở sản phẩm, thêm vào giỏ, kiểm tiền.

`tests/bdd/features/shopping.feature`:

```gherkin
Feature: Buy a tool
  As a shopper
  I want to find a tool, put it in my cart and check the price
  So that I know what I will pay before checkout

  Scenario Outline: Find a product by search and add it to the cart
    Given I am on the home page
    When I search for "<keyword>"
    And I open the product "<product>"
    And I add it to the cart with quantity <quantity>
    And I open the cart
    Then the cart contains "<product>"
    And the line price equals the unit price times <quantity>
    And the cart total equals the sum of the line prices

    Examples:
      | keyword | product            | quantity |
      | pliers  | Combination Pliers | 2        |
      | hammer  | Claw Hammer        | 3        |
```

`tests/bdd/test_shopping_bdd.py`: chép các step từ `tests/buoi3/test_b3_bdd.py` (bài giải), sửa 3 chỗ:

1. `scenarios("shopping.feature")`
2. `pytestmark = [pytest.mark.bdd, pytest.mark.ui, pytest.mark.regression]`
3. Step tìm kiếm chờ kết quả xong rồi mới đi tiếp:

```python
@when(parsers.parse('I search for "{keyword}"'))
def search(home, keyword):
    home.search(keyword)
    expect(home.search_completed).to_be_visible()
```

`pytest.ini` phải trỏ đúng thư mục feature:

```ini
bdd_features_base_dir = tests/bdd/features
```

```bash
pytest tests/bdd -v                        # 2 passed, mỗi dòng Examples là 1 test
```

Báo `FileNotFoundError`: `pytest.ini` vẫn trỏ `tests/buoi3/features`. Báo `StepDefinitionNotFoundError`: câu trong `.feature` khác một chữ so với câu trong `@when(...)`.

## 8. Git và Pull Request (tiêu chí 7, đề mục 3.8)

Đề cần **từ 3 Pull Request đã merge, có mô tả và kết quả CI**. PR của Sprint 1 và nửa đầu Sprint 2 được merge khi chưa có CI, nên có thể không được tính. Chia phần việc còn lại thành ít nhất 3 PR, mỗi PR một bạn mở, một bạn khác review:

| PR | Nội dung | Bạn mở |
|---|---|---|
| A | Bước 2 - 3: `pages/home_page.py`, test giao diện mới | Bạn 1 |
| B | Bước 4 - 7: API, route, BDD đổi tên và chia file | Bạn 2 |
| C | Bước 9 - 11: job BUGGY, `docs/BUG_REPORT.md`, README, mục AI | Bạn 3 |

Như vậy ai cũng có commit (đề bắt buộc) và phân công trong README khớp với lịch sử commit.

Mỗi PR:

```bash
git add <các file của phần mình>
git status                                 # KHÔNG thấy .env, test-results/, report*.html
git commit -m "Add filter, slider and new-tab UI tests"
git push -u origin feature/<tên-em>-<phần>
```

Trên GitHub, mở Pull Request. Phần mô tả điền theo mẫu `.github/PULL_REQUEST_TEMPLATE.md`; mục **CI run** dán link lượt chạy CI của PR đó (tab **Checks**) và dòng kết quả, ví dụ `test (chromium): 37 passed`. Chờ 3 job `test` xanh, một bạn khác **Approve**, rồi mới **Merge**.

Kiểm repo không có rác:

```bash
git ls-files | grep -E "test-results|\.venv|__pycache__|report.*html"   # KHÔNG in gì
```

Windows PowerShell: `git ls-files | Select-String "test-results|\.venv|__pycache__|report.*html"`.

Lỡ commit rồi: `git rm -r --cached test-results __pycache__` rồi commit lại, kiểm `.gitignore` có các dòng đó.

## 9. CI (tiêu chí 8, đề mục 3.9 - 3.11)

Thay toàn bộ `.github/workflows/ci.yml` của repo nhóm bằng bản dưới. Bản này đã chạy thật trên GitHub ngày 01/12/2026.

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

env:
  # Each job starts its own Toolshop in Docker (toolshop/start.sh). The public site sits
  # behind Cloudflare, which blocks browsers running on GitHub's servers.
  BASE_URL: http://localhost:4200
  API_URL: http://localhost:8091

jobs:
  test:
    name: test (${{ matrix.browser }})
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false            # one browser failing must not cancel the other two
      matrix:
        browser: [chromium, firefox, webkit]
    steps:
      - uses: actions/checkout@v4

      - name: Start Toolshop containers
        run: docker compose -f toolshop/docker-compose.yml up -d   # the UI compiles while we install

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Install browser
        run: playwright install --with-deps ${{ matrix.browser }}

      - name: Wait for Toolshop and load seed data
        run: bash toolshop/start.sh

      - name: Run tests
        # -n 2: a GitHub runner has 2 CPU cores. --reruns 1: one retry for a network hiccup only.
        run: >
          pytest --browser ${{ matrix.browser }}
          -n 2 --reruns 1
          --tracing retain-on-failure --screenshot only-on-failure
          --html=report.html --self-contained-html

      - name: Upload report and traces
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: report-${{ matrix.browser }}
          path: |
            report.html
            test-results/
          retention-days: 7

  buggy:
    name: regression on BUGGY (expected to fail)
    runs-on: ubuntu-latest
    continue-on-error: true
    env:
      SPRINT: sprint5-with-bugs   # toolshop/docker-compose.yml starts the BUGGY version
      ROUTE_PREFIX: /#            # BUGGY uses hash routes: /#/auth/login
    steps:
      - uses: actions/checkout@v4

      - name: Start Toolshop containers
        run: docker compose -f toolshop/docker-compose.yml up -d

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Install browser
        run: playwright install --with-deps chromium

      - name: Wait for Toolshop and load seed data
        run: bash toolshop/start.sh

      - name: Run the unchanged suite against BUGGY
        run: >
          pytest --browser chromium -n 2
          --tracing retain-on-failure --screenshot only-on-failure
          --html=report-buggy.html --self-contained-html

      - name: Upload BUGGY evidence
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: report-buggy
          path: |
            report-buggy.html
            test-results/
          retention-days: 7
```

Đối chiếu đề:

| Đề | Dòng trong `ci.yml` |
|---|---|
| Push main, pull request, workflow_dispatch | `on:` |
| Chromium / Firefox / WebKit, ubuntu-latest, `fail-fast: false` | `strategy:` |
| Checkout → Python → thư viện → `playwright install --with-deps` → pytest → upload | Thứ tự các bước (thêm 2 bước dựng Toolshop) |
| pytest-html `--self-contained-html`, `if: always()` | Bước Run tests, Upload |
| Trace, screenshot khi lỗi | `--tracing retain-on-failure --screenshot only-on-failure` |
| Tên artifact riêng từng trình duyệt, retention ngắn | `report-${{ matrix.browser }}`, `retention-days: 7` |
| Rerun trong CI, giới hạn tiến trình (3.11) | `--reruns 1`, `-n 2` |
| Job chạy nguyên bộ trên BUGGY, `continue-on-error: true`, `ROUTE_PREFIX` (3.12) | Job `buggy` |

Thư mục `toolshop/` (3 file) phải có trong repo nhóm (chép từ repo thực hành ở Sprint 2). Không đổi `BASE_URL` về site công khai: Cloudflare chặn máy GitHub, CI đỏ hàng loạt.

**Bảo vệ `main`** (trưởng nhóm, sau khi CI đã chạy ít nhất một lần): **Settings → Branches →** sửa luật của `main`: **Require a pull request before merging** (1 approval), **Require status checks to pass**, chọn đúng 3 check `test (chromium)`, `test (firefox)`, `test (webkit)`. **Không chọn job `buggy`**: nó luôn đỏ, sẽ chặn mọi PR.

**Đọc kết quả:** tab **Actions** → lượt chạy → cuối trang **Artifacts**. Job `test` xanh cả 3; job `buggy` đỏ nhưng có dấu cho qua (`continue-on-error`) là đúng.

## 10. Regression trên BUGGY và báo cáo lỗi (tiêu chí 9, đề mục 3.12 - 3.13)

Phần nhiều điểm nhất. Đề: chạy **nguyên** bộ test (không sửa test, chỉ đổi biến môi trường) trên BUGGY; mỗi lỗi thật được tính khi test xanh trên PROD, đỏ trên BUGGY, có ảnh hoặc trace, và nhóm nói được mong đợi gì, thực tế ra sao.

### 10.1 Chạy BUGGY ở máy

Mở terminal thứ hai, đặt tên `BUGGY`:

```bash
# macOS, Linux
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX=/#
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

```powershell
# Windows PowerShell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Repo mẫu ra `14 failed, 22 passed, 1 error` (9 lỗi thật). Bộ của nhóm khác một chút thì số khác một chút.

Ảnh và trace của mỗi test đỏ nằm trong `test-results/<tên test>/` (`test-failed-1.png`, `trace.zip`). Lần chạy pytest sau sẽ **xoá** thư mục này: chép bằng chứng ra trước khi chạy lại.

### 10.2 Phân loại từng test đỏ

Mở `report-buggy.html`, đọc từng test đỏ, xếp vào một trong 4 cột (bài đọc buổi 4 mục 4.3):

| Lỗi thật (tính điểm) | Khác dữ liệu | Khác môi trường | Test sai, site chậm |
|---|---|---|---|
| Xanh trên PROD, đỏ trên BUGGY, hệ thống làm sai so với nghiệp vụ | Số lượng, id, tên khác | Đường dẫn `/#/`, API `/carts` không có, token ở sessionStorage | `Page.goto: Timeout`, 502, assertion viết sai |

Các trường hợp gặp trên repo mẫu, **không** tính là lỗi:

| Test đỏ | Cột | Vì sao |
|---|---|---|
| `test_cart_add_product_quantity_two_is_stored` (ERROR, 404) | Khác môi trường | BUGGY không có API `/carts` (đề mục 2) |
| `test_account_logged_in_user_sees_own_name` | Khác môi trường | BUGGY lưu token ở sessionStorage, `storage_state` không lưu sessionStorage (đề mục 2) |
| Một test bất kỳ đỏ với `Page.goto: Timeout 30000ms exceeded` | Site chậm | Chạy lại thì xanh |
| Test phân trang đỏ vì `get_by_test_id("pagination-next")`: `element(s) not found` | Khác môi trường | BUGGY **vẫn có** phân trang, bấm sang trang 2 được; chỉ nút "Next" không có `data-test`. Sửa locator như bước 2.2 |

Nhiều test đỏ vì **cùng một** lỗi chỉ tính 1. Ví dụ: test giỏ hàng và 2 kịch bản BDD cùng đỏ vì tiền dòng sai, tính 1 lỗi.

### 10.3 Sáu lỗi đã thấy ở bài B4.4

Sáu test đã siết ở buổi 4 bắt được lỗi thật, đã có trong bộ của nhóm (bước 3, 5). Test thứ bảy (phân trang) xanh trên BUGGY vì chức năng đó không có lỗi:

| Test trong repo nhóm | Assertion bắt lỗi | Trên BUGGY thấy gì |
|---|---|---|
| `test_product_add_to_cart_shows_success_message` | `to_have_text("Product added to shopping cart.")` | Thông báo khác |
| `test_cart_line_price_equals_unit_price_times_quantity` | Tiền dòng = đơn giá x số lượng | Tiền dòng sai |
| `test_search_unknown_keyword_shows_no_results_message` | `to_have_text("There are no products found.")` | Không có câu thông báo |
| `test_login_empty_form_shows_required_errors` | `to_have_text("Email is required")` | Báo lỗi khác |
| `test_header_labels_are_spelled_correctly` | `to_have_text("Contact")` | Chữ sai chính tả |
| `test_search_api_returns_only_matching_names[wrench]` | Mọi tên chứa "wrench" | Có sản phẩm không phải cờ lê |

Cột cuối cố ý viết ngắn: chữ thật, số thật nhóm tự đọc trong báo cáo và ảnh, ghi vào `BUG_REPORT.md`. Ngoài 6 lỗi này, các test mới ở bước 3 và test API `does_not_expose_password` cũng đỏ trên BUGGY: đọc lỗi, tự quyết định lỗi thật hay khác môi trường.

Mục tiêu: **ghi từ 6 - 7 lỗi**, không dừng ở đúng 5. Người chấm có thể không công nhận một lỗi; dư 1 - 2 lỗi thì vẫn giữ 1,5 điểm.

Bộ test xanh gần hết trên BUGGY nghĩa là assertion còn lỏng. Đề: siết assertion, không viết thêm test cho đủ số (bài B4.4).

### 10.4 Viết `docs/BUG_REPORT.md`

Chép mẫu `docs/BUG_REPORT.md` của repo thực hành sang repo nhóm. Mỗi lỗi một mục, đủ 7 dòng. Ví dụ một mục hoàn chỉnh (chữ thật trên BUGGY ngày 01/12/2026):

```markdown
## BUG-002 - Line price shows $00.00

- **Feature:** Cart
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open "Combination Pliers" (unit price $14.15).
  2. Set quantity 2, click "Add to cart".
  3. Open the cart.
- **Expected:** line price $28.30 (14.15 x 2).
- **Actual:** line price "$00.00" while the cart total is $28.30 (test output: `unit 14.15, lines [0.0]`).
- **Detected by:** `tests/ui/test_cart.py::test_cart_line_price_equals_unit_price_times_quantity`
- **Evidence:** `docs/screenshots/BUG-002.png`, trace in artifact `report-buggy`
- **Notes:** the two BDD scenarios fail for the same reason. Counted once.
```

Bằng chứng:

- **Test giao diện:** chép `test-results/<tên test>/test-failed-1.png` thành `docs/screenshots/BUG-00X.png`. Ảnh chụp lúc test đỏ, tức là sau khi chờ 15 giây: thông báo bật lên rồi tắt (toast) có thể không còn trên ảnh. Khi đó dùng trace: `playwright show-trace test-results/<tên test>/trace.zip`, bấm bước bấm nút, tab **After**, chụp màn hình cửa sổ trace.
- **Test API:** không có ảnh trang. Mở `report-buggy.html`, bấm vào test đỏ, chụp đoạn chữ đỏ (dòng `AssertionError: ...`) làm ảnh `BUG-00X.png`.
- Ghi tên artifact `report-buggy` của lượt CI (tab **Actions**) nếu lỗi cũng đỏ trên CI.

Cuối file thêm bảng **Không tính** (các test đỏ cột 2 - 4) để người chấm thấy nhóm đã phân loại.

Kiểm chất lượng: đưa `BUG_REPORT.md` cho một bạn nhóm khác làm theo các bước bằng tay trên https://with-bugs.practicesoftwaretesting.com. Tái hiện được là đạt.

## 11. README và mục AI (đề mục 4, 6)

`README.md` của repo nhóm phải có đủ 6 phần đề yêu cầu:

| Phần | Gợi ý |
|---|---|
| Phân công công việc | Bảng: thành viên, tài khoản GitHub, phần mình phụ trách |
| Hướng dẫn cài đặt và chạy | Lệnh cài, `pytest`, `pytest -m smoke`, chạy trên BUGGY (3 biến), Windows và macOS |
| Bảng test case | Cột: ID, chức năng, mô tả, các bước, input data, kết quả mong đợi. **Mỗi test một dòng** |
| Badge CI | `![CI](https://github.com/<trưởng-nhóm>/<tên-repo>/actions/workflows/ci.yml/badge.svg)` |
| Ảnh CI và Trace Viewer | `docs/screenshots/ci-green.png`, `docs/screenshots/trace-viewer.png` (Sprint 2) |
| Phần nào có AI hỗ trợ | Mục "Sử dụng AI" dưới đây |

Thêm 2 mục giúp lúc vấn đáp: link `docs/BUG_REPORT.md`, và bảng "vì sao chọn cấu hình chạy song song" (đề mục 3.11 nói sẽ hỏi):

```markdown
| Ở đâu | Cấu hình | Vì sao |
|---|---|---|
| Máy cá nhân | `pytest -n 4` | Nhanh gần gấp đôi chạy tuần tự. Không dùng `-n auto`: máy nhiều nhân mở quá nhiều trình duyệt vào site công khai thì gặp `Page.goto: Timeout` |
| CI, job test | `-n 2 --reruns 1` | Máy GitHub có 2 nhân. Chạy lại 1 lần để vượt một lần mạng chập chờn; đỏ cả 2 lần là lỗi thật |
| CI, job buggy | `-n 2`, không rerun | Lỗi thật không mất khi chạy lại |
```

**Mục AI** (đề mục 6). Nếu nhóm có dùng AI ở bất kỳ test nào:

1. Commit bản AI sinh ra **nguyên vẹn**, câu commit có chữ "AI draft".
2. Soát theo bảng buổi 4 (locator bịa, `wait_for_timeout`, assertion chỉ kiểm "hiện ra", không dùng page object), sửa, commit lần hai.
3. Ghi vào README:

```markdown
## Sử dụng AI

| Test | Công cụ | AI viết gì | Sai ở đâu | Nhóm sửa thành | Commit |
|---|---|---|---|---|---|
| test_contact_attachment_with_content_is_rejected | Claude Code | ... | ... | ... | abc1234 (AI draft), def5678 (sửa) |
```

Không dùng AI thì ghi một dòng "Nhóm không dùng AI". Dùng mà không ghi là sai đề.

## 12. Kiểm tra trước khi nộp

Chạy ở thư mục gốc repo nhóm, trên `main` sau khi merge hết:

```bash
pytest -n 4                                                              # xanh trên PROD
pytest -m smoke                                                          # xanh
grep -rnE "https?://" tests pages conftest.py                            # KHÔNG in gì (URL chỉ ở .env)
git ls-files | grep -E "test-results|\.venv|__pycache__|report.*html"    # KHÔNG in gì
grep -rnE "time\.sleep|wait_for_timeout" tests pages                     # KHÔNG in gì
grep -rnE "get_by_|locator\(" tests/                                     # KHÔNG in gì
grep -rnE "expect\(|assert " pages/                                      # KHÔNG in gì
grep -rn "import requests" tests                                         # KHÔNG in gì
grep -rn "welcome01\|customer@\|admin@" tests                            # KHÔNG in gì (không dùng tài khoản mẫu)
```

Windows PowerShell: thay `grep -rnE "<mẫu>" <thư mục>` bằng `Select-String -Path <thư mục>\*\*.py -Pattern "<mẫu>"`, và `git ls-files | Select-String "<mẫu>"`.

Docstring đủ 3 ý (mục tiêu, tiền điều kiện, kết quả mong đợi) cho **mọi** test: mở từng file, nhìn ngay dưới mỗi `def test_`.

Trên GitHub:

- [ ] Repo **Public**.
- [ ] Tab **Actions**: lượt mới nhất trên `main` có 3 job `test` xanh, job `buggy` đỏ (đúng), artifact `report-buggy` tải được.
- [ ] **Settings → Branches**: `main` có luật, 1 approval, 3 status check.
- [ ] Tab **Pull requests → Closed**: từ 3 PR đã merge, mỗi PR có mô tả và dấu CI xanh.
- [ ] **Insights → Contributors**: mọi thành viên có commit.
- [ ] README đủ 6 phần, ảnh hiện được (không phải biểu tượng ảnh vỡ).
- [ ] `docs/BUG_REPORT.md` từ 5 lỗi thật, mỗi lỗi có ảnh trong `docs/screenshots/`.

## 13. Chuẩn bị vấn đáp (2,0 điểm cá nhân)

Mỗi nhóm 10 phút trình bày + 10 phút hỏi đáp. Vấn đáp là câu hỏi về thiết kế và khái niệm, không đọc code. Mỗi người:

1. **Câu hỏi đề mục 7**: ôn ngân hàng câu hỏi [docs/cau-hoi-van-dap.md](cau-hoi-van-dap.md) (44 câu, có đáp án), cùng mục "Tự kiểm tra" cuối 4 bài đọc trong `bai-doc/`.
2. **Một lỗi trong `BUG_REPORT.md`**: tập trả lời "vì sao kiểm kỹ thì bắt được lỗi, kiểm lỏng thì bỏ sót". Ví dụ: chỉ kiểm "có thông báo hiện ra" thì vẫn xanh trên BUGGY, vì thông báo "Oeps, something went wrong." cũng hiện ra; kiểm đúng nội dung "Product added to shopping cart." mới đỏ.
3. **Các lựa chọn của nhóm**: vì sao chạy `-n 2` và `--reruns 1` trên CI, vì sao `fail-fast: false`, vì sao test ghi dữ liệu dùng tài khoản riêng (README mục cấu hình ở bước 11 đã có sẵn lý do).

## 14. Lỗi hay gặp (chữ thật)

| Thấy | Nguyên nhân | Sửa |
|---|---|---|
| `AttributeError: 'HomePage' object has no attribute 'price_slider_max'` | Chưa thêm locator ở bước 2.2 | Thêm khối (a) vào `__init__` |
| `NameError: name 'PRODUCT_LIST' is not defined` | `home_page.py` thiếu dòng khai báo | Chép dòng `PRODUCT_LIST = re.compile(...)` và `import re` ở đầu file |
| `Page.goto: Timeout 30000ms exceeded` | Site công khai chậm, hoặc chạy quá nhiều tiến trình (`-n auto`) | Chạy lại; dùng `-n 4` |
| `test_cart_continue_shopping...` lúc xanh lúc đỏ | Mở giỏ trước khi hàng vào giỏ | Thêm dòng chờ badge (mục 3.4) |
| `FileNotFoundError` khi chạy `tests/bdd` | `pytest.ini` trỏ sai thư mục feature | `bdd_features_base_dir = tests/bdd/features` |
| `'xxx' not found in markers configuration option` | Dùng marker chưa khai báo | Thêm vào dòng `markers` của `pytest.ini` |
| Test đã siết xanh ở cả terminal BUGGY | Terminal BUGGY vẫn chạy PROD (quên `export`, hoặc dùng `set` trong PowerShell) | `echo $BASE_URL` (PowerShell `echo $env:BASE_URL`) phải ra `https://with-bugs...` |
| CI đỏ cả 3 job ở bước "Wait for Toolshop" | Thiếu thư mục `toolshop/` | Chép 3 file từ repo thực hành |
| Badge CI "no status" | Tên file workflow khác `ci.yml`, hoặc sai tên repo trong link badge | Sửa link badge |

Kẹt ở bước nào: chụp màn hình lỗi (cả lệnh đã gõ) gửi lên nhóm lớp.

## 15. Làm bằng AI

Đề mục 6 cho phép dùng AI, miễn ghi rõ trong README. Cách hiệu quả: cho AI làm **theo đúng file hướng dẫn này, từng bước một**, mỗi bước tự chạy lệnh kiểm. Ra lệnh "làm hết đồ án" một lần thì AI sẽ bỏ sót và bịa.

### 15.1 Cần cài gì

| Thứ | Bắt buộc? | Ghi chú |
|---|---|---|
| VS Code | Có | Đã có từ buổi 1 |
| Trợ lý AI có **chế độ Agent** (tự sửa file, tự chạy lệnh) | Có | Một trong ba: GitHub Copilot (gói Free có giới hạn lượt mỗi tháng; đăng ký GitHub Education được gói Pro miễn phí, duyệt có thể mất vài ngày), Claude Code (cần tài khoản trả phí), Cursor (gói miễn phí giới hạn) |
| Node.js bản LTS (https://nodejs.org) | Nên có | Cho Playwright MCP: AI mở trang thật rồi mới chọn locator, thay vì đoán. `python tools/doctor.py` có dòng `Node.js [OK]` là được |

Bật Playwright MCP (bài đọc buổi 4 mục 5.1):

**Copilot:** tạo `.vscode/mcp.json` trong repo nhóm (file này đã có trong `.gitignore`), rồi mở Copilot Chat, chọn chế độ **Agent**:

```json
{ "servers": { "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] } } }
```

**Claude Code:** `claude mcp add playwright npx @playwright/mcp@latest`

### 15.2 Cho AI thấy đủ tài liệu

Trong VS Code mở repo nhóm, rồi **File → Add Folder to Workspace** → chọn repo thực hành (bài giải buổi 1 - 4 nằm ở đó, sau bước 1.1).

Tải file hướng dẫn này vào repo nhóm, và không commit nó:

```bash
curl -o huong-dan.md https://raw.githubusercontent.com/jameboykks/toolshop-practice/main/docs/do-an-tung-buoc.md
echo "huong-dan.md" >> .gitignore
```

Windows PowerShell: `curl.exe -o huong-dan.md https://raw.githubusercontent.com/jameboykks/toolshop-practice/main/docs/do-an-tung-buoc.md` rồi `Add-Content .gitignore "huong-dan.md"`.

### 15.3 Prompt

**Prompt 1: giao luật, gửi một lần ở đầu phiên chat.**

```text
Bạn là kỹ sư kiểm thử, làm đồ án Playwright Python + Pytest cho Toolshop.
Repo nhóm là thư mục đang mở; repo thực hành (chứa bài giải buổi 1-4) là thư mục thứ hai trong workspace.
Làm theo đúng file huong-dan.md, TỪNG BƯỚC MỘT. Sau mỗi bước: chạy các lệnh kiểm ghi trong bước đó, báo kết quả thật, rồi DỪNG chờ tôi nói "tiếp".

Luật bắt buộc (vi phạm là bị trừ điểm):
- Không viết URL trong code; URL chỉ lấy từ biến môi trường BASE_URL, API_URL (file .env).
- Không time.sleep(), không wait_for_timeout(). Chờ bằng expect() hoặc expect_response().
- Locator chỉ nằm trong pages/, ưu tiên get_by_test_id > get_by_role > get_by_label > CSS, không XPath. Không assert trong pages/.
- Test API dùng APIRequestContext (fixture api), không dùng thư viện requests.
- Không dùng tài khoản customer@, customer2@, admin@practicesoftwaretesting.com. Test cần đăng nhập dùng fixture test_user. Test đăng nhập sai dùng email không tồn tại.
- Không viết test gửi form Contact thành công (tạo tin nhắn rác trên site dùng chung).
- Tên test: test_<chức_năng>_<kịch_bản>_<kết_quả_mong_đợi>; mỗi test có docstring 3 ý: Goal, Precondition, Expected.
- Không assert số lượng hay id cố định (PROD 50 sản phẩm, BUGGY 26).
- Không commit .env, .venv/, test-results/, __pycache__/, report*.html.
- Không bịa locator, endpoint, kết quả chạy. Không chắc thì mở trang thật bằng Playwright MCP hoặc hỏi tôi.
Bắt đầu từ bước 1.2 (bước 1.1 tôi đã làm).
```

**Prompt 2: các bước tiếp theo.** Gõ `tiếp`, hoặc chỉ định: `Làm bước 3.2 trong huong-dan.md.`

**Prompt 3: bước 10 (BUGGY).** Bước AI dễ bịa nhất, gửi riêng:

```text
Chạy nguyên bộ test trên BUGGY đúng lệnh ở mục 10.1 (không sửa test). Đọc report-buggy.html và output thật.
Lập bảng: mỗi test đỏ, xếp vào 1 trong 4 cột ở mục 10.2, kèm dòng lỗi thật (AssertionError / Actual value).
Gộp các test đỏ cùng một lỗi. Chỉ những lỗi có bằng chứng trong output mới được đưa vào docs/BUG_REPORT.md,
theo đúng mẫu ở mục 10.4, chép ảnh test-failed-1.png thành docs/screenshots/BUG-00X.png. Không tự viết "Actual" nếu output không có.
```

**Prompt 4: tự soát trước khi nộp.**

```text
Chạy toàn bộ lệnh ở bước 12 của huong-dan.md, báo lệnh nào in ra gì. Liệt kê test nào thiếu docstring 3 ý hoặc sai quy tắc đặt tên. Chưa sửa, chỉ báo.
```

### 15.4 Việc AI không làm thay được

- **Trên GitHub:** bảo vệ `main`, chọn 3 status check, Approve Pull Request. Đề cần **bạn khác trong nhóm** duyệt và **mỗi thành viên có commit**: chia mỗi bạn chạy AI cho phần mình (bảng PR ở bước 8), tự commit, tự mở PR.
- **Ảnh** CI xanh và Trace Viewer cho README.
- **Mục "Sử dụng AI" trong README** (đề mục 6): làm bằng AI thì ghi rõ phần nào. Muốn có bảng "AI sai ở đâu, nhóm sửa gì" thì commit bản AI sinh ra nguyên vẹn trước, sửa sau (bước 11).
- **Kiểm lại kết quả:** đọc output thật của `pytest`, đừng tin câu "đã xanh hết" của AI. Mở `report-buggy.html` xem tận mắt các lỗi trước khi ghi vào báo cáo.
- **Vấn đáp:** không đọc code, nhưng hỏi khái niệm và lý do chọn cấu hình (bước 13). Nhóm tự ôn.
