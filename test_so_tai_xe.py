from so_tai_xe import DriverRegistry, HashTable, is_valid_code, normalize


def test_normalize_and_validation():
    assert normalize(" tx1002 ") == "TX1002"
    assert all(is_valid_code(code) for code in ("TX1001", "TX54321"))
    assert all(not is_valid_code(code) for code in ("", "TX", "TX123", "TX123456", "TX12A4", "AB1234"))


def test_hash_table_put_get_and_resize():
    table = HashTable(capacity=4)
    for number in range(10):
        table.put(f"TX{number:04d}", number)
    assert len(table) == 10
    assert table.contains("TX0009")
    assert table.get("TX0009") == 9
    assert table.get("missing") is None


def test_register_normalizes_and_rejects_duplicate_without_overwrite():
    registry = DriverRegistry()
    assert registry.register(" tx1002 ", "Trần Thị Bình") == "Đã đăng ký TX1002: Trần Thị Bình"
    assert registry.register("Tx1002", "Tên khác") == "Mã đã tồn tại: TX1002"
    assert registry.lookup("TX1002") == "TX1002 | Trần Thị Bình | Nghỉ"


def test_register_rejects_invalid_code():
    registry = DriverRegistry()
    assert registry.register("TX12A4", "Tên") == "Mã không hợp lệ: TX12A4"
    assert len(registry.drivers) == 0


def test_status_transitions_count_once_and_rejections_do_not_change_count():
    registry = DriverRegistry()
    registry.register("TX1001", "Nguyễn Văn An")
    assert registry.set_status("TX1001", "Sẵn sàng") == "TX1001: Sẵn sàng"
    assert registry.set_status("TX1001", "Sẵn sàng") == "TX1001: Sẵn sàng"
    assert registry.count_available() == 1
    assert registry.set_status("TX1001", "Nghỉ") == "TX1001: Nghỉ"
    assert registry.count_available() == 0
    assert registry.set_status("TX1001", "Bay") == "Trạng thái không hợp lệ: Bay"
    assert registry.set_status("TX9999", "Sẵn sàng") == "Không có tài xế TX9999"
    assert registry.count_available() == 0


def test_lookup_messages_and_normalized_status():
    registry = DriverRegistry()
    registry.register("TX1002", "Trần Thị Bình")
    registry.set_status("TX1002", "Đang chở khách")
    assert registry.lookup(" Tx1002 ") == "TX1002 | Trần Thị Bình | Đang chở khách"
    assert registry.lookup("TX7777") == "Không có tài xế TX7777"
