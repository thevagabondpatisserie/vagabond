# -*- coding: utf-8 -*-
"""v822 Màn Hôm nay của giám đốc (phương án B "Việc của anh trước"): phần THUẦN.

Anh Việt 15/12/2026: "anh quá mệt với việc phải nghĩ việc mỗi ngày". Màn gom ba thứ lên một
chỗ: việc đang chờ chính anh quyết, mỗi bộ phận đang ổn hay vướng (đọc từ các con số đã có trên
app, không thêm dữ liệu mới), và chi phí AI trong ngày. Đợt 2 mới thêm gợi ý việc và lời họp.
"""

# Mỗi chỉ số: mã, bộ phận, chữ hiện, màn mở khi bấm (khoá vgbGo), ngưỡng vàng, ngưỡng đỏ.
# Ngưỡng là số việc còn tồn: từ ngưỡng vàng thì "Cần xem", từ ngưỡng đỏ thì "Đang vướng".
BO_PHAN = (
	("sales", "Sales / Quầy"),
	("bep", "Bếp / Kho"),
	("marketing", "Marketing"),
	("ke_toan", "Kế toán / Thu mua"),
	("nhan_su", "Nhân sự"),
)
CHI_SO = (
	# ma, bo_phan, ten, mo, vang, do
	("chat", "sales", "Chat khách chưa trả lời", "HTK", 1, 5),
	("don_treo", "sales", "Đơn còn treo", "DTREO", 1, 5),
	# v1214: người nhắn lại khách là Sales, trước nằm nhầm ở Marketing (anh Việt hỏi 29/12/2026).
	("co_hoi", "sales", "Khách muốn mua chưa chốt", "HOMNAY", 1, 10),
	("dat_ban", "sales", "Đặt bàn chờ xác nhận", "DATBAN", 1, 3),
	("tru_kho", "bep", "Hoá đơn chưa trừ kho", "TRUKHO", 1, 20),
	("hang_tang", "bep", "Hàng tặng chờ duyệt", "DUYETTANG", 1, 5),
	("hoan_tien", "ke_toan", "Phiếu hoàn chờ chi", "PHHUY", 1, 3),
	("ung_vien", "nhan_su", "Ứng viên chưa ai gọi", "TD", 1, 5),
)
CHIP_BO_PHAN = {"g": "Ổn", "y": "Cần xem", "r": "Đang vướng", "x": "Chưa đọc được"}
THU_TU_MAU = {"r": 3, "y": 2, "g": 1, "x": 0}
TOI_DA_CHO_ANH = 6


def _so(v):
	"""Số nguyên không âm, hoặc None nếu không đọc được (khác 0: 0 là đã đọc và không có việc)."""
	if v is None or isinstance(v, bool):
		return None
	try:
		n = int(v)
	except (TypeError, ValueError):
		return None
	return n if n >= 0 else None


def mau_chi_so(so, vang, do):
	"""THUẦN: màu một chỉ số theo số việc còn tồn."""
	n = _so(so)
	if n is None:
		return "x"
	if n >= do:
		return "r"
	if n >= vang:
		return "y"
	return "g"


def viec_ca(xong, tong):
	"""THUẦN: chỉ số Việc của ca hôm nay. Chưa xong giữa ngày là bình thường nên chỉ vàng, không đỏ."""
	x, t = _so(xong), _so(tong)
	if x is None or t is None:
		return {"ma": "viec_ca", "ten": "Việc của ca hôm nay", "so": None, "chu": "Chưa đọc được",
			"mo": "NSCV", "mau": "x"}
	x = min(x, t)
	return {"ma": "viec_ca", "ten": "Việc của ca hôm nay", "so": t - x, "chu": "%d/%d việc xong" % (x, t),
		"mo": "NSCV", "mau": "g" if x == t else "y"}


def kiem_banh(kq, hom_nay):
	"""THUẦN: dòng Kiểm bánh cuối ngày từ kiem_cuoi_ngay.tong_quan(). Không có bảng nào thì None, bỏ dòng."""
	if not kq:
		return None
	return {"ma": "kiem_banh", "ten": "Kiểm bánh cuối ngày " + ("hôm nay" if kq.get("ngay") == str(hom_nay) else "hôm qua")
		+ ": " + kq["chi_tiet"], "so": kq["so"], "chu": kq["chu"], "mo": "KBD", "mau": kq["mau"]}


def bo_phan(so_lieu, viec_ca_hom_nay=None, kiem_banh_ngay=None):
	"""THUẦN: dựng các thẻ bộ phận.

	so_lieu: {ma chỉ số: số hoặc None (không đọc được)}. Mã thiếu trong so_lieu nghĩa là người
	xem không có quyền với chỉ số đó: bỏ dòng, không hiện số 0 giả. Bộ phận không còn dòng nào thì
	bỏ thẻ. Màu thẻ là màu xấu nhất trong các dòng đọc được."""
	ra = []
	for ma_bp, ten_bp in BO_PHAN:
		dong = []
		for ma, bp, ten, mo, vang, do in CHI_SO:
			if bp != ma_bp or ma not in so_lieu:
				continue
			n = _so(so_lieu.get(ma))
			dong.append({"ma": ma, "ten": ten, "so": n, "chu": "Chưa đọc được" if n is None else str(n),
				"mo": mo, "mau": mau_chi_so(n, vang, do)})
		if ma_bp == "sales" and kiem_banh_ngay is not None:
			dong.append(kiem_banh_ngay)
		if ma_bp == "nhan_su" and viec_ca_hom_nay is not None:
			dong.append(viec_ca_hom_nay)
		if not dong:
			continue
		doc_duoc = [d["mau"] for d in dong if d["mau"] != "x"]
		mau = max(doc_duoc, key=lambda m: THU_TU_MAU[m]) if doc_duoc else "x"
		ra.append({"ma": ma_bp, "ten": ten_bp, "mau": mau, "chip": CHIP_BO_PHAN[mau], "dong": dong})
	return ra


def cho_anh(ds, tong=None):
	"""THUẦN: mục Anh cần quyết. Việc quá hạn lâu nhất lên đầu, tối đa TOI_DA_CHO_ANH dòng."""
	ds = list(ds or [])
	ds.sort(key=lambda x: (str(x.get("ngay") or "9999"), str(x.get("ma") or "")))
	n = _so(tong)
	return {"ds": ds[:TOI_DA_CHO_ANH], "tong": n if n is not None else len(ds),
		"con_nua": max(0, (n if n is not None else len(ds)) - TOI_DA_CHO_ANH)}


def dau_trang(cho, cac_bo_phan, vc):
	"""THUẦN: ba con số đầu màn: Chờ anh, Bộ phận đang vướng, Việc của ca đã xong."""
	vuong = len([b for b in cac_bo_phan or [] if b.get("mau") == "r"])
	return {"cho_anh": (cho or {}).get("tong") or 0, "dang_vuong": vuong,
		"viec_xong": (vc or {}).get("chu") or ""}
