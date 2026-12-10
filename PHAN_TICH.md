# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem lệnh chờ)** | Không cần nhập thêm. | Từng dòng `<mã> \| <tài khoản> \| <tiền>`, cuối cùng là `Tổng: <n> lệnh, <tổng tiền>`. | Khi danh sách rỗng: không in dòng lệnh nào, in `Tổng: 0 lệnh, 0đ`. |
| **2 (Nhập lệnh)** | `account_text` (`str`: 13 chữ số), `amount_text` (`str`: số nguyên `10.000..500.000.000`). | `Đã nhập <MÃ>: <tiền>. Còn <n> lệnh chờ.` | - Tài khoản khác 13 chữ số / chứa chữ: `Lỗi: Số tài khoản phải gồm 13 chữ số`<br>- Tiền ngoài `[10.000, 500.000.000]`, âm, thập phân: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000`<br>- Nhập lại sau khi xử lý hết (bẫy 1): mã lệnh vẫn tăng tiếp (`LC0006`), không dùng lại mã cũ. |
| **3 (Xử lý lệnh)** | `k_text` (`str` chuyển thành `int > 0`). | Tối đa $k$ dòng `Đã xử lý <MÃ>: <tiền>` và dòng `Còn <n> lệnh chờ.` (nếu $k > n$ xử lý hết, `head = tail = None`, `size = 0`). | - `k` không phải số nguyên dương (`0`, `-1`, `x`): `Lỗi: Số lệnh phải là số nguyên dương`<br>- Không còn lệnh chờ: `Lỗi: Không có lệnh chờ xử lý` |
| **4 (Đo so sánh với list)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 10.000, 20.000, 40.000$: `n \| pop(0) (ms) \| remove_first (ms)` và dòng `Bộ nhớ mỗi phần tử: list <slot> byte, node <node> byte`. | Dựng dữ liệu nằm ngoài phần tính giờ (bẫy 2); đo bộ nhớ bằng `sys.getsizeof` trực tiếp trên máy chạy (bẫy 3). |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: `Agribank cảm ơn quý khách!` và thoát. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `line = make_line()` (4 lệnh mẫu `LC0001`..`LC0004`, `issued = 4`).
2. Vào vòng lặp `while True`:
   - In menu chính qua `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - `choice == "1"`: gọi `_view_menu(line)` duyệt từ `head` in từng lệnh và gọi `pending_total(line)`.
   - `choice == "2"`: gọi `_submit_menu(line)` $\rightarrow$ gọi `submit(...)`, bắt `ValueError` in `Lỗi: <thông báo>`.
   - `choice == "3"`: gọi `_process_menu(line)` $\rightarrow$ gọi `process(line, k_text)`, in từng lệnh đã xử lý hoặc bắt `ValueError`.
   - `choice == "4"`: gọi `_bench_menu()` $\rightarrow$ chạy `bench_drain((10000, 20000, 40000))` và `memory_per_item()`.
   - `choice == "5"`: in `Agribank cảm ơn quý khách!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Thời gian

| Thao tác | `list` (`pop(0)`) | Danh sách liên kết (`remove_first`) | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | $O(n)$ | $O(1)$ | `pop(0)` phải dịch toàn bộ $n - 1$ tham chiếu còn lại sang trái 1 ô; `remove_first` chỉ dời `head = head.next`. |
| Lấy hết $n$ phần tử | $O(n^2)$ | $O(n)$ | `pop(0)` lặp $n$ lần tốn $\frac{n(n-1)}{2}$ bước dịch; `remove_first` lặp $n$ lần mỗi lần $O(1)$. |

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `lenh_cho.bench_drain((10000, 20000, 40000), number=3)`:

| n | `pop(0)` (ms) | `remove_first` (ms) |
|---|---|---|
| 10.000 | 48.6 | 1.1 |
| 20.000 | 352.0 (x7.2) | 1.7 (x1.6) |
| 40.000 | 1444.9 (x4.1) | 3.5 (x2.0) |

Khi $n$ tăng gấp đôi (từ `20.000` lên `40.000`), `pop(0)` tăng **~4.1 lần** ($O(n^2)$), còn `remove_first` chỉ tăng **~2.0 lần** (tuyến tính $O(n)$) và nhanh hơn **~413 lần** ở `40.000` lệnh.

## 4. Bộ nhớ

Đo trên Python 3.14.2 (64-bit) qua `memory_per_item()`:
- **Mỗi ô `list`**: **8 byte** (chỉ lưu 1 con trỏ 64-bit trỏ tới đối tượng).
- **Mỗi `Node`**: **344 byte** (gồm `sys.getsizeof(Node(0))` cho phần thân đối tượng Python và `sys.getsizeof(Node(0).__dict__)` cho từ điển thuộc tính `value`, `next`).
- **Vì sao `Node` tốn hơn**: Một ô của `list` chỉ chứa đúng một con trỏ bộ nhớ liên tiếp trong mảng C; ngược lại mỗi `Node` là một instance Python đầy đủ kèm metadata đối tượng (header, reference count, type pointer) và bảng băm `__dict__` riêng để lưu các thuộc tính.
- **Chênh lệch với 40.000 lệnh**: $(344 - 8) \times 40.000 = 13.440.000\text{ byte} \approx \mathbf{13.125\text{ KiB}}$ ($\approx 12.8\text{ MiB}$).

## 5. Kết luận

Với hệ thống **Agribank**, nên chọn **danh sách liên kết đơn (`OrderLine`)** để lưu hàng chờ lệnh chuyển tiền: chênh lệch bộ nhớ ở mức $40.000$ lệnh chỉ khoảng **13.125 KiB (~12.8 MiB)** — rất nhỏ so với RAM máy chủ hiện đại, nhưng đổi lại loại bỏ hoàn toàn hiện tượng nghẽn $O(n^2)$ khi rút lệnh đầu hàng (giảm từ **1.445 ms** xuống **3.5 ms** cho 40.000 lệnh), giúp xử lý mượt mà vào giờ chốt sổ cao điểm.
