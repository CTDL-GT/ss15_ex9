"""So tai xe Xanh SM dung bang bam tu cai, co tu mo rong."""

import re


def normalize(code):
    """Chuan hoa ma nhap tay truoc khi kiem tra hoac tra cuu."""
    return code.strip().upper() if isinstance(code, str) else ""


def is_valid_code(code):
    """Nhan ma da chuan hoa; ma gom TX va 4 hoac 5 chu so."""
    return isinstance(code, str) and re.fullmatch(r"TX\d{4,5}", code) is not None


class HashTable:
    """Bang bam chaining, tu tang kich thuoc khi he so tai vuot 0.75."""

    def __init__(self, capacity=8):
        self._buckets = [[] for _ in range(max(4, capacity))]
        self._size = 0

    def _index(self, key, capacity=None):
        """Ham bam chuoi don gian, khong dung dict/set cua Python."""
        result = 0
        for char in key:
            result = (result * 31 + ord(char)) & 0xFFFFFFFF
        return result % (capacity if capacity is not None else len(self._buckets))

    def _find(self, key):
        bucket = self._buckets[self._index(key)]
        for entry in bucket:
            if entry[0] == key:
                return bucket, entry
        return bucket, None

    def get(self, key, default=None):
        _, entry = self._find(key)
        return entry[1] if entry is not None else default

    def contains(self, key):
        return self._find(key)[1] is not None

    def put(self, key, value):
        bucket, entry = self._find(key)
        if entry is not None:
            entry[1] = value
            return False
        # Resize thuong xuyen de giu thao tac tra cuu O(1) trung binh.
        if (self._size + 1) / len(self._buckets) > 0.75:
            self._resize(len(self._buckets) * 2)
            bucket = self._buckets[self._index(key)]
        bucket.append([key, value])
        self._size += 1
        return True

    def _resize(self, capacity):
        old_buckets = self._buckets
        self._buckets = [[] for _ in range(capacity)]
        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets[self._index(key)].append([key, value])

    def __len__(self):
        return self._size


class Driver:
    """Gia tri luu trong HashTable; cap nhat status tai cho, khong put lai."""

    def __init__(self, name, status="Nghỉ"):
        self.name = name
        self.status = status


class DriverRegistry:
    STATUSES = ("Sẵn sàng", "Đang chở khách", "Nghỉ")

    def __init__(self):
        self.drivers = HashTable()
        self._available_count = 0

    def register(self, code, name):
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        if self.drivers.contains(code):
            return f"Mã đã tồn tại: {code}"
        self.drivers.put(code, Driver(name))
        return f"Đã đăng ký {code}: {name}"

    def set_status(self, code, status):
        # Kiem tra status truoc thao tac tra cuu tai xe theo yeu cau nghiep vu.
        if status not in self.STATUSES:
            return f"Trạng thái không hợp lệ: {status}"
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        driver = self.drivers.get(code)
        if driver is None:
            return f"Không có tài xế {code}"
        if driver.status != status:
            if driver.status == "Sẵn sàng":
                self._available_count -= 1
            if status == "Sẵn sàng":
                self._available_count += 1
            # Driver la doi tuong mutable, nen cap nhat khong can put lai vao bang.
            driver.status = status
        return f"{code}: {status}"

    def lookup(self, code):
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        driver = self.drivers.get(code)
        if driver is None:
            return f"Không có tài xế {code}"
        return f"{code} | {driver.name} | {driver.status}"

    def count_available(self):
        return self._available_count


# Ten tieng Viet ngan gon de dung trong bai va tuong thich khi giang vien goi.
SoTaiXe = DriverRegistry


if __name__ == "__main__":
    registry = DriverRegistry()
    print(registry.register("TX1001", "Nguyễn Văn An"))
    print(registry.register("TX1002", "Trần Thị Bình"))
    print(registry.register("tx1001", "Tên khác"))
    print(registry.register("TX12A4", "Mã sai"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("TX1002", "Sẵn sàng"))
    print(registry.set_status("TX1002", "Đang chở khách"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("TX9999", "Sẵn sàng"))
    print(registry.set_status("TX1001", "Bay"))
    print(registry.lookup("TX1002"), "/", registry.lookup("TX7777"))
    print(f"Đang sẵn sàng: {registry.count_available()}")
