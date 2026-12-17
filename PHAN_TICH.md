# Phân tích và thiết kế — Bài 9: Sổ tài xế Xanh SM

## 1. Phân tích Input/Output

| Hàm/phương thức | Đầu vào | Giá trị trả về và trường hợp biên |
|---|---|---|
| `normalize(code)` | `code`: dữ liệu bất kỳ; mã thường là `str` | Chuỗi đã `strip()` khoảng trắng và đổi thành chữ hoa. Không phải chuỗi trả `""`, để mã sai không lọt vào bảng. |
| `is_valid_code(code)` | `code: str`, theo hợp đồng là mã đã chuẩn hóa | `True` đúng mẫu `TX` + 4 hoặc 5 chữ số; `False` với chuỗi rỗng, sai tiền tố, sai độ dài, chữ cái trong phần số hoặc kiểu khác. |
| `HashTable.get(key, default=None)` | Khóa chuỗi, giá trị mặc định tùy chọn | Giá trị gắn với khóa hoặc `default` khi không có khóa. |
| `HashTable.contains(key)` | Khóa chuỗi | `True` nếu khóa có trong bảng, nếu không `False`; dùng để chặn đăng ký trùng. |
| `HashTable.put(key, value)` | Khóa và giá trị | Thêm mới trả `True`; khóa đã có thì thay giá trị và trả `False`. Khi hệ số tải vượt 0,75, bảng tăng gấp đôi. |
| `DriverRegistry.register(code, name)` | `code: str`, `name: str` | Trả thông báo đăng ký thành công; mã sai trả `Mã không hợp lệ: <mã chuẩn hóa>`; mã trùng trả `Mã đã tồn tại: <mã chuẩn hóa>` và giữ nguyên tên cũ. Tài xế mới có trạng thái `Nghỉ`. |
| `DriverRegistry.set_status(code, status)` | `code: str`, `status: str` | Trạng thái sai trả thông báo từ chối trước khi tra bảng. Mã sai trả lỗi mã; mã hợp lệ nhưng không có tài xế trả `Không có tài xế <mã>`; thành công trả `<mã>: <trạng thái>`. Lệnh bị từ chối không đổi dữ liệu hay bộ đếm. |
| `DriverRegistry.lookup(code)` | `code: str` | Trả `<mã> | <tên> | <trạng thái>`; mã không hợp lệ trả lỗi mã; mã hợp lệ không tồn tại trả `Không có tài xế <mã>`. |
| `DriverRegistry.count_available()` | Không có | Trả số nguyên tài xế `Sẵn sàng`, không duyệt bảng. |

Mọi phương thức nhận mã đều gọi `normalize` trước khi xác thực hoặc tra cứu. Như vậy `" tx1002 "`, `"Tx1002"` và `"TX1002"` cùng quy về `TX1002`, và thông báo luôn dùng mã chuẩn.

## 2. Thiết kế cấu trúc dữ liệu

`HashTable` tự cài dùng **separate chaining**: mảng các bucket, mỗi bucket là danh sách cặp khóa/giá trị. Hàm băm chuỗi tự viết; bảng tăng gấp đôi khi hệ số tải vượt 0,75. Không dùng `dict` hay `set` để lưu sổ tài xế. Giá trị mỗi khóa là một đối tượng `Driver(name, status)`, ban đầu `status="Nghỉ"`. `get()` trả đúng tham chiếu tới đối tượng đó, nên `set_status` sửa `driver.status` tại chỗ, không cần `put` lại.

Minh họa sau khi đăng ký hai tài xế (ô chỉ số là vị trí băm thực tế phụ thuộc dung lượng bảng):

```text
HashTable
┌─────────────┬──────────────────────────────┐
│ bucket[i]   │ ("TX1001", Driver(           │
│             │     name="Nguyễn Văn An",    │
│             │     status="Nghỉ"))           │
├─────────────┼──────────────────────────────┤
│ bucket[j]   │ ("TX1002", Driver(           │
│             │     name="Trần Thị Bình",    │
│             │     status="Nghỉ"))           │
└─────────────┴──────────────────────────────┘
```

Nếu hai khóa băm vào cùng bucket, hai cặp cùng nằm trong danh sách bucket đó. Bộ đếm `_available_count` được giữ riêng trong `DriverRegistry`. Khi đổi trạng thái, chỉ tăng/giảm nếu trạng thái cũ và mới khác nhau và có một phía là `Sẵn sàng`.

## 3. Chạy tay sáu lệnh trạng thái trong kịch bản

Trước sáu lệnh: `TX1001` và `TX1002` đều ở `Nghỉ`, bộ đếm bằng 0.

| Lệnh | Kết quả | TX1001 | TX1002 | Bộ đếm sau lệnh |
|---|---|---|---|---:|
| `set_status("TX1001", "Sẵn sàng")` | `TX1001: Sẵn sàng` | Sẵn sàng | Nghỉ | 1 |
| `set_status("TX1002", "Sẵn sàng")` | `TX1002: Sẵn sàng` | Sẵn sàng | Sẵn sàng | 2 |
| `set_status("TX1002", "Đang chở khách")` | `TX1002: Đang chở khách` | Sẵn sàng | Đang chở khách | 1 |
| `set_status("TX1001", "Sẵn sàng")` | `TX1001: Sẵn sàng` | Sẵn sàng | Đang chở khách | 1 (không cộng lặp) |
| `set_status("TX9999", "Sẵn sàng")` | `Không có tài xế TX9999` | Sẵn sàng | Đang chở khách | 1 (bị từ chối) |
| `set_status("TX1001", "Bay")` | `Trạng thái không hợp lệ: Bay` | Sẵn sàng | Đang chở khách | 1 (bị từ chối trước tra cứu) |

## 4. Hiệu năng truy vấn và kiểm tra trùng

`count_available()` đọc một số nguyên đã duy trì sẵn nên mỗi lần gọi là O(1). Nếu duyệt 100.000 tài xế cho mỗi lần hỏi, 100.000 lần gọi cần tới `100.000 × 100.000 = 10.000.000.000` lượt kiểm tra trạng thái (trường hợp phải quét hết danh sách mỗi lần), không đạt yêu cầu 3 giây.

`register` kiểm tra mã tồn tại bằng `HashTable.contains(code)`. Với phân bố băm hợp lý và hệ số tải được giữ thấp qua resizing, chi phí trung bình là O(1); trường hợp xấu do va chạm là O(n). Chuẩn hóa trước kiểm tra để các cách gõ khác nhau của cùng mã không tạo nhiều khóa và không né được kiểm tra trùng.

## 5. Bộ dữ liệu thử và kết quả

Kết quả mong đợi được tính tay; kết quả chạy thật được đối chiếu với thông báo/giá trị của chương trình.

| # | Đầu vào / chuỗi thao tác | Mong đợi | Chạy thật |
|---:|---|---|---|
| 1 | Đăng ký `TX1001`, `Nguyễn Văn An` | `Đã đăng ký TX1001: Nguyễn Văn An` | Đã đăng ký TX1001: Nguyễn Văn An |
| 2 | Đăng ký `" tx1002 "`, `Trần Thị Bình` | `Đã đăng ký TX1002: Trần Thị Bình` | Đã đăng ký TX1002: Trần Thị Bình |
| 3 | Đăng ký `Tx1002`, `Tên khác` sau dòng #2 | `Mã đã tồn tại: TX1002`; tên vẫn là Trần Thị Bình | Mã đã tồn tại: TX1002; lookup giữ Trần Thị Bình |
| 4 | Đăng ký `TX12A4`, `Tên sai` | `Mã không hợp lệ: TX12A4` | Mã không hợp lệ: TX12A4 |
| 5 | Đăng ký lần lượt `""`, `TX`, `TX123`, `TX123456`, `TX12a4`, `AB1234` | Cả sáu đều `Mã không hợp lệ` | Cả sáu đều `Mã không hợp lệ` |
| 6 | Đặt `TX1001` thành `Sẵn sàng` hai lần; rồi thành `Nghỉ` | Bộ đếm lần lượt 1, 1, 0 | Bộ đếm lần lượt 1, 1, 0 |
| 7 | Đặt trạng thái `Bay` cho `TX1001` | `Trạng thái không hợp lệ: Bay`; bộ đếm không đổi | Đúng; bộ đếm không đổi |
| 8 | Đặt `TX9999` thành `Sẵn sàng` | `Không có tài xế TX9999`; bộ đếm không đổi | Đúng; bộ đếm không đổi |
| 9 | Lookup `" Tx1002 "` và `TX7777` | Dòng tài xế đã chuẩn hóa và `Không có tài xế TX7777` | `TX1002 | Trần Thị Bình | Nghỉ`; `Không có tài xế TX7777` |
| 10 | Đăng ký 100.000 mã hợp lệ, đưa 50.000 tài xế sang `Sẵn sàng`, gọi đếm 100.000 lần | Mỗi lần trả 50.000; từng lần O(1) | Đã chạy: trả 50.000 trong cả 100.000 lần; phần gọi đếm mất khoảng 0,005 giây trên môi trường hiện tại |

## 6. Độ phức tạp

Ký hiệu `n` là số tài xế đang lưu, `m` là số bucket và `k` là số ký tự của khóa. Bộ nhớ phụ của thao tác là bộ nhớ phát sinh thêm trong lúc chạy, không tính dữ liệu đầu vào hay cấu trúc sổ đã lưu.

| Hàm/phương thức | Thời gian trung bình | Thời gian xấu nhất | Bộ nhớ phụ | Lý do |
|---|---:|---:|---:|---|
| `normalize` | O(k) | O(k) | O(k) | Tạo chuỗi mới sau trim/uppercase. |
| `is_valid_code` | O(k) | O(k) | O(1) | Kiểm tra mẫu có độ dài tối đa 7. |
| `HashTable._index` | O(k) | O(k) | O(1) | Duyệt ký tự tạo mã băm. |
| `HashTable._find`, `get`, `contains` | O(1) kỳ vọng (với mã ngắn); tổng quát O(k) | O(n + k) | O(1) | Tra bucket và so khóa trong chaining; va chạm cực đoan có thể quét cả bảng. |
| `HashTable.put` | O(1) kỳ vọng; O(n + k) khi resize | O(n + k) | O(n) khi resize | Trung bình amortized O(1) nhờ tăng gấp đôi; cần tái băm phần tử khi resize. |
| `HashTable._resize` | O(n + m) | O(n + m) | O(n + m) | Tạo m bucket và chuyển toàn bộ n phần tử. |
| `register` | O(k) kỳ vọng (kèm tra cứu/băm) | O(n + k) | O(1), hoặc O(n) khi bảng resize | Kiểm tra tồn tại rồi thêm, mỗi bước trung bình O(1); resize là trường hợp hiếm. |
| `set_status` | O(k) kỳ vọng | O(n + k) | O(1) | Tra cứu driver, cập nhật object và bộ đếm tại chỗ. |
| `lookup` | O(k) kỳ vọng | O(n + k) | O(k) | Tra cứu rồi tạo chuỗi kết quả. |
| `count_available` | O(1) | O(1) | O(1) | Đọc bộ đếm nguyên, không lặp qua tài xế. |

Vì mã hợp lệ dài tối đa 7 ký tự, các O(k) trong phần vận hành mã có giới hạn hằng số theo đặc tả.
