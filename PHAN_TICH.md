# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

Hàng đợi khởi tạo bằng `make_queue()` có sẵn 4 yêu cầu mẫu (`YC00001` đến `YC00004`), mỗi yêu cầu là tuple `(mã, số điện thoại, số tiền)` được lưu trong `PaymentQueue.requests` (`collections.deque`) theo thứ tự FIFO (gửi trước xử lý trước). Bộ đếm `PaymentQueue.issued` chỉ tăng khi cấp mã thành công và không bao giờ cấp lại mã cũ dù hàng đợi đã xử lý hết.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem hàng đợi** | Lựa chọn `"1"` (`str`) | Lần lượt in từng yêu cầu theo thứ tự FIFO dạng `YCxxxxx \| <SĐT> \| <số tiền>đ` và dòng tổng kết `Đang chờ: <số lượng> yêu cầu`. | Khi hàng đợi trống: không in dòng yêu cầu nào, in `Đang chờ: 0 yêu cầu`. |
| **2. Gửi yêu cầu** | Lựa chọn `"2"` (`str`); `phone_text` (`str` — 10 chữ số, bắt đầu bằng `0`, cho phép khoảng trắng thừa ở 2 đầu); `amount_text` (`str` — số nguyên từ `1.000` đến `50.000.000`, cho phép khoảng trắng thừa). | Cấp mã `YC` + 5 chữ số tăng dần, thêm vào cuối `deque`, in `Đã nhận <mã>: <số tiền>đ.`. | - SĐT sai độ dài, không bắt đầu bằng `0`, chứa ký tự không phải chữ số hoặc rỗng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`.<br>- Số tiền không phải số nguyên, âm, rỗng hoặc ngoài `[1.000, 50.000.000]`: `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000`.<br>- Khi lỗi, không thêm vào hàng đợi và không tăng `issued`. |
| **3. Xử lý yêu cầu** | Lựa chọn `"3"` (`str`); `k_text` (`str` — số nguyên dương). | Lấy tối đa `k` yêu cầu ở đầu hàng đợi bằng `popleft()` theo đúng thứ tự FIFO; với mỗi yêu cầu in `Đã xử lý <mã>: <số tiền>đ`. | - **Bẫy 1 (k > số yêu cầu đang chờ):** xử lý toàn bộ yêu cầu hiện có mà không báo lỗi.<br>- **Bẫy 4 (k ≤ 0, không phải số nguyên, hoặc rỗng):** `Lỗi: Số yêu cầu phải là số nguyên dương`.<br>- **Bẫy 4 (hàng đợi rỗng):** `Lỗi: Không có yêu cầu đang chờ`. |
| **4. Đo ba cách cài hàng đợi** | Lựa chọn `"4"` (`str`) | In bảng thời gian (ms, làm tròn 1 chữ số thập phân) cho `n = 20000, 40000, 80000` của `list.pop(0)`, `LinkedQueue`, `deque`, kèm dòng bộ nhớ: `80000 phần tử: list <x> byte, deque <y> byte`. | - **Bẫy 2:** Dựng sẵn 3 hàng đợi ở ngoài phần bấm giờ, chỉ đo thời gian vòng lặp lấy hết phần tử.<br>- **Bẫy 3:** Đo bộ nhớ trực tiếp trên máy chạy bằng `sys.getsizeof`. |
| **5. Thoát** | Lựa chọn `"5"` (`str`) | In `MoMo cảm ơn bạn!` và kết thúc vòng lặp chương trình. | Nếu nhận `EOFError` hoặc `KeyboardInterrupt`, chương trình vẫn in lời chào và thoát an toàn, không văng traceback. |
| **Menu sai** | Chuỗi bất kỳ khác `"1"`..`"5"` (`str`) | Không thực thi nghiệp vụ, quay lại in menu chính. | **Bẫy 4:** In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và tiếp tục vòng lặp. |

## 2. Luồng chương trình

Chương trình tách bạch hoàn toàn hai tầng:
- **`thanh_toan.py` (tầng nghiệp vụ):** chứa cấu trúc dữ liệu (`Node`, `LinkedQueue`, `PaymentQueue`), hàm định dạng `money()`, hàm tạo dữ liệu mẫu `make_queue()`, và 4 hàm nghiệp vụ thuần túy (`submit`, `process`, `bench_drain`, `memory_report`) không gọi `input()` hay `print()`, báo lỗi bằng `ValueError` với thông điệp chuẩn.
- **`main.py` (tầng giao diện CLI):** quản lý vòng lặp menu, đọc dữ liệu từ bàn phím, bắt `ValueError` để in `Lỗi: <thông báo>` mà không dừng chương trình.

**Mã giả luồng chính (`main.py`):**

```text
KHỞI TẠO queue ← make_queue()

LẶP VÔ HẠN:
    Gọi show_menu()
    Đọc choice ← input("Chọn chức năng (1-5): ").strip()
    (Nếu EOFError / KeyboardInterrupt: in "MoMo cảm ơn bạn!" và THOÁT)

    NẾU choice == "1":
        VỚI MỖI (mã, sđt, tiền) TRONG queue.requests:
            In "<mã> | <sđt> | <money(tiền)>"
        In "Đang chờ: <len(queue.requests)> yêu cầu"

    NGƯỢC LẠI NẾU choice == "2":
        Đọc phone_text ← input("Số điện thoại: ")
        Đọc amount_text ← input("Số tiền: ")
        THỬ:
            (mã, _, tiền) ← submit(queue, phone_text, amount_text)
            In "Đã nhận <mã>: <money(tiền)>."
        BẮT ValueError e:
            In "Lỗi: <e>"

    NGƯỢC LẠI NẾU choice == "3":
        Đọc k_text ← input("Số yêu cầu cần xử lý: ")
        THỬ:
            danh_sách ← process(queue, k_text)
            VỚI MỖI (mã, _, tiền) TRONG danh_sách:
                In "Đã xử lý <mã>: <money(tiền)>"
        BẮT ValueError e:
            In "Lỗi: <e>"

    NGƯỢC LẠI NẾU choice == "4":
        rows ← bench_drain((20000, 40000, 80000))
        In tiêu đề bảng và từng dòng (n, list_ms, linked_ms, deque_ms)
        list_bytes, deque_bytes ← memory_report(80000)
        In "80000 phần tử: list <list_bytes> byte, deque <deque_bytes> byte"

    NGƯỢC LẠI NẾU choice == "5":
        In "MoMo cảm ơn bạn!"
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

**Luồng đo trong `bench_drain(sizes)`:**
1. Với mỗi kích thước `n` trong `sizes`:
   - Tạo `list_queue = list(range(n))` (ngoài bộ đếm giờ) → bấm giờ `while list_queue: list_queue.pop(0)`.
   - Tạo `linked_queue = LinkedQueue()` và `enqueue` `n` phần tử (ngoài bộ đếm giờ) → bấm giờ `while linked_queue.head is not None: linked_queue.dequeue()`.
   - Tạo `deque_queue = deque(range(n))` (ngoài bộ đếm giờ) → bấm giờ `while deque_queue: deque_queue.popleft()`.
2. Quy đổi sang mili-giây (`* 1000.0`) bằng `timeit.default_timer()` và gom thành danh sách các bộ `(n, list_ms, linked_ms, deque_ms)`.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) | Giải thích |
|---|---|---|---|
| `list.pop(0)` | $O(n)$ | $O(n^2)$ | `list` là mảng động liên tiếp; xóa phần tử đầu buộc dịch chuyển toàn bộ $n - 1$ phần tử còn lại sang trái 1 vị trí. Lấy hết $n$ phần tử cần $(n - 1) + (n - 2) + \dots + 0 = \frac{n(n - 1)}{2}$ bước dịch chuyển. |
| `LinkedQueue` | $O(1)$ | $O(n)$ | `dequeue()` chỉ đọc `head.value` và cập nhật con trỏ `head = head.next` (không dịch chuyển dữ liệu). Lấy hết $n$ phần tử mất đúng $n$ bước $O(1)$. |
| `deque.popleft` | $O(1)$ | $O(n)$ | `collections.deque` tổ chức dạng danh sách liên kết đôi gồm các khối (block) cố định 64 phần tử viết bằng C; `popleft()` chỉ tăng chỉ số đầu trong khối hiện tại (hoặc giải phóng khối rỗng) trong thời gian hằng số $O(1)$. |

**Phiên bản Python, máy đo:** Python 3.14.5 (64-bit, MSC v.1944, AMD64) trên Windows 11 (`Windows-11-10.0.26300-SP0`), CPU Intel64 Family 6 Model 170 (Intel Core Ultra / Meteor Lake).

Kết quả chạy thực tế Chức năng 4 (`main.py`):

| n | `list.pop(0)` (ms) | `LinkedQueue` (ms) | `deque` (ms) |
|---|---|---|---|
| 20.000 | 446.3 | 2.4 | 0.9 |
| 40.000 | 1758.5 | 5.1 | 1.2 |
| 80.000 | 8657.6 | 10.4 | 1.9 |

**Phân tích hệ số tăng khi $n$ gấp đôi:**

| Bước tăng kích thước | `list.pop(0)` | `LinkedQueue` | `deque` |
|---|---|---|---|
| $20.000 \to 40.000$ ($2\times$) | $1758.5 / 446.3 \approx \mathbf{3.94\times}$ ($\approx 2^2$) | $5.1 / 2.4 \approx \mathbf{2.13\times}$ ($\approx 2\times$) | $1.2 / 0.9 \approx \mathbf{1.33\times}$ (cỡ $\le 2\times$) |
| $40.000 \to 80.000$ ($2\times$) | $8657.6 / 1758.5 \approx \mathbf{4.92\times}$ ($> 2^2$) | $10.4 / 5.1 \approx \mathbf{2.04\times}$ ($\approx 2\times$) | $1.9 / 1.2 \approx \mathbf{1.58\times}$ (cỡ $\le 2\times$) |

- **`list.pop(0)` tăng bậc hai ($O(n^2)$):** Khi $n$ tăng gấp đôi, thời gian tăng khoảng 4 lần (và gần 5 lần khi lên 80.000 phần tử do mảng 640 KB bắt đầu vượt vùng nhớ đệm cache tốc độ cao, làm chi phí dịch chuyển bộ nhớ tăng mạnh hơn). Ở $n = 80.000$, `list.pop(0)` chậm gấp **~4.557 lần** so với `deque`.
- **`LinkedQueue.dequeue()` tăng tuyến tính ($O(n)$):** Khi $n$ gấp đôi, thời gian tăng đều xấp xỉ 2,0–2,1 lần. Tuy nhiên ở $n = 80.000$, nó vẫn chậm hơn `deque` khoảng **5,5 lần** (10,4 ms so với 1,9 ms) do viết bằng mã Python thuần (phí gọi hàm Python, truy cập thuộc tính `self.head`, `node.next`, và giải phóng từng đối tượng `Node` phân tán trên heap).
- **`deque.popleft()` tăng tuyến tính ($O(n)$) và nhanh nhất:** Ở mức dưới 2 ms, sự biến động nhỏ ở $n = 20.000$ chịu ảnh hưởng nhẹ từ chi phí khởi chạy vòng lặp và lập lịch hệ điều hành, nhưng tổng thể thời gian cực thấp (chỉ **1,9 ms** cho 80.000 phần tử) nhờ lõi cài đặt bằng C và tính cục bộ cache (cache locality) tốt của các khối 64 phần tử.

## 4. Bộ nhớ

Đo trực tiếp bằng `sys.getsizeof` trên máy (Python 3.14.5 64-bit, chỉ tính cấu trúc chứa, không tính bản thân các đối tượng số nguyên):

- **`list` 80.000 phần tử:** `640.056 byte` ($\approx 625{,}1\text{ KB}$) — gồm 56 byte header của `list` cộng với $80.000 \times 8 = 640.000$ byte mảng con trỏ 64-bit liên tiếp.
- **`deque` 80.000 phần tử:** `660.760 byte` ($\approx 645{,}3\text{ KB}$) — chỉ nhiều hơn `list` `20.704 byte` (**+3,23%**). Phần chênh lệch nhỏ này là chi phí con trỏ `leftlink`/`rightlink` của các khối liên kết đôi (mỗi khối chứa 64 con trỏ) và phần trống nhỏ ở hai khối đầu/cuối.
- **So sánh với `LinkedQueue` tự cài (80.000 phần tử):** Dù `sys.getsizeof(linked_queue)` chỉ phản ánh đối tượng vỏ `LinkedQueue` (48 byte + `__dict__`), thực tế mỗi phần tử phải cấp phát thêm một đối tượng `Node` riêng biệt. Trên Python 3.14.5 64-bit, mỗi `Node` tốn `48 byte` (object header) + `88 byte` (`__dict__`) = **136 byte/node**. Với 80.000 phần tử, `LinkedQueue` tiêu tốn khoảng $80.000 \times 136 \approx \mathbf{10{,}88\text{ MB}}$ — **gấp ~16,5 lần** bộ nhớ cấu trúc của `deque`!

**So sánh ưu, nhược điểm giữa `LinkedQueue` tự cài và `collections.deque`:**

| Tiêu chí | `LinkedQueue` tự cài | `collections.deque` (thư viện chuẩn) |
|---|---|---|
| **Tốc độ** | Cùng độ phức tạp $O(1)$ cho mỗi thao tác, nhưng chạy chậm hơn ~5–6 lần vì thực thi ở tầng Python và thiếu tính cục bộ cache. | Cực nhanh (1,9 ms / 80.000 phần tử), cài bằng C thuần, tận dụng tốt CPU cache nhờ gom 64 phần tử/khối. |
| **Bộ nhớ** | Rất tốn bộ nhớ (~136 byte/phần tử cho `Node` + `__dict__`, tức ~10,88 MB cho 80.000 phần tử). | Gọn nhẹ (~660,8 KB cho 80.000 phần tử, chỉ nhỉnh hơn `list` 3,23%). |
| **Công sức bảo trì & độ tin cậy** | Phải tự viết, tự kiểm thử, tự mở rộng các thao tác (`len`, duyệt `for`, `peek`, an toàn đa luồng...), dễ phát sinh bug rò rỉ tham chiếu hoặc quên cập nhật `head`/`tail`. | Có sẵn trong thư viện chuẩn Python, đã kiểm thử kỹ, hỗ trợ đầy đủ `len()`, duyệt `for`, `maxlen`, an toàn nguyên tử cho `append`/`popleft` trong CPython, không tốn công bảo trì. |

## 5. Kết luận

**Quyết định cho hệ thống hàng đợi thanh toán ví MoMo: sử dụng `collections.deque`.**

1. **Loại bỏ hoàn toàn `list.pop(0)`:** Với độ phức tạp $O(n^2)$, chỉ 80.000 yêu cầu trong giờ cao điểm (giờ ăn trưa, ngày sale) đã làm hệ thống mất hơn **8,6 giây** chỉ để rút hàng đợi (và sẽ tăng vọt lên hàng chục giây đến hàng phút khi lên vài trăm nghìn yêu cầu), gây nghẽn thanh toán nghiêm trọng.
2. **Chọn `collections.deque` thay vì `LinkedQueue` tự cài:** Cả hai đều đạt $O(1)$ mỗi thao tác lấy/thêm, nhưng `deque` vượt trội toàn diện trong môi trường sản xuất: nhanh hơn **~5,5 lần**, tiết kiệm bộ nhớ hơn **~16 lần** so với `LinkedQueue` (chỉ tốn hơn `list` 3,23%), mã nguồn gọn sạch, hỗ trợ sẵn duyệt phần tử và không tốn chi phí bảo trì cấu trúc dữ liệu thủ công.
