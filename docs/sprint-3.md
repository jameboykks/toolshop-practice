# Sprint 3 của đồ án (hạn: cô Nga thông báo)

Sprint cuối đưa vào repo nhóm phần quan trọng nhất của đề: chạy nguyên bộ test trên BUGGY và báo cáo các lỗi thật bắt được (đề mục 3.12 - 3.13, 1,5 điểm, cao nhất), cộng phần AI có kiểm chứng (đề mục 6) và README hoàn chỉnh (đề mục 4).

Cần nộp:

1. **Job BUGGY trong `ci.yml`**: chạy nguyên bộ test trên Toolshop bản BUGGY, `continue-on-error: true`.
2. **`docs/BUG_REPORT.md`**: ít nhất 3 lỗi thật, mục tiêu 5 lỗi trở lên (đề: 1 - 2 lỗi được 0,5; 3 - 4 lỗi được 1,0; từ 5 lỗi được 1,5).
3. **Mục AI trong README**: bảng "AI viết gì, sai ở đâu, em sửa gì".
4. **README hoàn chỉnh** theo đề mục 4.
5. **Mỗi thành viên** tập giải thích code mình đứng tên.

Làm trên nhánh mới, qua Pull Request như các sprint trước.

## Bước 1. Job BUGGY trong CI

Mở `.github/workflows/ci.yml` của repo nhóm. Thêm job thứ hai **ngang hàng với job `test`** (cùng thụt lề 2 dấu cách dưới `jobs:`):

```yaml
  buggy:
    name: regression on BUGGY (expected to fail)
    runs-on: ubuntu-latest
    continue-on-error: true
    env:
      SPRINT: sprint5-with-bugs   # Toolshop tự dựng sẽ là bản có lỗi
      ROUTE_PREFIX: /#            # BUGGY dùng đường dẫn có /#/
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

Ba điều khác job `test`:

| Dòng | Vì sao |
|---|---|
| `continue-on-error: true` | Job này **được kỳ vọng đỏ** (BUGGY có lỗi thật). Không để nó làm cả lượt CI đỏ |
| `SPRINT: sprint5-with-bugs` | `toolshop/docker-compose.yml` đọc biến này để dựng bản BUGGY thay cho PROD. `BASE_URL`, `API_URL` vẫn là localhost như job `test` |
| `ROUTE_PREFIX: /#` | BUGGY dùng đường dẫn `/#/auth/login`. `BasePage.open()` ghép tiền tố này, test không phải sửa |

Không thêm `--reruns` cho job này: lỗi thật không biến mất khi chạy lại, và chạy lại chỉ làm job chậm.

**Không thêm job BUGGY vào status check bắt buộc** của luật bảo vệ `main`: nó luôn đỏ.

## Bước 2. Đọc kết quả, phân loại từng test đỏ

Sau khi CI chạy, tải artifact `report-buggy`, mở `report-buggy.html`. Với mỗi test đỏ, xếp vào một trong 4 cột:

| Lỗi thật | Khác dữ liệu | Khác môi trường | Test sai, site chậm |
|---|---|---|---|
| Xanh trên PROD, đỏ trên BUGGY, hành vi sai so với nghiệp vụ, có bằng chứng | Số lượng, id, tên khác | Đường dẫn, kiểu dữ liệu đăng ký, API `/carts` không có, nơi lưu token | Timeout, 502, assertion viết sai |

Chỉ cột 1 được tính điểm. Nhiều test đỏ vì cùng một lỗi thì chỉ tính 1 lỗi. Cột 2 - 4 ghi ở cuối `BUG_REPORT.md`, phần "Không tính", để người chấm thấy nhóm đã phân loại.

Bộ test xanh gần hết trên BUGGY nghĩa là assertion còn lỏng: siết assertion như bài B4.4 (hỏi "nếu hệ thống trả sai, test có đỏ không?"), đừng viết thêm test cho đủ số.

Chạy BUGGY ở máy (site công khai) để thử nhanh:

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest --tracing retain-on-failure --screenshot only-on-failure
```

Windows PowerShell: đặt 3 biến bằng `$env:BASE_URL="..."`, `$env:API_URL="..."`, `$env:ROUTE_PREFIX="/#"` rồi chạy `pytest ...` (bài đọc buổi 4 mục 4.1).

## Bước 3. Viết `docs/BUG_REPORT.md`

Chép mẫu `docs/BUG_REPORT.md` của repo thực hành sang repo nhóm. Mỗi lỗi có đủ: mã lỗi, chức năng, các bước tái hiện (đánh số, làm lại được bằng tay), kết quả mong đợi, kết quả thực tế (đúng chữ, đúng số), test phát hiện, bằng chứng.

Bằng chứng: ảnh `test-failed-1.png` trong artifact (thư mục của test trong `test-results/`), chép vào `docs/screenshots/BUG-001.png`, và ghi tên artifact chứa trace.

Kiểm tra chất lượng: đưa `BUG_REPORT.md` cho một bạn nhóm khác. Bạn đó làm theo các bước bằng tay trên https://with-bugs.practicesoftwaretesting.com và tái hiện được thì đạt.

## Bước 4. Phần AI có kiểm chứng

Làm như bài B4.6:

1. Cho AI (Copilot với Playwright MCP, Claude Code, hoặc chatbot) viết 1 test.
2. **Commit bản AI sinh ra nguyên vẹn**, câu commit ghi rõ "AI draft".
3. Soát, sửa, commit lần hai.
4. Trong README thêm mục:

```markdown
## Sử dụng AI

| Test | Công cụ | AI viết gì | Sai ở đâu | Em sửa thành | Commit |
|---|---|---|---|---|---|
| test_contact_without_subject_shows_error | Copilot + Playwright MCP | ... | Chỉ kiểm "hiện ra", không kiểm chữ | to_have_text("Subject is required") | abc1234 |
```

Đề mục 6: khi vấn đáp vẫn phải giải thích được từng dòng, kể cả phần AI viết.

## Bước 5. README hoàn chỉnh (đề mục 4)

README của repo nhóm cần có:

- Phân công công việc từng thành viên.
- Hướng dẫn cài đặt và chạy (máy cá nhân trên PROD, trên BUGGY).
- Bảng test case: id, chức năng, mô tả, các bước, dữ liệu (nếu có), kết quả mong đợi.
- Badge CI, ảnh lượt CI xanh, ảnh Trace Viewer (đã có từ Sprint 2).
- Mục Sử dụng AI (bước 4).
- Link tới `docs/BUG_REPORT.md`.

## Bước 6. Chuẩn bị vấn đáp

Đề mục 5: mỗi người 1,0 điểm giải thích code mình đứng tên (giảng viên chọn ngẫu nhiên một đoạn trong commit của em) và 1,0 điểm trả lời câu hỏi ở đề mục 7.

- Mỗi người chọn 2 đoạn code mình viết, tập giải thích từng dòng trong 2 phút.
- Đọc lại "Tự kiểm tra" ở cuối 4 bài đọc: các câu đó bám sát câu hỏi vấn đáp.
- Chọn 1 lỗi trong `BUG_REPORT.md`, tập trả lời: assertion nào bắt được, vì sao assertion lỏng hơn sẽ bỏ sót.

## Kiểm tra trước khi nộp

```bash
pytest                                                    # xanh trên PROD
git ls-files | grep -E "test-results|\.venv|__pycache__|report.*html"   # không in gì
grep -rn "sleep\|wait_for_timeout" tests pages            # không in gì
```

Trên GitHub: lượt CI mới nhất của `main` có job `test` xanh 3 trình duyệt và job `buggy` đỏ (đúng như mong đợi), artifact `report-buggy` tải được.
