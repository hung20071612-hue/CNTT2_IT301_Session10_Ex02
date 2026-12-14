"""Nghiệp vụ hàng chờ lên cáp treo Vinpearl có sức chứa giới hạn.

Khu chờ chứa tối đa capacity khách; khách đến trước lên cabin trước, mỗi cabin chở CABIN khách.
Hai cách cài cùng giao diện: QueueV1, QueueV2. Không dùng collections.deque.
"""
import timeit

CABIN = 6
FULL_MESSAGE = "Hàng chờ đã đầy"


class QueueV1:
    """Giải pháp 1. Hàng đợi có sức chứa capacity. enqueue khi đầy báo ValueError(FULL_MESSAGE); dequeue, peek khi rỗng
    báo IndexError("hàng đợi rỗng"); items() trả list từ đầu hàng tới cuối hàng (không làm đổi hàng đợi)."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._data = []

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self.is_full():
            raise ValueError(FULL_MESSAGE)
        self._data.append(value)

    def dequeue(self):
        """Lấy đầu hàng."""
        if not self._data:
            raise IndexError("hàng đợi rỗng")
        return self._data.pop(0)

    def peek(self):
        """Xem đầu hàng."""
        if not self._data:
            raise IndexError("hàng đợi rỗng")
        return self._data[0]

    def size(self):
        """Số phần tử."""
        return len(self._data)

    def is_full(self):
        """True nếu đã đủ capacity."""
        return len(self._data) == self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return list(self._data)


class QueueV2:
    """Giải pháp 2: cùng giao diện, cùng kết quả, cách làm khác, mọi thao tác trừ items() là O(1): khu chờ 100.000 chỗ,
    200.000 lượt thêm và 200.000 lượt lấy trong 1 giây. Chỉ tạo list lưu trữ một lần trong __init__; sau đó không append,
    pop, insert, del, cắt lát trên list đó."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._data = [None] * capacity
        self._head = 0
        self._count = 0

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self._count == self.capacity:
            raise ValueError(FULL_MESSAGE)
        vi_tri_cuoi = (self._head + self._count) % self.capacity
        self._data[vi_tri_cuoi] = value
        self._count += 1

    def dequeue(self):
        """Lấy đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        gia_tri = self._data[self._head]
        self._data[self._head] = None
        self._head = (self._head + 1) % self.capacity
        self._count -= 1
        return gia_tri

    def peek(self):
        """Xem đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        return self._data[self._head]

    def size(self):
        """Số phần tử."""
        return self._count

    def is_full(self):
        """True nếu đã đủ capacity."""
        return self._count == self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        ket_qua = []
        for i in range(self._count):
            ket_qua.append(self._data[(self._head + i) % self.capacity])
        return ket_qua


class Station:
    """Có sẵn. Ga cáp treo: hàng chờ queue và số vé đã cấp."""

    def __init__(self, queue):
        self.queue = queue
        self.issued = 0


def join(station, n_text):
    """n khách (1 đến 10) cùng xếp hàng, cấp vé "CT" + 4 chữ số. Sai báo ValueError("Số khách phải từ 1 đến 10");
    không đủ chỗ cho cả nhóm báo ValueError("Hàng chờ chỉ còn <r> chỗ") và không thêm ai. Trả về list vé."""
    chuoi_n = str(n_text).strip()
    try:
        n = int(chuoi_n)
    except ValueError:
        raise ValueError("Số khách phải từ 1 đến 10")

    if n < 1 or n > 10:
        raise ValueError("Số khách phải từ 1 đến 10")

    con_trong = station.queue.capacity - station.queue.size()
    if n > con_trong:
        raise ValueError(f"Hàng chờ chỉ còn {con_trong} chỗ")

    ds_ve = []
    for _ in range(n):
        station.issued += 1
        ve = f"CT{station.issued:04d}"
        station.queue.enqueue(ve)
        ds_ve.append(ve)
    return ds_ve


def board(station):
    """Một cabin rời ga: lấy tối đa CABIN khách đầu hàng, trả về list vé. Hàng trống báo ValueError("Không có khách đang chờ")."""
    if station.queue.size() == 0:
        raise ValueError("Không có khách đang chờ")

    so_khach = CABIN if station.queue.size() >= CABIN else station.queue.size()
    ds_ve = []
    for _ in range(so_khach):
        ds_ve.append(station.queue.dequeue())
    return ds_ve


def switch(station, cls):
    """Chuyển ga sang hàng chờ lớp cls (cùng capacity), giữ nguyên khách và thứ tự. Trả về hàng chờ mới."""
    hang_moi = cls(station.queue.capacity)
    for ve in station.queue.items():
        hang_moi.enqueue(ve)
    station.queue = hang_moi
    return hang_moi


def make_station(cls=QueueV1):
    """Có sẵn. Ga mẫu: sức chứa 12, đã có 8 khách."""
    station = Station(cls(12))
    join(station, "5")
    join(station, "3")
    return station


def workload(cls, n):
    """Có sẵn. Hàng chờ n chỗ: thêm đầy, lấy hết, làm hai vòng."""
    queue = cls(n)
    for _ in range(2):
        for k in range(n):
            queue.enqueue(k)
        while queue.size() > 0:
            queue.dequeue()


def benchmark(sizes):
    """Với từng n: đo (ms) workload trên QueueV1 và QueueV2. Trả về list bộ (n, ms 1, ms 2)."""
    ket_qua = []
    for n in sizes:
        bat_dau = timeit.default_timer()
        workload(QueueV1, n)
        ms1 = (timeit.default_timer() - bat_dau) * 1000

        bat_dau = timeit.default_timer()
        workload(QueueV2, n)
        ms2 = (timeit.default_timer() - bat_dau) * 1000

        ket_qua.append((n, ms1, ms2))
    return ket_qua