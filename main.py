"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def _view_menu(line):
    """Chức năng 1: in toàn bộ lệnh đang chờ và tổng tiền."""
    current = line.head
    while current is not None:
        order_id, account, amount = current.value
        print(f"{order_id} | {account} | {money(amount)}")
        current = current.next
    print(f"Tổng: {line.size} lệnh, {money(pending_total(line))}")


def _submit_menu(line):
    """Chức năng 2: nhập lệnh mới vào cuối hàng chờ."""
    account_text = input("Tài khoản nhận: ")
    amount_text = input("Số tiền: ")
    try:
        order_id, _, amount = submit(line, account_text, amount_text)
        print(f"Đã nhập {order_id}: {money(amount)}. Còn {line.size} lệnh chờ.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _process_menu(line):
    """Chức năng 3: xử lý tối đa k lệnh ở đầu hàng chờ."""
    k_text = input("Số lệnh xử lý: ")
    try:
        done_orders = process(line, k_text)
        for order_id, _, amount in done_orders:
            print(f"Đã xử lý {order_id}: {money(amount)}")
        print(f"Còn {line.size} lệnh chờ.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _bench_menu():
    """Chức năng 4: đo thời gian lấy hết n phần tử và bộ nhớ mỗi phần tử."""
    rows = bench_drain(SIZES)
    print("n | pop(0) (ms) | remove_first (ms)")
    for n, ms_list, ms_linked in rows:
        print(f"{n} | {ms_list:.1f} | {ms_linked:.1f}")
    slot_bytes, node_bytes = memory_per_item()
    slot_display = int(slot_bytes) if slot_bytes.is_integer() else slot_bytes
    print(f"Bộ nhớ mỗi phần tử: list {slot_display} byte, node {node_bytes} byte")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    line = make_line()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            _view_menu(line)
        elif choice == "2":
            _submit_menu(line)
        elif choice == "3":
            _process_menu(line)
        elif choice == "4":
            _bench_menu()
        elif choice == "5":
            print("Agribank cảm ơn quý khách!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
