"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station()
    while True:
        show_menu()
        chon = input("Chọn chức năng (1-6): ").strip()
        if chon == "1":
            ds_ve = station.queue.items()
            if ds_ve:
                print(", ".join(ds_ve))
            else:
                print("Hàng chờ đang trống.")
            trang_thai = " (đầy)" if station.queue.is_full() else ""
            print(f"Đang chờ {station.queue.size()}/{station.queue.capacity} khách{trang_thai}")
        elif chon == "2":
            so_khach = input("Số khách: ")
            try:
                ds_ve = join(station, so_khach)
                if len(ds_ve) == 1:
                    print(f"Đã cấp vé {ds_ve[0]}.")
                else:
                    print(f"Đã cấp vé {ds_ve[0]} đến {ds_ve[-1]}.")
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif chon == "3":
            try:
                ds_ve = board(station)
                print("Cabin chở: " + ", ".join(ds_ve))
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif chon == "4":
            print("1. Giải pháp 1 2. Giải pháp 2")
            gp = input("Chọn giải pháp: ").strip()
            if gp == "1":
                switch(station, QueueV1)
                print(f"Đang dùng giải pháp 1, giữ {station.queue.size()} khách.")
            elif gp == "2":
                switch(station, QueueV2)
                print(f"Đang dùng giải pháp 2, giữ {station.queue.size()} khách.")
            else:
                print("Lựa chọn không hợp lệ.")
        elif chon == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms1, ms2 in benchmark(SIZES):
                print(f"{n} | {ms1:.1f} | {ms2:.1f}")
        elif chon == "6":
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()