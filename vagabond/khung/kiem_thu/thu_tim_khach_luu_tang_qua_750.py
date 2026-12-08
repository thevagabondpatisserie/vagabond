"""v750 (Felix 08/12/2026, quầy TCV): hai lỗi bấm trên giao diện mới.

1. Ô tìm khách trên màn Tính tiền: gõ tên, mã khách, MST hay số điện thoại
   không thấy khách nào dù máy chủ trả đủ. Thẻ .card ở giao diện mới có kính
   mờ (backdrop-filter), nên hộp gợi ý position:fixed nằm trong thẻ bị tính
   theo thẻ, bị đẩy xuống và bị cắt mất. Đo trên site thật: ô nhập ở đỉnh 178,
   hộp gợi ý vẽ ở 401, điểm giữa hộp là phần tử khác.
2. Phiếu Thêm khách nhận quà: nút Lưu ở thanh đáy (.vf) nằm ngoài thân màn,
   mà sự kiện bấm chỉ gắn trên thân màn, nên bấm Lưu không làm gì.

Các ca chạy NGUYÊN tệp nguồn bằng node (hanh_vi/tim_khach_luu_tang_qua_750.js),
dữ liệu giả, rồi chốt kết quả ở đây.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
_KQ = {}


def _kq():
	if not _KQ:
		r = subprocess.run(
			["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tim_khach_luu_tang_qua_750.js")],
			capture_output=True,
		)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v750 Felix 08/12: gõ mã khách vào ô tìm khách trên màn Tính tiền thì hộp gợi ý nằm thẳng trong body, ngoài thẻ .card kính mờ, hiện đúng khách và bấm được để gắn khách")
def _tim_khach_ngoai_the():
	k = _kq()["tim_khach"]
	la("hộp gợi ý có, là con trực tiếp của body, không nằm trong thẻ",
		(k["co_hop"], k["hop_la_con_body"], k["hop_trong_the"]), (True, True, False))
	la("hiện đúng một dòng khách máy chủ trả", (k["so_dong"], k["chu"]), (1, True))
	la("bấm dòng khách thì hoá đơn gắn đúng mã khách", k.get("chon_khach"), "KL900001")
	la("vẽ lại màn không để sót hộp gợi ý cũ", k["so_hop_sau_ve_lai"], 1)


@ca("v750 Codex #687 P2: danh sách gợi ý đang mở mà rời màn Tính tiền bằng nút Back (ô tìm không phát blur) thì hộp gợi ý tự gỡ khỏi trang")
def _roi_man_go_hop():
	k = _kq()["tim_khach"]
	la("trước khi rời màn hộp đang có dòng khách", k["co_dong_truoc_khi_roi"], 1)
	la("rời màn: không còn hộp gợi ý nào trong body", k["so_hop_sau_khi_roi_man"], 0)


@ca("v750 Felix 08/12: máy chủ báo lỗi khi tìm khách thì hộp gợi ý nói rõ lỗi, không lặng lẽ đóng như không có khách")
def _tim_khach_loi_noi_ra():
	k = _kq()["tim_khach_loi"]
	la("hộp gợi ý hiện câu lỗi của máy chủ", (k["co_hop"], k["hop_la_con_body"], k["chu"], k["so_dong"]), (True, True, True, 0))


@ca("v750 Felix 08/12: phiếu Thêm khách nhận quà điền đủ, bấm nút Lưu ở thanh đáy (ngoài thân màn) thì thật sự gọi vagabond.tang_qua.luu và báo Đã lưu")
def _luu_tang_qua():
	k = _kq()["luu_tang_qua"]
	la("màn vẽ được", k["loi_ve"], "")
	la("nút Lưu nằm ngoài thân màn như màn thật", (k["co_nut"], k["nut_ngoai_than"]), (True, True))
	la("bấm Lưu gọi máy chủ đúng một lần", k["goi_luu"], 1)
	la("báo Đã lưu rồi về danh sách", k["bao"], ["Đã lưu", "back"])
