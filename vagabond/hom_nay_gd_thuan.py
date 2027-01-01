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
TOI_DA_CHO_ANH = 5

# Dòng bộ phận đang vàng hay đỏ thì kèm một câu: AI làm GÌ (anh Việt 31/12/2026: "lắm việc rồi mà không có đề xuất hành
# động"). Mỗi mã trong CHI_SO, cộng viec_ca và kiem_banh, phải có một câu; ca thu_viec_giam_doc_1306 giữ điều đó.
DE_XUAT_BP = {
	"chat": "Sales trong ca trả lời hết chat đang chờ, khách chờ lâu trả lời trước.",
	"don_treo": "Sales mở từng đơn xem lý do chưa ghi sổ rồi bổ sung phần thiếu.",
	"co_hoi": "Sales nhắn lại từng khách, hỏi còn muốn đặt không.",
	"dat_ban": "Sales gọi khách rồi bấm xác nhận bàn.",
	"kiem_banh": "Quầy chưa chốt thì chốt, món lệch thì đếm lại rồi ghi lý do.",
	"tru_kho": "Kế toán lọc Kho đủ để trừ bù rồi bấm Trừ bù. Món chưa có hàng thì Kho kiểm phiếu nhập, điều chuyển còn thiếu.",
	"hang_tang": "Giám đốc xem lý do tặng rồi duyệt hoặc trả lại.",
	"hoan_tien": "Kế toán chuyển tiền cho khách rồi ghi nhận đã chi.",
	"ung_vien": "Người tuyển dụng gọi hồ sơ mới nộp trước, hồ sơ không hợp thì đóng.",
	"viec_ca": "Quản lý ca nhắc người còn việc trước giờ ra ca.",
}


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
		dong = [dict(d, de_xuat=DE_XUAT_BP[d["ma"]] if d["mau"] in ("y", "r") else "") for d in dong]
		doc_duoc = [d["mau"] for d in dong if d["mau"] != "x"]
		mau = max(doc_duoc, key=lambda m: THU_TU_MAU[m]) if doc_duoc else "x"
		ra.append({"ma": ma_bp, "ten": ten_bp, "mau": mau, "chip": CHIP_BO_PHAN[mau], "dong": dong})
	return ra


def tach_luot(ds):
	"""THUẦN (anh Việt 31/12/2026: "Kế toán duyệt mà cũng báo anh làm gì"): (việc tới lượt người xem, {bên khác: số việc}).

	Nơi sinh dòng ghi `ben_cho` khi đang chờ người khác bấm. Dòng không ghi thì coi là việc của người xem: thà hiện dư một
	dòng còn hơn giấu mất một việc thật đang chờ giám đốc."""
	cua, khac = [], {}
	for x in ds or []:
		ai = str(x.get("ben_cho") or "").strip()
		if ai:
			khac[ai] = khac.get(ai, 0) + 1
		else:
			cua.append(x)
	return cua, khac


def don_nhan_su(ds, dem):
	"""THUẦN: dòng gom đơn nhân sự (mo = duyet) chỉ đếm đơn mà chính người xem phải duyệt. dem: {loại đơn: số đơn} theo
	đúng luật nhắc duyệt (nhac_duyet_ns.nguoi_nhan); None là đọc hỏng, giữ nguyên dòng. Không có đơn nào thì là việc của
	quản lý bộ phận."""
	if dem is None:
		return list(ds or [])
	ra = []
	for x in ds or []:
		if x.get("loai") == "yeu_cau_ns" and x.get("mo") == "duyet":
			n = int(dem.get(x.get("ma")) or 0)
			x = dict(x, phu="%d đơn" % n) if n else dict(x, ben_cho="Quản lý bộ phận")
		ra.append(x)
	return ra


# Nên làm gì với từng loại việc tới lượt giám đốc. Hồ sơ thanh toán không nằm ở đây: câu đề xuất lấy từ kết quả rà.
NEN_LAM = {
	"tra_truoc": "So số tiền với đơn mua rồi duyệt hoặc trả lại.",
	"nop_quy": "Đếm đúng số tiền rồi ký nhận; lệch thì ghi lý do.",
	"hang_tang": "Xem lý do tặng rồi duyệt hoặc trả lại.",
	"doi_soat_duyet": "So tệp với kỳ đối soát rồi duyệt; tệp lạ thì từ chối.",
	"du_chi": "Xem kết quả rà từng nhà cung cấp rồi duyệt cả đợt.",
	"bai_dang": "Đọc bài, duyệt hoặc trả lại kèm góp ý.",
	"onboard": "Xem lương và ngày bắt đầu rồi duyệt.",
	"ho_so_nv": "Mở hồ sơ, xem phần còn thiếu.",
	"thu_viec": "Xem kết quả đánh giá rồi duyệt.",
	"yeu_cau_ns": "Mở danh sách, duyệt hoặc từ chối từng đơn.",
	"brief": "Xem bản thiết kế, duyệt hoặc yêu cầu sửa.",
	"ke_hoach_mkt": "Xem kế hoạch và ngân sách rồi duyệt.",
	"giam_gia_app": "Xem mức giảm rồi duyệt hoặc trả lại.",
	"goi_y": "Mở việc, làm xong thì bấm báo xong.",
	"lich_tuan": "Mở lịch tuần của mình xem một lần là xong.",
	"de_xuat_mon": "Đọc lý do trả lại, sửa rồi gửi lại.",
	"tim_khach_si": "Liên hệ quán rồi ghi kết quả.",
	"tai_san": "Kiểm tài sản rồi bấm Nhận tài sản.",
	"chu_ky": "Ký trên màn hoặc chụp chữ ký một lần là xong.",
	"xe_giao": "Mang xe đi làm, xong khai ở Chi phí xăng xe - sửa xe.",
}
NEN_LAM_CHUNG = "Mở ra xem rồi xử lý."
# Một loại việc gồm nhiều việc khác nhau (ô `muc` của dòng) thì mỗi việc một câu: khoản khai chờ duyệt không phải là mang xe đi làm.
NEN_LAM_MUC = {
	("xe_giao", "duyet"): "Xem ảnh hoá đơn và khoản khai trước: đúng thì duyệt, khai trùng hay sai thì từ chối.",
	("xe_giao", "km"): "Chụp đồng hồ xe, app tự điền số km.",
	("xe_giao", "bao_hiem"): "Mua bảo hiểm mới rồi chụp giấy vào hồ sơ xe.",
	("xe_giao", "kiem_dinh"): "Mang xe đi kiểm định khí thải rồi chụp giấy vào hồ sơ xe.",
}


def nen_lam(x):
	"""THUẦN: câu Nên làm của một dòng việc, theo đúng việc trong loại trước, rồi mới theo loại."""
	loai = "tra_truoc" if x.get("loai") == "ho_so_tt" else x.get("loai")
	return NEN_LAM_MUC.get((loai, x.get("muc"))) or NEN_LAM.get(loai, NEN_LAM_CHUNG)


MAU_RA = {"Dat": ("Nên duyệt", "#067647"), "Can xem": ("Cần xem", "#b54708"), "Bi chan": ("Chưa nên duyệt", "#b42318")}


def _cau_ra(r):
	"""THUẦN: câu đề xuất cho một hồ sơ từ kết quả rà ra_app (muc, ly)."""
	ly = [x.get("cau") for x in r.get("ly") or [] if x.get("cau")]
	them = " Còn %d điểm nữa." % (len(ly) - 1) if len(ly) > 1 else ""
	if r.get("muc") == "Dat":
		return "Duyệt được, hệ thống rà không thấy điểm bất thường."
	if r.get("muc") == "Bi chan":
		return "Nên trả lại. " + (ly[0] if ly else "Mở hồ sơ xem lý do.") + them
	return "Xem trước khi duyệt. " + (ly[0] if ly else "") + them


def cho_anh(ds, ra=None, dem_ns=None):
	"""THUẦN: khối Anh cần quyết. Chỉ việc tới lượt giám đốc, mỗi dòng kèm `de_xuat` (nên làm gì).

	ra: kết quả rà hồ sơ thanh toán (ra_app.ra_het), None là đọc hỏng. Các hồ sơ Nên duyệt gom MỘT dòng (kieu = ra) mở
	màn Rà hồ sơ chờ duyệt; hồ sơ khác mỗi hồ sơ một dòng kèm lý do. Thứ tự: gom duyệt nhanh, hồ sơ phải xem, rồi việc
	khác cũ trước. Trả đủ mọi dòng, màn hiện TOI_DA_CHO_ANH dòng đầu, phần sau thu gọn."""
	cua, khac = tach_luot(don_nhan_su(ds, dem_ns))
	theo = {r.get("ma"): r for r in ra or []}
	nen, xem, con = [], [], []
	for x in cua:
		r = theo.get(x.get("ma")) if x.get("loai") == "ho_so_tt" and not x.get("phieu_chi") else None
		if r is not None and not r.get("ky_duoc"):
			khac["Giám đốc khác"] = khac.get("Giám đốc khác", 0) + 1
		elif r is not None:
			nhan, mau = MAU_RA.get(r.get("muc"), MAU_RA["Can xem"])
			(nen if r.get("muc") == "Dat" else xem).append(dict(x, de_xuat=_cau_ra(r), nhan_tt=nhan, mau=mau, muc=r.get("muc")))
		elif x.get("loai") == "ho_so_tt" and not x.get("phieu_chi"):
			con.append(dict(x, de_xuat="Chưa rà được hồ sơ này. Mở hồ sơ xem trước khi duyệt."))
		else:
			con.append(dict(x, de_xuat=nen_lam(x)))
	if len(nen) > 1:
		nen = [{"kieu": "ra", "loai": "ho_so_tt", "ma": "", "so": len(nen), "phu": "%d hồ sơ thanh toán duyệt được" % len(nen),
			"nhom": "", "ngay": "", "tien": sum(float(x.get("tien") or 0) for x in nen), "nhan_tt": MAU_RA["Dat"][0], "mau": MAU_RA["Dat"][1],
			"de_xuat": "Duyệt một lần cả nhóm, hệ thống rà không thấy điểm bất thường."}]
	cu = lambda x: (str(x.get("ngay") or "9999"), str(x.get("ma") or ""))  # noqa: E731
	xem.sort(key=lambda x: (x["muc"] != "Bi chan",) + cu(x))
	con.sort(key=cu)
	ds = nen + xem + con
	return {"ds": ds, "tong": len(ds), "hien": TOI_DA_CHO_ANH, "khac": sum(khac.values()),
		"khac_ai": [k for k, _n in sorted(khac.items(), key=lambda t: (-t[1], t[0]))]}


def dau_trang(cho, cac_bo_phan, vc):
	"""THUẦN: ba con số đầu màn: Chờ anh, Bộ phận đang vướng, Việc của ca đã xong."""
	vuong = len([b for b in cac_bo_phan or [] if b.get("mau") == "r"])
	return {"cho_anh": (cho or {}).get("tong") or 0, "dang_vuong": vuong,
		"viec_xong": (vc or {}).get("chu") or ""}
