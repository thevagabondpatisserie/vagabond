# -*- coding: utf-8 -*-
"""v619: tin tuần "Dữ liệu hao hụt" cho nhóm kế toán (anh Việt duyệt mẫu 28/10/2026).

Anh Việt muốn kế toán kiểm soát hao hụt (thực dùng so với công thức), vì hao hụt
chiếm phần lớn giá vốn. Rà site 28/10/2026 (claude/ra-du-lieu-hao-hut-bom): chưa
đủ dữ liệu để tính. Hoàn tất lệnh trừ nguyên liệu ĐÚNG theo công thức, nên hao
hụt thật chỉ đo được bằng kiểm kê kho bếp; mà kho bếp ít khi được đếm, bếp Pastry
ghi ít lệnh, bếp ghi số thực tế bằng đúng số làm, giá vốn một món lệch nhau giữa
các kho. Bước 1 (tin này): mỗi sáng thứ Hai báo kế toán các chỗ còn thiếu để Khải
và bếp sửa. Bước 2 (tin hao hụt quy ra tiền) chỉ làm khi đã có vài tuần đếm đều.

Năm phần, mỗi phần chỉ hiện khi có việc:
  1. Bánh bán ra trong tuần mà 14 ngày gần đây không có lệnh sản xuất.
  2. Lệnh hoàn tất ghi số thực tế bằng đúng số làm (từ 5 lệnh và 90% trở lên):
     cả bếp không cân, không phải một mẻ tình cờ đủ số.
  3. Kho bếp quá 7 ngày chưa kiểm kê, hay lần kiểm cuối dưới 5 dòng.
  4. Nguyên liệu trong công thức đang dùng có giá vốn lệch nhau từ 3 lần giữa các kho.
  5. Bán thành phẩm trong công thức mà chưa có công thức riêng; số công thức đã khai
     phần trăm hao hụt cho phép.
Tuần nào đủ hết thì tin chỉ còn một dòng "Dữ liệu tuần này đủ để tính hao hụt".

v807 (Khải vướng tin tuần 07/12 - 13/12/2026, anh Việt giao sửa 14/12): mỗi dòng chỉ nói
đúng điều dữ liệu chứng minh.
  - Món bán phân loại theo cấu hình SẴN CÓ (is_stock_item, Product Bundle, đường trừ của
    hoá đơn), không theo tên. Món giữ tồn mới xét "không thấy phiếu hoàn tất lệnh trong
    14 ngày", kèm nguồn nhập khác (điều chuyển, mua, kiểm kê) để người xem tự xét, máy
    không tự coi là đã giải quyết. Món không giữ tồn có công thức (đồ uống pha theo bill)
    không bị nhắc làm lệnh: vào nhóm "chưa xác minh tiêu hao", đếm phần bán và số hoá
    đơn riêng, không suy từ cờ "Chưa trừ kho" của cả hoá đơn.
  - Bỏ kết luận "không cân": chỉ là dấu hiệu "số nhập kho trùng số của lệnh", tách theo
    đơn vị (cân đong hay đếm cái); đơn vị đếm trùng số là thường, không nhắc bếp.
  - % hao hụt 0 không bị gọi là "chưa khai" vì cơ sở dữ liệu không phân biệt hai việc đó.
  - Tin, báo cáo, Excel cùng kỳ (tu, den), ghi giờ đọc; link mở đúng kỳ của tin.
  - Hết cảnh báo KHÔNG có nghĩa đủ dữ liệu tính hao hụt.

Mỗi phép tính là hàm THUẦN để kiểm thử không cần site. Phần đọc dữ liệu nuốt lỗi
(Error Log "Vagabond: tin kho hao hụt"), không làm hỏng lịch khác.
"""

from vagabond.tin_kho import ngay_vn, so

NGAY_SX_XET = 14
SO_LENH_TOI_THIEU = 5
TY_LE_KHONG_CAN = 0.9
NGAY_CHUA_DEM = 7
DONG_DEM_TOI_THIEU = 5
LAN_LECH_GIA = 3.0
LECH = 0.0005
TIEN_TO_KHO_BEP = ("Baker", "Pastry", "Kho Lab")
# Đơn vị cân đong: trùng số của lệnh mới là dấu hiệu có thể không cân. Đơn vị đếm (cái, ly,
# món) trùng số là chuyện thường.
DVT_CAN_DONG = {"gram", "gam", "g", "kg", "ml", "milliliter", "l", "lít", "lit", "liter", "litre"}
DVT_NGAN = {"gram": "g", "gam": "g", "g": "g", "ml": "ml", "milliliter": "ml", "kg": "kg", "lít": "lít", "lit": "lít"}


# ------------------------------------------------------------------ THUẦN

def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def ten_kho_ngan(kho):
	"""THUẦN: "Pastry - Thành phẩm - TV" -> "Pastry thành phẩm"; "Kho Lab - TV" -> "Lab";
	"Kho tổng 307 - TV" -> "Kho tổng 307"."""
	t = str(kho or "").strip()
	if t.endswith(" - TV"):
		t = t[:-5]
	phan = [p.strip() for p in t.split(" - ") if p.strip()]
	if not phan:
		return ""
	# "Kho D1", "Kho Lab" bỏ chữ Kho; "Kho tổng 307" giữ nguyên (bỏ thì còn "tổng 307").
	dau = phan[0][4:] if phan[0].startswith("Kho ") and phan[0][4:5].isupper() else phan[0]
	return " ".join([dau] + [p[:1].lower() + p[1:] for p in phan[1:]])


def ten_bep_kho(kho):
	"""THUẦN: tên bếp (hay điểm) của một kho thành phẩm: "Baker - Thành phẩm - TV" -> "Baker"."""
	return ten_kho_ngan(kho).split(" ")[0] if ten_kho_ngan(kho) else ""


def la_kho_bep(kho):
	"""THUẦN: kho của ba bếp (Baker, Pastry, Lab), nơi cần đếm để biết thực dùng."""
	return str(kho or "").startswith(TIEN_TO_KHO_BEP)


def ten_gon(ten, toi_da=5, don_vi="món"):
	"""THUẦN: "A, B, C và 4 món khác" (tối đa toi_da tên)."""
	ds = [str(x) for x in (ten or []) if str(x or "").strip()]
	if len(ds) <= toi_da:
		return ", ".join(ds)
	return "%s và %d %s khác" % (", ".join(ds[:toi_da]), len(ds) - toi_da, don_vi)


GIU_TON = "giu_ton"
CHUA_XAC_MINH = "chua_xac_minh"
DA_TRU_CT = "da_tru_ct"


def da_tru_theo_ct(can_mon, chot, chua_tru, doi=()):
	"""THUẦN (v1134): dòng bán món không giữ tồn đã trừ nguyên liệu theo công thức chưa.

	can_mon: {(mã, kho): số} nguyên liệu của RIÊNG món này (tru_nvl_cong_thuc.bung_cong_thuc);
	chot: {(mã, kho): số} đã chốt trên hoá đơn lúc ghi sổ, None là tờ chưa qua luồng này;
	chua_tru: hoá đơn còn "Chưa trừ kho"; doi: mã có thể bị dòng đổi sữa thay hết.
	Không suy từ cờ của cả hoá đơn (Codex 7687204929): MỌI nguyên liệu của món phải có mặt
	trong số đã chốt."""
	if int(_f(chua_tru)) or not chot or not can_mon:
		return False
	return all(k in chot or k[0] in doi for k in can_mon) and any(k in chot for k in can_mon)


def loai_dong_ban(x):
	"""THUẦN: đường tiêu hao của MỘT dòng bán, chỉ từ cấu hình sẵn có trên dòng.

	x: {"ton": is_stock_item của món}. Thiếu "ton" (dữ liệu cũ) coi là món giữ tồn.
	- GIU_TON: món giữ tồn, hoá đơn trừ chính món đó; nguồn là phiếu hoàn tất lệnh.
	- CHUA_XAC_MINH: món không giữ tồn. Mọi dòng loại này đều chưa xác minh tiêu hao,
	  kể cả khi món ĐANG có bộ sản phẩm hay hoá đơn có cờ trừ kho (Codex 7687204929):
	  bộ sản phẩm đọc theo cấu hình HIỆN TẠI và cờ trừ kho là của CẢ hoá đơn, không
	  chứng minh dòng này đã trừ thành phần. Báo cáo không truy sổ theo dòng, nên chỉ
	  ghi kèm cấu hình ("bo") để người xử lý biết chỗ xem, không tự loại món khỏi nhóm.
	- DA_TRU_CT (v1134): dòng có dấu "da_ct" do da_tru_theo_ct chứng minh, không nhắc nữa."""
	ton = x.get("ton")
	if ton is None or int(_f(ton)):
		return GIU_TON
	if x.get("da_ct"):
		return DA_TRU_CT
	return CHUA_XAC_MINH


def nhan_dvt(dvt):
	"""THUẦN: chữ đơn vị để in; trống thì "chưa rõ đơn vị" (không đoán là cái hay gram)."""
	d = str(dvt or "").strip()
	return d.lower() if d else "chưa rõ đơn vị"


def so_theo_dvt(gom):
	"""THUẦN: {đơn vị: số} thành "57 cái, 200 gram": KHÔNG cộng chung các đơn vị khác nhau."""
	return ", ".join("%s %s" % (so(v), k) for k, v in sorted(gom.items(), key=lambda kv: (-kv[1], kv[0])) if v > LECH)


def mon_ban_chua_lenh(ban, da_lam, nhap_khac=None):
	"""THUẦN: món GIỮ TỒN bán trong tuần mà không thấy phiếu hoàn tất lệnh gần đây.

	ban: [{"ma","ten","sl" (stock_qty),"dvt" (stock_uom),"ton","bo","tru","hd"}] dòng bán món có
	công thức đang dùng; chỉ dòng GIU_TON được xét. da_lam: tập mã có phiếu hoàn tất lệnh
	trong NGAY_SX_XET ngày. nhap_khac: {mã: [nguồn nhập khác]} chỉ để ghi kèm, KHÔNG làm món
	ra khỏi danh sách (máy không biết số nhập đó có đủ bán không).
	Số lượng giữ theo ĐƠN VỊ KHO của từng món (Codex 7687204929): không gọi mọi món là cái,
	không cộng chung cái với gram. Trả {"mon","tong_mon","theo_dvt","tong_theo_dvt",
	"ds":[(tên, số, đơn vị)],"co_nhap_khac"}, bán nhiều nhất lên đầu."""
	gom = {}
	for b in ban or []:
		if loai_dong_ban(b) != GIU_TON:
			continue
		ma = b.get("ma")
		if not ma:
			continue
		o = gom.setdefault(ma, {"ten": (b.get("ten") or ma).strip(), "sl": 0.0, "dvt": ""})
		o["sl"] += _f(b.get("sl"))
		if not o["dvt"] and b.get("dvt"):
			o["dvt"] = str(b["dvt"]).strip()
	co = {m: v for m, v in gom.items() if v["sl"] > LECH}
	thieu_ma = [m for m in co if m not in (da_lam or set())]
	thieu = sorted(((co[m]["ten"], co[m]["sl"], nhan_dvt(co[m]["dvt"])) for m in thieu_ma), key=lambda x: (-x[1], x[0]))
	theo, tong = {}, {}
	for m, v in co.items():
		k = nhan_dvt(v["dvt"])
		tong[k] = tong.get(k, 0.0) + v["sl"]
		if m in thieu_ma:
			theo[k] = theo.get(k, 0.0) + v["sl"]
	khac = sum(1 for m in thieu_ma if (nhap_khac or {}).get(m))
	return {"mon": len(thieu), "tong_mon": len(co), "theo_dvt": theo, "tong_theo_dvt": tong, "ds": thieu,
		"co_nhap_khac": khac}


def ban_chua_xac_minh(ban):
	"""THUẦN: món không giữ tồn, có công thức, bán ra mà chưa xác minh được tiêu hao.

	Đếm PHẦN bán (tổng số lượng) và SỐ HOÁ ĐƠN riêng: một hoá đơn hai ly là 2 phần, 1
	hoá đơn; hai món trong cùng một hoá đơn thì tổng hoá đơn chỉ đếm hoá đơn đó một lần.
	Số lượng theo đơn vị kho của món (stock_uom), không cộng chung đơn vị khác nhau.
	Trả {"mon","theo_dvt","hd","ds":[(tên, số, số hoá đơn, đang có bộ sản phẩm, đơn vị)]}."""
	gom, tat_ca_hd = {}, set()
	for b in ban or []:
		ma = b.get("ma")
		if not ma or loai_dong_ban(b) != CHUA_XAC_MINH:
			continue
		o = gom.setdefault(ma, {"ten": (b.get("ten") or ma).strip(), "sl": 0.0, "hd": set(), "bo": 0, "dvt": ""})
		if not o["dvt"] and b.get("dvt"):
			o["dvt"] = str(b["dvt"]).strip()
		o["sl"] += _f(b.get("sl"))
		if b.get("hd"):
			o["hd"].add(b["hd"])
		if int(_f(b.get("bo"))):
			o["bo"] = 1
	ds, theo = [], {}
	for v in gom.values():
		if v["sl"] > LECH:
			k = nhan_dvt(v["dvt"])
			ds.append((v["ten"], v["sl"], len(v["hd"]), v["bo"], k))
			theo[k] = theo.get(k, 0.0) + v["sl"]
			tat_ca_hd |= v["hd"]
	ds.sort(key=lambda x: (-x[1], x[0]))
	return {"mon": len(ds), "theo_dvt": theo, "hd": len(tat_ca_hd), "ds": ds}


NGUON_NHAP = {"Material Transfer": "điều chuyển", "Material Receipt": "nhập kho", "Repack": "đóng gói lại",
	"Purchase Receipt": "mua", "Purchase Invoice": "mua", "Stock Reconciliation": "kiểm kê",
	"Delivery Note": "trả hàng", "Sales Invoice": "trả hàng", "Material Transfer for Manufacture": "điều chuyển"}


def nguon_nhap_khac(dong):
	"""THUẦN: {mã: [nguồn]} từ các dòng nhập (số dương) KHÔNG phải hoàn tất lệnh.

	dong: [{"ma","loai" (voucher_type),"muc_dich" (purpose của Stock Entry)}]."""
	ra = {}
	for r in dong or []:
		ma, loai = r.get("ma"), r.get("loai") or ""
		if not ma:
			continue
		if loai == "Stock Entry":
			md = r.get("muc_dich") or ""
			if md == "Manufacture":
				continue
			ten = NGUON_NHAP.get(md, "phiếu kho khác")
		else:
			ten = NGUON_NHAP.get(loai, "chứng từ khác")
		ds = ra.setdefault(ma, [])
		if ten not in ds:
			ds.append(ten)
	return {k: sorted(v) for k, v in ra.items()}


def nhom_dvt(dvt):
	"""THUẦN: "can_dong" (gram, ml...), "dem" (cái, ly, món...) hay "khong_ro" (trống)."""
	d = str(dvt or "").strip().lower()
	if not d:
		return "khong_ro"
	return "can_dong" if d in DVT_CAN_DONG else "dem"


def ghi_bang_so_lenh(p):
	"""THUẦN: phiếu hoàn tất có số nhập kho trùng đúng số của LỆNH (dấu hiệu không cân).

	p: {"lam","thuc_te","ke_hoach"}: lam = fg_completed_qty, thuc_te = số nhập kho của
	dòng thành phẩm, ke_hoach = số lượng của lệnh sản xuất (Work Order).

	Codex 4404477889: kho_san_xuat.so_hoan_tat cân DƯ thì ghi số cân vào cả hai ô (kế
	hoạch 100, cân 110 lưu 110 và 110), nên "hai ô bằng nhau" không phân biệt được mẻ cân
	thật với mẻ chép số. Số của lệnh thì không bị ghi đè: chỉ tính khi số nhập kho trùng
	luôn số của lệnh, đúng con số ô cân điền sẵn. Cân dư (110 > 100), cân thiếu, mẻ lẻ của
	lệnh nhiều mẻ, phiếu không gắn lệnh: không tính, thà sót còn hơn trách nhầm bếp."""
	lam, tt, kh = _f(p.get("lam")), _f(p.get("thuc_te")), _f(p.get("ke_hoach"))
	return lam > LECH and kh > LECH and abs(lam - tt) <= LECH and abs(tt - kh) <= LECH


def lenh_khong_can(phieu):
	"""THUẦN: phiếu hoàn tất lệnh có số nhập kho trùng đúng số của lệnh (ghi_bang_so_lenh).

	phieu: [{"kho","lam","thuc_te","ke_hoach"}] (xem ghi_bang_so_lenh).
	Trả None khi chưa đủ dấu hiệu (dưới SO_LENH_TOI_THIEU lệnh, hay dưới TY_LE_KHONG_CAN):
	vài mẻ đủ số là chuyện thường. Có thì {"bang","tong","theo_bep":[(bếp, số)]}.

	v807: chỉ là DẤU HIỆU cần kiểm, không phải kết luận "không cân"; và CHỈ xét thành phẩm có
	đơn vị kho cân đong. Đơn vị đếm (cái, ly) trùng số của lệnh là thường; thiếu đơn vị thì
	không biết có cân hay không nên không nhắc bếp (Codex 7687204929)."""
	ds = [p for p in phieu or [] if _f(p.get("lam")) > LECH and nhom_dvt(p.get("dvt")) == "can_dong"]
	if len(ds) < SO_LENH_TOI_THIEU:
		return None
	bang = [p for p in ds if ghi_bang_so_lenh(p)]
	if len(bang) < TY_LE_KHONG_CAN * len(ds):
		return None
	dem = {}
	for p in bang:
		b = ten_bep_kho(p.get("kho")) or "Khác"
		dem[b] = dem.get(b, 0) + 1
	return {"bang": len(bang), "tong": len(ds), "theo_bep": sorted(dem.items(), key=lambda x: (-x[1], x[0]))}


def kho_chua_dem(kho_bep, lan_cuoi, moc):
	"""THUẦN: kho bếp chưa đếm đủ.

	kho_bep: [tên kho]; lan_cuoi: {kho: {"ngay", "dong"}} của lần kiểm kê đã ghi sổ gần nhất;
	moc: ngày cuối của tuần báo (Chủ nhật), để số trong tin khớp với tuần ghi ở tiêu đề.
	Một kho cần nhắc khi chưa đếm lần nào, lần cuối quá NGAY_CHUA_DEM ngày, hay lần cuối
	dưới DONG_DEM_TOI_THIEU dòng. Trả [chuỗi], kho chưa đếm lần nào lên đầu, rồi cũ nhất."""
	from datetime import date as _d

	def _ngay(x):
		if isinstance(x, _d):
			return x
		return _d.fromisoformat(str(x)[:10])

	hn = _ngay(moc)
	ra = []
	for k in kho_bep or []:
		lc = (lan_cuoi or {}).get(k) or {}
		ten = ten_kho_ngan(k)
		if not lc.get("ngay"):
			ra.append((0, _d.min, "%s chưa kiểm lần nào" % ten))
			continue
		n = _ngay(lc["ngay"])
		dong = int(_f(lc.get("dong")))
		if (hn - n).days > NGAY_CHUA_DEM:
			ra.append((1, n, "%s từ %s" % (ten, ngay_vn(n)) + (" (chỉ %d dòng)" % dong if dong < DONG_DEM_TOI_THIEU else "")))
		elif dong < DONG_DEM_TOI_THIEU:
			ra.append((1, n, "%s %s (chỉ %d dòng)" % (ten, ngay_vn(n), dong)))
	ra.sort(key=lambda x: (x[0], x[1], x[2]))
	return [x[2] for x in ra]


def lan_dem_cuoi(phieu_kk, dieu_chinh):
	"""THUẦN: {kho: {"ngay", "dong"}} của lần kiểm kê gần nhất từng kho, cho kho_chua_dem.

	phieu_kk: [{"kho", "ngay", "dong"}] phiếu kiểm kê đã ghi sổ, dong = số món ĐÃ ĐẾM (kể cả món
	khớp sổ mà ERPNext bỏ khỏi điều chỉnh tồn). dieu_chinh: [{"kho", "ngay", "dong"}] mọi điều chỉnh
	tồn đã ghi sổ, cả cái sinh từ phiếu lẫn cái làm thẳng trên Desk. Ngày gần nhất thắng. Cùng kho
	cùng ngày thì cộng dòng các phiếu, cộng riêng dòng điều chỉnh, rồi lấy số lớn hơn: điều chỉnh sinh
	từ phiếu là một phần của chính lần đếm đó, cộng cả hai là đếm một món hai lần."""
	gom = {}
	for i, ds in enumerate((phieu_kk, dieu_chinh)):
		for r in ds or []:
			kho, ngay = r.get("kho"), r.get("ngay")
			if not kho or not ngay:
				continue
			o = gom.setdefault((kho, str(ngay)[:10]), [ngay, 0, 0])
			o[1 + i] += int(_f(r.get("dong")))
	ra = {}
	for (kho, _), (ngay, a, b) in sorted(gom.items()):
		ra[kho] = {"ngay": ngay, "dong": max(a, b)}
	return ra


def _don_gia(gia, dvt):
	d = DVT_NGAN.get(str(dvt or "").strip().lower(), str(dvt or "").strip())
	g = _f(gia)
	return "%s đ/%s" % (so(round(g)) if g >= 1 else so(round(g, 2)), d)


def gia_lech_kho(bin_ds):
	"""THUẦN: nguyên liệu có giá vốn lệch nhau từ LAN_LECH_GIA lần giữa các kho.

	bin_ds: [{"ma","ten","dvt","kho","gia"}] dòng tồn dương, giá dương. Trả [chuỗi], lệch
	nhiều nhất lên đầu, dạng "Gelatin 13 đ/g (Baker, Pastry) và 333 đ/g (Lab)"."""
	gom = {}
	for b in bin_ds or []:
		if _f(b.get("gia")) <= 0 or not b.get("ma"):
			continue
		gom.setdefault(b["ma"], []).append(b)
	ra = []
	for ma, ds in gom.items():
		thap, cao = min(_f(x["gia"]) for x in ds), max(_f(x["gia"]) for x in ds)
		if thap <= 0 or cao < LAN_LECH_GIA * thap:
			continue
		# Kho nào gần giá thấp hay giá cao hơn thì xếp vào nhóm đó (lệch dưới 5% coi như một giá).
		kho_thap = sorted(ten_kho_ngan(x["kho"]) for x in ds if _f(x["gia"]) <= thap * 1.05)
		kho_cao = sorted(ten_kho_ngan(x["kho"]) for x in ds if _f(x["gia"]) >= cao * 0.95)
		ten, dvt = (ds[0].get("ten") or ma).strip(), ds[0].get("dvt")
		ra.append((cao / thap, "%s %s (%s) và %s (%s)" % (ten, _don_gia(thap, dvt), ", ".join(kho_thap),
			_don_gia(cao, dvt), ", ".join(kho_cao))))
	ra.sort(key=lambda x: (-x[0], x[1]))
	return [x[1] for x in ra]


def bo_tien_to_btp(ten):
	"""THUẦN: "BTP Brown Butter" -> "Brown Butter"."""
	t = str(ten or "").strip()
	for tt in ("NBTP ", "BTP "):
		if t.upper().startswith(tt):
			return t[len(tt):].strip()
	return t


def nhan_luc_doc(luc):
	"""THUẦN: "08:00 14/12" từ datetime hay chuỗi "2026-12-14 08:00:05"; rỗng nếu không có."""
	if not luc:
		return ""
	t = str(luc)
	try:
		return "%s %s/%s" % (t[11:16], t[8:10], t[5:7]) if len(t) >= 16 else ""
	except Exception:
		return ""


def may_ghi_gon(may):
	"""THUẦN (v1134): phần máy tự ghi sản xuất cho tin và BC18. None khi chưa bật.

	may: {"da": [{"ma","ten","sl","dvt"}], "chua": [{"ma","ten","sl","dvt","ly_do"}]} của may_ghi_sx.cho_bao_cao."""
	if may is None:
		return None
	theo = {}
	da = [x for x in may.get("da") or [] if _f(x.get("sl")) > LECH]
	for x in da:
		k = nhan_dvt(x.get("dvt"))
		theo[k] = theo.get(k, 0.0) + _f(x["sl"])
	chua = sorted([x for x in may.get("chua") or [] if _f(x.get("sl")) > LECH], key=lambda x: (-_f(x["sl"]), x.get("ten") or ""))
	return {"mon": len({x.get("ma") for x in da}), "theo_dvt": theo, "chua": chua, "chuyen": may.get("chuyen") or [], "giay": may.get("giay") or []}


def duong_bc18(tu, den):
	"""THUẦN: đường màn BC18 mở đúng kỳ của tin, kể cả khi mở muộn sang tuần sau."""
	return "/du-lieu-hao-hut?tu=%s&den=%s" % (str(tu)[:10], str(den)[:10])


CHU_DONG_VIEC = "Hết dòng cảnh báo chưa có nghĩa là đủ dữ liệu tính hao hụt; việc xong khi đã đối chiếu chứng từ đúng kỳ."


def soan(tu, den, ban, khong_can, chua_dem, lech_gia, btp_khong_ct, so_ct, so_ct_co_hh, link=None,
		chua_xm=None, luc_doc=None, may=None):
	"""THUẦN: toàn văn tin (chuỗi). ban là kết quả mon_ban_chua_lenh, khong_can của lenh_khong_can,
	chua_dem của kho_chua_dem, lech_gia của gia_lech_kho, btp_khong_ct là [tên bán thành phẩm],
	chua_xm của ban_chua_xac_minh, luc_doc là giờ đọc dữ liệu, may của may_ghi_gon (v1134: máy tự
	ghi sản xuất mỗi đêm thì việc còn lại là của kế toán, bếp không phải bấm lệnh).

	Mỗi dòng mở đầu bằng người xử lý. Tin này đi nhóm Kế toán nên được có giá vốn; tin bếp
	(soan_bep) không bao giờ có."""
	dong = []
	if ban and ban.get("mon"):
		khac = ban.get("co_nhap_khac") or 0
		dong.append("[%s] Bánh giữ tồn bán ra, không thấy phiếu hoàn tất lệnh trong %d ngày: %d/%d món (%s; cả tuần %s)%s. "
			"Nhiều nhất: %s." % ("Bếp" if may is None else NGUOI_GIA_THANH, NGAY_SX_XET, ban["mon"], ban["tong_mon"], so_theo_dvt(ban["theo_dvt"]),
			so_theo_dvt(ban["tong_theo_dvt"]),
			(" (%d món có nhập khác như điều chuyển, mua, cần xem từng món)" % khac) if khac else "",
			ten_gon(["%s %s %s" % (t, so(s), dv) for t, s, dv in ban["ds"]], 5)))
	if may and may["chua"]:
		dong.append("[%s] Máy chưa ghi đủ sản xuất đêm gần nhất: %d món. Nhiều nhất: %s." % (NGUOI_GIA_THANH, len(may["chua"]),
			"; ".join("%s %s %s (%s)" % (x.get("ten") or x["ma"], so(_f(x["sl"])), nhan_dvt(x.get("dvt")), x.get("ly_do") or "chưa rõ lý do")
				for x in may["chua"][:3])))
	if may and may["giay"]:
		dong.append("[%s] Sổ lệnh bếp Pastry có %d dòng lệch cần xem: %s." % (NGUOI_GIA_THANH, len(may["giay"]),
			"; ".join("%s (%s)" % (x.get("ten") or "Cả tờ", x.get("ly_do") or "") for x in may["giay"][:3])))
	if chua_xm and chua_xm.get("mon"):
		dong.append("[Kế toán giá thành] Món không giữ tồn bán theo công thức, chưa xác minh tiêu hao nguyên liệu: "
			"%d món, %s trên %s hoá đơn. Nhiều nhất: %s." % (chua_xm["mon"], so_theo_dvt(chua_xm["theo_dvt"]), so(chua_xm["hd"]),
			ten_gon(["%s %s %s" % (x[0], so(x[1]), x[4]) for x in chua_xm["ds"]], 3)))
	if khong_can:
		dong.append("[Bếp] Dấu hiệu cần kiểm số cân: %d/%d mẻ đơn vị cân đong có số nhập kho trùng đúng số của lệnh (%s)." % (
			khong_can["bang"], khong_can["tong"], ", ".join("%s %d" % x for x in khong_can["theo_bep"])))
	if chua_dem:
		dong.append("[Bếp] Kho bếp lâu chưa kiểm kê: %s." % "; ".join(chua_dem))
	if lech_gia:
		# Tên nguyên liệu có dấu phẩy ("Gelatin Powder A250 bloom, VMC") nên tách món bằng chấm phẩy.
		gia = "; ".join(lech_gia[:3]) + (" và %d món khác" % (len(lech_gia) - 3) if len(lech_gia) > 3 else "")
		dong.append("[Kế toán giá thành] Giá vốn hiện tại của một mã lệch nhau giữa các kho từ %d lần trở lên, "
			"cần truy chứng từ gây lệch: %s." % (int(LAN_LECH_GIA), gia))
	if btp_khong_ct:
		phan = ["%d bán thành phẩm chưa có công thức (%s)" % (len(btp_khong_ct),
			ten_gon([bo_tien_to_btp(x) for x in btp_khong_ct], 8))]
		if so_ct:
			# Cơ sở dữ liệu không phân biệt 0% đã xác nhận với chưa khai: chỉ nêu số > 0.
			phan.append("%d/%d công thức ghi %% hao hụt lớn hơn 0" % (so_ct_co_hh, so_ct))
		dong.append("[Kế toán giá thành] Công thức: %s." % "; ".join(phan))

	ra = ["📊 BẢN TIN: Dữ liệu hao hụt tuần %s - %s" % (ngay_vn(tu), ngay_vn(den))]
	lu = nhan_luc_doc(luc_doc)
	if lu:
		ra.append("Đọc lúc %s. Bán, lệnh theo ngày ghi sổ trong tuần; tồn, giá vốn, công thức là số lúc đọc." % lu)
	if may and may["mon"]:
		ra.append("Máy đã tự ghi sản xuất theo số bán và Kiểm bánh: %d món, %s. Ghi theo công thức nên hao hụt vẫn chỉ thấy khi kiểm kê."
			% (may["mon"], so_theo_dvt(may["theo_dvt"])))
	nvl = [x for x in may["chuyen"] if not x.get("banh")] if may else []
	if nvl:
		# Tên nguyên liệu có dấu phẩy nên tách món bằng chấm phẩy.
		cac = ["%s %s %s" % (x.get("ten") or x["ma"], so(_f(x["sl"])), nhan_dvt(x.get("dvt"))) for x in nvl]
		ra.append("Máy đã tự chuyển nguyên liệu về kho còn thiếu, hàng Kho tổng đi nguyên chai, nguyên bao: %s%s." % (
			"; ".join(cac[:3]), " và %d dòng khác" % (len(cac) - 3) if len(cac) > 3 else ""))
	if not dong:
		ra.append("Các phép kiểm tuần này không thấy chỗ cần sửa. " + CHU_DONG_VIEC)
	else:
		ra.append("Còn %d nhóm cần kiểm:" % len(dong))
		ra += ["- " + d for d in dong]
		ra.append(CHU_DONG_VIEC)
		ra.append("Hạn: trước bản tin thứ Hai tới")
	if link:
		ra.append("Mở: %s" % link)
	return "\n".join(ra)


BEP_TIN = ("Baker", "Pastry", "Lab")
TEN_BEP_TIN = {"Baker": "Bếp Baker", "Pastry": "Bếp Pastry", "Lab": "Sonneto Lab"}
MA_BEP_MON = {"baker": "Baker", "pastry": "Pastry"}
NGUOI_GIA_THANH = "Kế toán giá thành"


def soan_bep(bep, tu, den, ban, khong_can, chua_dem, link=None):
	"""THUẦN: tin "việc cần làm" cho MỘT bếp (anh Việt duyệt mẫu 2, 28/10/2026). Không số tiền.

	ban, khong_can, chua_dem là kết quả mon_ban_chua_lenh, lenh_khong_can, kho_chua_dem
	đã lọc riêng bếp đó. Không có việc gì thì trả "" (không gửi)."""
	dong = []
	if ban and ban.get("mon"):
		dong.append("Bánh giữ tồn bán ra tuần qua, không thấy phiếu hoàn tất lệnh trong %d ngày: %d món (%s). "
			"Nhiều nhất: %s. Làm xong mẻ nào thì hoàn tất lệnh mẻ đó." % (NGAY_SX_XET, ban["mon"], so_theo_dvt(ban["theo_dvt"]),
			ten_gon(["%s %s %s" % (t, so(s), dv) for t, s, dv in ban["ds"]], 3)))
	if khong_can:
		dong.append("Kiểm lại số cân: tuần qua %d/%d mẻ đơn vị cân đong có số nhập kho trùng đúng số của lệnh. "
			"Cân được bao nhiêu thì ghi bấy nhiêu ở ô \"Thực tế cân được\"." % (khong_can["bang"], khong_can["tong"]))
	if chua_dem:
		dong.append("Kiểm kê nguyên liệu đắt (bơ, kem, sô cô la, phô mai, hạt, trái cây) mỗi tuần: %s." % "; ".join(chua_dem))
	if not dong:
		return ""
	ra = ["✅ VIỆC CẦN LÀM: %s kiểm lệnh sản xuất và số cân tuần %s - %s" % (
		TEN_BEP_TIN.get(bep, bep), ngay_vn(tu), ngay_vn(den))]
	ra += ["- " + d for d in dong]
	ra.append("Hạn: Chủ nhật này")
	if link:
		ra.append("Mở: %s" % link)
	return "\n".join(ra)


def theo_bep(d, den):
	"""THUẦN: tách dữ liệu tuần (kết quả _doc_du_lieu) theo từng bếp.

	Trả {bếp: (ban, khong_can, chua_dem)}; món chưa rõ bếp không vào bếp nào (vẫn ở tin kế toán).
	Món không giữ tồn không vào tin bếp (mon_ban_chua_lenh chỉ xét món giữ tồn).
	v1134: đã bật máy tự ghi sản xuất thì không nhắc bếp hoàn tất lệnh nữa."""
	ra = {}
	may_lo = d.get("may") is not None
	for b in BEP_TIN:
		ban = mon_ban_chua_lenh([x for x in d.get("ban") or [] if x.get("bep") == b], d.get("da_lam") or set(),
			d.get("nhap_khac"))
		khong_can = lenh_khong_can([x for x in d.get("phieu") or [] if ten_bep_kho(x.get("kho")) == b])
		chua_dem = kho_chua_dem([k for k in d.get("kho_bep") or [] if ten_bep_kho(k) == b], d.get("lan_cuoi"), den)
		ra[b] = (None if may_lo else ban, khong_can, chua_dem)
	return ra


def _dong(muc, chi_tiet, so_, dv, noi, ghi_chu=""):
	return {"muc": muc, "chi_tiet": chi_tiet, "so": so_, "dv": dv, "noi": noi, "ghi_chu": ghi_chu}


MUC_GIU_TON = "Bánh giữ tồn: không thấy phiếu hoàn tất lệnh trong %d ngày" % NGAY_SX_XET
MUC_MAY = "Máy chưa ghi đủ sản xuất đêm gần nhất"
MUC_MAY_DA = "Máy đã tự ghi sản xuất"
MUC_GIAY = "Sổ lệnh bếp Pastry lệch, cần xem"
MUC_GIAY_CHUYEN = "Máy đã tự chuyển bánh theo Sổ lệnh"
MUC_MAY_CHUYEN = "Máy đã tự chuyển nguyên liệu"
MUC_CHUA_XM = "Món không giữ tồn: chưa xác minh tiêu hao"
MUC_CAN = "Dấu hiệu cần kiểm số cân (đơn vị cân đong)"
MUC_DEM = "Số nhập trùng số lệnh, đơn vị đếm (không xét)"
MUC_KHONG_RO = "Số nhập trùng số lệnh, chưa rõ đơn vị (không xét)"


def dong_bao_cao(d, den):
	"""THUẦN: các dòng của báo cáo "Dữ liệu hao hụt" (BC18) từ dữ liệu một kỳ.

	Mỗi dòng {"muc","chi_tiet","so","dv","noi","ghi_chu"}: đủ danh sách mà tin Zalo chỉ nêu
	vài món đầu. Cột Số mỗi dòng một đơn vị (cái, phần, mẻ, công thức) nên KHÔNG cộng tổng."""
	ra = []
	nk = d.get("nhap_khac") or {}
	gom = {}
	for x in d.get("ban") or []:
		if x.get("ma") and loai_dong_ban(x) == GIU_TON:
			o = gom.setdefault(x["ma"], {"ten": (x.get("ten") or x["ma"]).strip(), "sl": 0.0, "bep": x.get("bep") or "", "dvt": ""})
			o["sl"] += _f(x.get("sl"))
			if not o["dvt"] and x.get("dvt"):
				o["dvt"] = str(x["dvt"]).strip()
	for m, o in sorted(gom.items(), key=lambda kv: (-kv[1]["sl"], kv[1]["ten"])):
		if m not in (d.get("da_lam") or set()) and o["sl"] > LECH:
			ra.append(_dong(MUC_GIU_TON, o["ten"], o["sl"], nhan_dvt(o["dvt"]), TEN_BEP_TIN.get(o["bep"], "Chưa rõ bếp"),
				("Có nhập khác trong %d ngày: %s" % (NGAY_SX_XET, ", ".join(nk[m]))) if nk.get(m) else ""))
	may = may_ghi_gon(d.get("may"))
	if may:
		for x in may["giay"]:
			ra.append(_dong(MUC_GIAY, x.get("ten") or x.get("ma") or "Cả tờ", _f(x.get("sl")) if x.get("ma") else None, nhan_dvt(x.get("dvt")) if x.get("ma") else "", NGUOI_GIA_THANH, x.get("ly_do") or ""))
		for x in may["chua"]:
			ra.append(_dong(MUC_MAY, x.get("ten") or x["ma"], _f(x["sl"]), nhan_dvt(x.get("dvt")), NGUOI_GIA_THANH, x.get("ly_do") or ""))
		for x in sorted([x for x in d["may"].get("da") or [] if _f(x.get("sl")) > LECH], key=lambda x: (-_f(x["sl"]), x.get("ten") or "")):
			ra.append(_dong(MUC_MAY_DA, x.get("ten") or x["ma"], _f(x["sl"]), nhan_dvt(x.get("dvt")), "Đã xong",
				"Theo Sổ lệnh bếp hoặc số bán, trừ nguyên liệu theo công thức"))
		for x in may["chuyen"]:
			ra.append(_dong(MUC_GIAY_CHUYEN if x.get("banh") else MUC_MAY_CHUYEN, x.get("ten") or x["ma"], _f(x["sl"]), nhan_dvt(x.get("dvt")), "Đã xong",
				"%s sang %s, %d phiếu" % (x.get("tu"), x.get("den"), int(_f(x.get("phieu"))))))
	for ten, sl, hd, bo, dv in ban_chua_xac_minh(d.get("ban"))["ds"]:
		ra.append(_dong(MUC_CHUA_XM, ten, sl, dv, NGUOI_GIA_THANH,
			"%d hoá đơn; %s" % (hd, "món đang có bộ sản phẩm (cấu hình hiện tại, chưa chứng minh từng dòng đã trừ thành phần)"
				if bo else "máy chưa đối chiếu chứng từ tiêu hao theo từng dòng bán")))
	dem = {}
	for p in d.get("phieu") or []:
		if _f(p.get("lam")) <= LECH:
			continue
		b = ten_bep_kho(p.get("kho")) or "Khác"
		o = dem.setdefault((nhom_dvt(p.get("dvt")), b), [0, 0])
		o[1] += 1
		if ghi_bang_so_lenh(p):
			o[0] += 1
	nhom_muc = {"can_dong": (MUC_CAN, "Dấu hiệu, không phải kết luận bếp không cân"),
		"dem": (MUC_DEM, "Cái, ly đếm được nên trùng số là thường"),
		"khong_ro": (MUC_KHONG_RO, "Thành phẩm chưa có đơn vị kho, không biết có cân hay không")}
	for (nhom, b), (bang, tong) in sorted(dem.items()):
		muc, gc = nhom_muc[nhom]
		ra.append(_dong(muc, "%d/%d mẻ trùng số của lệnh" % (bang, tong), bang, "mẻ", TEN_BEP_TIN.get(b, b), gc))
	for x in kho_chua_dem(d.get("kho_bep"), d.get("lan_cuoi"), den):
		ra.append(_dong("Kho bếp lâu chưa kiểm kê", x, None, "", x.split(" ")[0]))
	for x in gia_lech_kho(d.get("bins")):
		ra.append(_dong("Giá vốn hiện tại lệch giữa các kho", x, None, "", NGUOI_GIA_THANH,
			"Giá lúc đọc, không theo kỳ; cần truy chứng từ gây lệch"))
	for x in d.get("btp") or []:
		ra.append(_dong("Bán thành phẩm chưa có công thức", bo_tien_to_btp(x), None, "", NGUOI_GIA_THANH))
	so_ct, co_hh = int(_f(d.get("so_ct"))), int(_f(d.get("co_hh")))
	if so_ct:
		ra.append(_dong("Công thức ghi % hao hụt lớn hơn 0", "%d/%d công thức" % (co_hh, so_ct), co_hh, "công thức",
			NGUOI_GIA_THANH, "Máy không phân biệt 0% đã xác nhận với chưa khai"))
	return ra


def ghi_chu_bc18(d):
	"""THUẦN: dòng ghi chú đầu BC18 (màn và Excel): giờ đọc, phạm vi ngày, nghĩa của hết cảnh báo."""
	lu = nhan_luc_doc(d.get("luc_doc"))
	return (("Đọc lúc %s. " % lu) if lu else "") + ("Bán và lệnh theo ngày ghi sổ trong kỳ, cả công ty; tồn, giá vốn, "
		"công thức là số hiện tại lúc đọc, không phải ảnh chụp đầu kỳ. ") + CHU_DONG_VIEC


# ------------------------------------------------------------- phần chạm Frappe

def _doc_du_lieu(tu, den):
	import frappe
	from frappe.utils import add_days

	try:
		from frappe.utils import now_datetime
		luc_doc = str(now_datetime())[:19]
	except Exception:
		luc_doc = ""
	# v807: đọc TỪNG DÒNG bán kèm cấu hình đường trừ (is_stock_item, Product Bundle, update_stock
	# của hoá đơn) để phân loại; số hoá đơn đếm riêng với số lượng.
	ban = frappe.db.sql("""select sii.item_code ma, sii.item_name ten, sii.stock_qty sl, sii.stock_uom dvt, si.name hd,
			si.update_stock tru, i.is_stock_item ton, si.vgb_quay, si.vgb_kho_xuat, si.vgb_nvl_ct, si.vgb_chua_tru_kho,
			(case when exists (select 1 from `tabProduct Bundle` pb where pb.new_item_code = sii.item_code
				and ifnull(pb.disabled, 0) = 0) then 1 else 0 end) bo
		from `tabSales Invoice Item` sii join `tabSales Invoice` si on si.name = sii.parent
			join `tabItem` i on i.name = sii.item_code
		where si.docstatus = 1 and si.posting_date between %(tu)s and %(den)s
			and exists (select 1 from `tabBOM` b where b.item = sii.item_code and b.is_default = 1
				and b.is_active = 1 and b.docstatus = 1)""", {"tu": tu, "den": den}, as_dict=True)
	from vagabond import kho_san_xuat

	_gan_da_tru(ban)
	bep = {}
	for x in ban:
		if x["ma"] not in bep:
			try:
				bep[x["ma"]] = MA_BEP_MON.get(kho_san_xuat._bep_cua_mon(x["ma"]) or "", "")
			except Exception:
				bep[x["ma"]] = ""
		x["bep"] = bep[x["ma"]]
	tu_sx = add_days(den, -(NGAY_SX_XET - 1))
	da_lam = set(frappe.db.sql_list("""select distinct d.item_code from `tabStock Entry Detail` d
		join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.purpose = 'Manufacture' and d.is_finished_item = 1
			and s.posting_date between %(tu)s and %(den)s""", {"tu": tu_sx, "den": den}))
	# Món giữ tồn chưa thấy lệnh: đọc nguồn nhập khác trong cùng cửa sổ để GHI KÈM, không tự bỏ món.
	can_xem = sorted({x["ma"] for x in ban if loai_dong_ban(x) == GIU_TON and x["ma"] not in da_lam})
	nhap_khac = {}
	if can_xem:
		nhap_khac = nguon_nhap_khac(frappe.db.sql("""select distinct sle.item_code ma, sle.voucher_type loai,
				se.purpose muc_dich
			from `tabStock Ledger Entry` sle left join `tabStock Entry` se
				on sle.voucher_type = 'Stock Entry' and se.name = sle.voucher_no
			where sle.is_cancelled = 0 and sle.actual_qty > 0 and sle.item_code in %(ma)s
				and sle.posting_date between %(tu)s and %(den)s""",
			{"ma": tuple(can_xem), "tu": tu_sx, "den": den}, as_dict=True))
	phieu = frappe.db.sql("""select d.t_warehouse kho, s.fg_completed_qty lam, d.transfer_qty thuc_te, wo.qty ke_hoach,
			d.stock_uom dvt
		from `tabStock Entry` s join `tabStock Entry Detail` d on d.parent = s.name and d.is_finished_item = 1
			left join `tabWork Order` wo on wo.name = s.work_order
		where s.docstatus = 1 and s.purpose = 'Manufacture' and s.posting_date between %(tu)s and %(den)s
			and ifnull(s.vgb_may_ghi_sx, 0) = 0""",
		{"tu": tu, "den": den}, as_dict=True)  # v1134: phiếu máy ghi không phải số bếp cân.
	from vagabond import may_ghi_sx
	kho_bep = [k for k in frappe.get_all("Warehouse", filters={"is_group": 0, "disabled": 0}, pluck="name")
		if la_kho_bep(k)]
	# Codex 4403241208: lần đếm lấy từ PHIẾU KIỂM KÊ đã ghi sổ (số món đã đếm), vì ERPNext
	# bỏ món khớp sổ khỏi Stock Reconciliation, kiểm khớp hết thì không có Stock Reconciliation.
	# Điều chỉnh tồn làm thẳng trên Desk vẫn tính là một lần đếm; điều chỉnh sinh từ phiếu
	# cùng ngày với phiếu và không nhiều dòng hơn phiếu, lan_dem_cuoi lấy số lớn hơn nên không đếm hai lần.
	phieu_kk = []
	if frappe.db.table_exists("Phieu Kiem Ke"):
		phieu_kk = frappe.db.sql("""select p.kho kho, p.ngay_kiem ngay,
				(select case when sum(ifnull(c.da_dem, 0)) > 0 then sum(ifnull(c.da_dem, 0)) else count(*) end
					from `tabChi Tiet Kiem Ke` c where c.parent = p.name and c.parenttype = 'Phieu Kiem Ke') dong
			from `tabPhieu Kiem Ke` p where p.trang_thai = 'Đã ghi sổ' and p.ngay_kiem <= %(den)s""",
			{"den": den}, as_dict=True)
	dieu_chinh = frappe.db.sql("""select i.warehouse kho, s.posting_date ngay, count(*) dong
			from `tabStock Reconciliation` s join `tabStock Reconciliation Item` i on i.parent = s.name
			where s.docstatus = 1 and s.purpose = 'Stock Reconciliation' and s.posting_date <= %(den)s
			group by i.warehouse, s.name, s.posting_date""", {"den": den}, as_dict=True)
	lan_cuoi = lan_dem_cuoi(phieu_kk, dieu_chinh)
	bins = frappe.db.sql("""select x.item_code ma, i.item_name ten, i.stock_uom dvt, x.warehouse kho, x.valuation_rate gia
		from `tabBin` x join `tabItem` i on i.name = x.item_code
		where x.actual_qty > 0 and x.valuation_rate > 0 and x.item_code in (
			select bi.item_code from `tabBOM Item` bi join `tabBOM` b on b.name = bi.parent
			where b.is_default = 1 and b.is_active = 1 and b.docstatus = 1)
			and not exists (select 1 from `tabBOM` b2 where b2.item = x.item_code and b2.docstatus = 1)""", as_dict=True)
	btp = frappe.db.sql_list("""select distinct i.item_name from `tabBOM Item` bi
		join `tabBOM` b on b.name = bi.parent join `tabItem` i on i.name = bi.item_code
		where b.is_default = 1 and b.is_active = 1 and b.docstatus = 1
			and (bi.item_code like 'BTP%%' or bi.item_code like 'NBTP%%')
			and not exists (select 1 from `tabBOM` b2 where b2.item = bi.item_code and b2.is_active = 1
				and b2.docstatus = 1)
		order by i.item_name""")
	so_ct, co_hh = frappe.db.sql("""select count(*), sum(case when ifnull(process_loss_percentage, 0) > 0 then 1 else 0 end)
		from `tabBOM` where docstatus = 1 and is_active = 1""")[0]
	return {"ban": ban, "da_lam": da_lam, "phieu": phieu, "kho_bep": kho_bep, "lan_cuoi": lan_cuoi,
		"bins": bins, "btp": btp, "so_ct": int(so_ct or 0), "co_hh": int(co_hh or 0), "nhap_khac": nhap_khac,
		"luc_doc": luc_doc, "tu": str(tu), "den": str(den), "may": may_ghi_sx.cho_bao_cao(tu, den)}


def _gan_da_tru(ban):
	"""Đánh dấu da_ct cho dòng bán món không giữ tồn mà hoá đơn đã trừ nguyên liệu theo công thức."""
	from vagabond import hach_toan_kho as hk
	from vagabond import tru_nvl_cong_thuc as ct
	doi = {cu for cu, _ in ct.DOI_SUA.values()}
	nho = {}
	for x in ban:
		if int(_f(x.get("ton"))) or not x.get("vgb_nvl_ct") or int(_f(x.get("vgb_chua_tru_kho"))):
			continue
		kho = hk._kho_diem_ban(x)
		k = (x["ma"], kho)
		if k not in nho:
			nho[k] = ct.bung_cong_thuc([(x["ma"], 1)], kho, ct._la_ton, ct.bom_cua)
		x["da_ct"] = da_tru_theo_ct(nho[k], ct.doc_luu(x["vgb_nvl_ct"]), x["vgb_chua_tru_kho"], doi)


def tin_tuan(hom_nay=None):
	"""Toàn văn tin của tuần (thứ Hai tới Chủ nhật) ngay trước hom_nay. Không gửi."""
	from frappe.utils import add_days, getdate, nowdate

	from vagabond import lien_ket_app

	hn = getdate(hom_nay or nowdate())
	tu, den = add_days(hn, -7), add_days(hn, -1)
	d = _doc_du_lieu(tu, den)
	return soan(tu, den, mon_ban_chua_lenh(d["ban"], d["da_lam"], d.get("nhap_khac")), lenh_khong_can(d["phieu"]),
		kho_chua_dem(d["kho_bep"], d["lan_cuoi"], den), gia_lech_kho(d["bins"]), d["btp"], d["so_ct"], d["co_hh"],
		link=lien_ket_app.link(duong_bc18(tu, den)), chua_xm=ban_chua_xac_minh(d["ban"]), luc_doc=d.get("luc_doc"),
		may=may_ghi_gon(d.get("may")))


def gui_tuan():
	"""Lịch thứ Hai 08:00: gửi tin "Dữ liệu hao hụt" của tuần trước vào nhóm đã tích tin này."""
	from frappe.utils import nowdate

	from vagabond import kenh_zalo
	from vagabond.tin_kho import _ghi_loi

	try:
		hom_nay = nowdate()
		chu = tin_tuan(hom_nay)
		kenh_zalo.bao_hoac_ghi_loi("ban_tin", "kho", "Dữ liệu hao hụt", [], noi_dung=chu,
			khoa="du-lieu-hao-hut:%s" % hom_nay, ma_tin="kt_du_lieu_hao_hut")
	except Exception:
		_ghi_loi("hao hụt")


def tin_bep(hom_nay=None):
	"""[(bếp, toàn văn tin)] của tuần trước hom_nay, chỉ bếp có việc. Không gửi."""
	from frappe.utils import add_days, getdate, nowdate

	from vagabond import lien_ket_app

	hn = getdate(hom_nay or nowdate())
	tu, den = add_days(hn, -7), add_days(hn, -1)
	d = _doc_du_lieu(tu, den)
	ra = []
	for b, (ban, khong_can, chua_dem) in theo_bep(d, den).items():
		chu = soan_bep(b, tu, den, ban, khong_can, chua_dem, link=lien_ket_app.link("/san-xuat"))
		if chu:
			ra.append((b, chu))
	return ra


def gui_tuan_bep():
	"""Lịch thứ Hai 08:00: mỗi bếp có việc một tin "việc cần làm" vào nhóm đã tích tin này."""
	from frappe.utils import nowdate

	from vagabond import kenh_zalo
	from vagabond.tin_kho import _ghi_loi

	try:
		hom_nay = nowdate()
		for bep, chu in tin_bep(hom_nay):
			kenh_zalo.bao_hoac_ghi_loi("viec", "san_xuat", "Dữ liệu sản xuất", [], noi_dung=chu,
				khoa="du-lieu-hao-hut-bep:%s:%s" % (bep, hom_nay), ma_tin="bep_du_lieu_hao_hut")
	except Exception:
		_ghi_loi("hao hụt bếp")


def bao_cao(tu, den, cot):
	"""Báo cáo BC18 "Dữ liệu hao hụt" (bao_cao.DANH_SACH): đủ từng dòng của kỳ đang xem.

	Cột Số không cộng (khong_cong): mỗi dòng một đơn vị khác nhau, cộng lại là tổng giả."""
	d = _doc_du_lieu(tu, den)
	return {
		"cot": cot(("muc", "Việc cần kiểm", "chu"), ("chi_tiet", "Chi tiết", "chu"), ("so", "Số", "so", True),
			("dv", "Đơn vị", "chu"), ("noi", "Ai xử lý", "chu"), ("ghi_chu", "Ghi chú", "chu")),
		"dong": dong_bao_cao(d, den),
		"ghi_chu": ghi_chu_bc18(d),
	}
