# -*- coding: utf-8 -*-
"""v829 #760 M06a: lãi GrabFood theo ngày và lãi tăng thêm của quảng cáo, phần THUẦN.

Anh Việt giao 15/12/2026 (#760, mục "M06 · GrabFood Trần Cao Vân"): máy tự đọc báo
cáo Grab từ email, ghép đúng cửa hàng và đơn với giá vốn thực tế ERP, tính lãi tăng
thêm sau tài trợ và khi tự trả, không nhân viên nào nhập tay.

Nguồn dữ liệu đã có sẵn, mô đun này chỉ ĐỌC và TÍNH:
  hộp thư doisoat@ (doi_soat_thu) -> PDF "Báo cáo kinh doanh hàng ngày" GrabFood
  (doi_soat_mau.doc_grab) -> dòng đối soát (Vagabond Doi Soat Dong) đã nối hoá đơn bán
  -> giá vốn thực tế đã ghi sổ kho của hoá đơn đó (Stock Ledger Entry).
Không tạo bút toán, không sửa chứng từ, không gửi gì ra ngoài.

Quy ước tiền (một cơ sở thuế cho mọi khoản):
  doanh thu trước khấu trừ = tiền hàng + giảm giá tiệm chịu (Grab in: trị giá + GTGT + phí dịch vụ)
  thực nhận                = doanh thu - giảm giá tiệm chịu - phí sàn (+ điều chỉnh)
  lãi trước quảng cáo      = thực nhận - thuế đầu ra (thuế của hoá đơn bán) - giá vốn thực tế
  quảng cáo                = số trước thuế (thuế quảng cáo là thuế đầu vào, tách riêng)
Thiếu căn cứ thì ghi "chưa xác minh", không coi là 0, không ước tỷ lệ.
"""

import datetime
import hashlib
import json
import math
import re

TT_DU = "Đủ dữ liệu"
TT_CHUA = "Chưa đủ dữ liệu"
TT_THIEU = "Thiếu báo cáo"
TRANG_THAI = (TT_DU, TT_CHUA, TT_THIEU)
CHU_TT = {TT_DU: "g", TT_CHUA: "y", TT_THIEU: "r"}

KENH = {"GF": "Giao hàng", "GD": "Ăn tại quán"}
CUA_SO_NGAY = 45
# Thứ tự ngày đối chứng cho một ngày chạy: cùng thứ tuần trước, tuần sau, rồi hai tuần.
LECH_DOI_CHUNG = (-7, 7, -14, 14)
TOI_DA_DOI_CHUNG = 2

_RE_NGAY_CP = re.compile(r"(\d{4})-(\d{2})-(\d{2})\s*$")


def d(x):
	"""Ngày (date) từ chuỗi YYYY-MM-DD, date hay datetime; rỗng thì None."""
	if not x:
		return None
	if isinstance(x, datetime.datetime):
		return x.date()
	if isinstance(x, datetime.date):
		return x
	try:
		return datetime.date.fromisoformat(str(x)[:10])
	except ValueError:
		return None


def so(x):
	"""Số tiền nguyên. None giữ None (chưa có số khác với số 0)."""
	if x is None or x == "":
		return None
	return int(round(float(x)))


def kenh_don(ma):
	"""Kênh của một mã đơn Grab theo tiền tố (GF giao hàng, GD ăn tại quán)."""
	m = re.match(r"\s*(G[A-Z])-", str(ma or ""))
	return KENH.get(m.group(1), "Khác") if m else "Khác"


def ngay_chi_phi(mo_ta, ngay_bc):
	"""Ngày ghi phí của một dòng quảng cáo. Grab in ngày chạy ở cuối mô tả
	("Tự động tìm từ khoá - 2026-11-10"); ngày báo cáo là ngày cấn trừ.
	Trả (ngày, có_ngày_in) để màn hình biết ngày nào là suy ra."""
	s = re.sub(r"^Quảng cáo:\s*", "", str(mo_ta or "")).strip()
	m = _RE_NGAY_CP.search(s)
	if m:
		try:
			return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))), True
		except ValueError:
			pass
	return d(ngay_bc), False


def la_quang_cao(r):
	return r.get("loai") == "phi_ky" and str(r.get("mo_ta") or "").startswith("Quảng cáo")


def gia_von_hoa_don(h):
	"""Giá vốn thực tế đã ghi sổ của MỘT hoá đơn bán và nó có đủ căn cứ không.

	h: docstatus, co_hang_kho, update_stock, vgb_tru_kho_ban, vgb_chua_tru_kho,
	vgb_tru_bu, qua_phieu_giao, gv_hoa_don, gv_tru_bu, gv_tra_hang (số dương là
	giá vốn, đọc từ Stock Ledger Entry chưa huỷ).
	Trả (giá vốn hoặc None, lý do chưa xác minh hoặc "")."""
	if not h:
		return None, "Hoá đơn bán không còn trong sổ."
	if int(h.get("docstatus") or 0) != 1:
		return None, "Hoá đơn bán chưa ghi sổ hoặc đã huỷ."
	tra = h.get("gv_tra_hang") or 0
	if not int(h.get("co_hang_kho") or 0):
		return int(round(-tra)), ""
	if int(h.get("qua_phieu_giao") or 0):
		return None, "Hàng xuất qua phiếu giao hàng dùng chung, chưa tách được giá vốn của hoá đơn."
	if int(h.get("vgb_chua_tru_kho") or 0) and (h.get("vgb_tru_bu") or "") != "Đủ":
		return None, "Hoá đơn chưa trừ kho đủ, giá vốn chưa đủ căn cứ."
	if not int(h.get("update_stock") or 0) and (h.get("vgb_tru_bu") or "") != "Đủ":
		return None, "Hoá đơn không trừ kho, không có giá vốn ghi sổ."
	gv = (h.get("gv_hoa_don") or 0) + (h.get("gv_tru_bu") or 0) - tra
	return int(round(gv)), ""


def tinh_ngay(dong_ds, hoa_don, nguon_ds, ngay_loai=()):
	"""Gom dòng đối soát GrabFood thành số theo (cửa hàng, ngày bán).

	dong_ds: dòng hiệu lực (đã bỏ dòng bị thay, nguồn bị từ chối), mỗi dòng có nguon,
	merchant, diem_ban, ngay, loai, ma_don, mo_ta, tien_hang, giam_gia, phi, dieu_chinh,
	thue, thuc_nhan, trang_thai_khop, sales_invoice.
	hoa_don: {tên hoá đơn: thông tin cho gia_von_hoa_don, kèm thue (thuế đầu ra)}.
	nguon_ds: {tên nguồn: {merchant, ngay, ok, ly_do}} để biết ngày nào đã có báo cáo
	và báo cáo đó đọc trọn chưa.
	Một hoá đơn bán chỉ tính giá vốn một lần dù nối với nhiều dòng (đơn gộp)."""
	ngay = {}

	def o(mc, ng):
		k = (mc, ng)
		if k not in ngay:
			ngay[k] = _rong(mc, ng)
		return ngay[k]

	for ten, n in (nguon_ds or {}).items():
		# Báo cáo chung nhiều cửa hàng (ShopeeFood) đã được chia_nguon_chung gắn danh sách cửa hàng.
		for mc in (n.get("ds_merchant") if n.get("ds_merchant") is not None else [n["merchant"]]):
			x = o(mc, d(n["ngay"]))
			x["co_bao_cao"] = True
			x["nguon"].add(ten)
			if not n.get("ok", True):
				x["nguon_loi"].append(n.get("ly_do") or "Báo cáo chưa đọc trọn.")
	da_tinh = set()
	for r in sorted(dong_ds, key=lambda r: (str(r.get("ngay")), str(r.get("gio") or ""), str(r.get("ma_don") or ""))):
		ng = d(r.get("ngay"))
		mc = r.get("merchant") or ""
		if la_quang_cao(r):
			# doi_soat_mau.doc_grab: phi là tổng gồm thuế, thue là thuế quảng cáo, CÙNG dấu
			# (dương là tiền ra). Chi phí trước thuế = phi - thue.
			tong = so(r.get("phi")) or 0
			thue = so(r.get("thue")) or 0
			ng_cp, _ = ngay_chi_phi(r.get("mo_ta"), ng)
			x = o(mc, ng_cp)
			x["qc_cp"] += tong - thue
			x["qc_cp_thue"] += thue
			o(mc, ng)["qc_can_tru"] += tong
			continue
		x = o(mc, ng)
		x["diem_ban"] = x["diem_ban"] or (r.get("diem_ban") or "")
		if r.get("nguon"):
			x["nguon"].add(r["nguon"])
		if r.get("loai") == "dieu_chinh":
			x["dieu_chinh"] += so(r.get("dieu_chinh")) or 0
			continue
		if r.get("loai") != "ban":
			continue
		th, gg, ph, tn = (so(r.get(k)) or 0 for k in ("tien_hang", "giam_gia", "phi", "thuc_nhan"))
		x["so_don"] += 1
		kn = kenh_don(r.get("ma_don"))
		x["so_don_giao"] += kn == "Giao hàng"
		x["so_don_tai_quan"] += kn == "Ăn tại quán"
		x["doanh_thu"] += th + gg
		x["giam_gia"] += gg
		x["phi_san"] += ph
		x["thuc_nhan_don"] += tn
		si = r.get("sales_invoice") or ""
		if not si or r.get("trang_thai_khop") != "Đã nối":
			x["ly_do"].append("Đơn %s chưa nối chắc hoá đơn bán." % (r.get("ma_don") or "?"))
			continue
		if si in da_tinh:
			x["so_don_du"] += 1
			x["thuc_nhan_du"] += tn
			x["lai_truoc_qc"] += tn
			continue
		h = hoa_don.get(si)
		gv, ly = gia_von_hoa_don(h)
		if gv is None:
			x["ly_do"].append("Đơn %s: %s" % (r.get("ma_don") or "?", ly))
			continue
		da_tinh.add(si)
		thue_ra = so((h or {}).get("thue")) or 0
		x["so_don_du"] += 1
		x["thuc_nhan_du"] += tn
		x["thue_dau_ra"] += thue_ra
		x["gia_von"] += gv
		x["lai_truoc_qc"] += tn - thue_ra - gv
	ra = []
	for x in ngay.values():
		x["nguon"] = sorted(x["nguon"])
		x["do_phu"] = round(100.0 * x["so_don_du"] / x["so_don"], 1) if x["so_don"] else 100.0
		ly = list(x.pop("nguon_loi")) + x["ly_do"]
		if not x["co_bao_cao"]:
			x["trang_thai"] = TT_THIEU
			ly = ["Chưa có báo cáo của sàn cho ngày này."] + ly
		elif ly:
			x["trang_thai"] = TT_CHUA
		else:
			x["trang_thai"] = TT_DU
		x["ngay_loai"] = x["ngay"] in set(ngay_loai or ())
		x["ly_do"] = _gon_ly_do(ly)
		ra.append(x)
	return sorted(ra, key=lambda x: (x["merchant"], x["ngay"]))


def _rong(mc, ng):
	return {"merchant": mc, "ngay": ng, "diem_ban": "", "so_don": 0, "so_don_giao": 0, "so_don_tai_quan": 0,
		"doanh_thu": 0, "giam_gia": 0, "phi_san": 0, "dieu_chinh": 0, "thuc_nhan_don": 0, "thue_dau_ra": 0,
		"gia_von": 0, "so_don_du": 0, "thuc_nhan_du": 0, "lai_truoc_qc": 0, "qc_cp": 0, "qc_cp_thue": 0,
		"qc_can_tru": 0, "nguon": set(), "ly_do": [], "co_bao_cao": False, "nguon_loi": []}


LY_THIEU = "Chưa có báo cáo của sàn cho ngày này; máy tự tính lại khi thư tới."
LY_HET_HIEU_LUC = "Báo cáo của ngày này không còn hiệu lực (bị từ chối hoặc gỡ); số cũ không còn được tính."


def chia_nguon_chung(nguon_ds, dong_ds):
	"""v834 M06c: báo cáo không ghi mã cửa hàng (ShopeeFood gửi một tệp cho mọi cửa hàng)
	là báo cáo của MỌI cửa hàng cùng sàn có dòng đơn trong cửa sổ, kể cả cửa hàng 0 đơn
	hôm đó. Gắn ds_merchant vào từng nguồn chung; nguồn có mã cửa hàng giữ nguyên.
	Sàn không có dòng nào trong cửa sổ thì nguồn chung không gắn cửa hàng nào."""
	theo_kenh = {}
	for r in dong_ds:
		n = nguon_ds.get(r.get("nguon"))
		if n is not None and not n.get("merchant") and r.get("merchant"):
			theo_kenh.setdefault(n.get("kenh") or "", set()).add(r["merchant"])
	for n in nguon_ds.values():
		if not n.get("merchant"):
			n["ds_merchant"] = sorted(theo_kenh.get(n.get("kenh") or "", ()))
	return nguon_ds


def kenh_cua_hang(nguon_ds, dong_ds):
	"""{mã cửa hàng: kênh} từ nguồn có mã và dòng đơn của nguồn chung."""
	ra = {}
	for n in nguon_ds.values():
		if n.get("merchant"):
			ra[n["merchant"]] = n.get("kenh") or ""
		for mc in n.get("ds_merchant") or ():
			ra[mc] = n.get("kenh") or ""
	for r in dong_ds:
		n = nguon_ds.get(r.get("nguon"))
		if n is not None and r.get("merchant"):
			ra.setdefault(r["merchant"], n.get("kenh") or "")
	return ra


def ngay_thieu_bao_cao(mc, ng, ngay_loai=(), ly_do=LY_THIEU):
	"""Số của một ngày không có báo cáo: ngoại lệ, KHÔNG phải ngày 0 đơn."""
	x = _rong(mc, ng)
	x.pop("nguon_loi")
	x.update(nguon=[], do_phu=0.0, trang_thai=TT_THIEU, ngay_loai=ng in set(ngay_loai or ()), ly_do=[ly_do])
	return x


def ngay_mat_can_cu(da_luu, da_tinh, tu, den):
	"""Ngày đã lưu trong cửa sổ mà lượt này không còn nguồn hiệu lực nào tính ra.
	da_luu: [(merchant, ngày, trạng thái[, sàn])] đang lưu; da_tinh: tập (merchant, ngày) lượt này có.
	Trả [(merchant, ngày)] cần ghi lại thành Thiếu báo cáo, số về 0. Kể cả ngày đang Thiếu
	báo cáo: ngày đó vẫn có thể mang phí quảng cáo từ báo cáo ngày khác (Codex #794).
	Ngày đã đúng số 0 thì _ghi so dấu nội dung và không ghi lại."""
	return sorted((x[0], x[1]) for x in da_luu if tu <= x[1] <= den and (x[0], x[1]) not in da_tinh)


def kenh_da_luu(da_luu):
	"""{merchant: sàn} đọc từ các ngày đã lưu [(merchant, ngày, trạng thái, sàn)]. Dùng khi
	lượt này không còn nguồn hiệu lực nào của cửa hàng (nguồn cuối bị từ chối, gỡ): ngày
	dựng lại thành Thiếu báo cáo phải giữ sàn đã lưu, không mặc định GrabFood (Codex #801)."""
	ra = {}
	for x in da_luu:
		if len(x) > 3 and x[3]:
			ra[x[0]] = x[3]
	return ra


def _gon_ly_do(ly):
	"""Gộp lý do thành một ngoại lệ đọc được: 3 lý do đầu và số còn lại."""
	ly = [s for i, s in enumerate(ly) if s and s not in ly[:i]]
	if len(ly) <= 3:
		return ly
	return ly[:3] + ["Và %d lý do khác cùng ngày." % (len(ly) - 3)]


def ngay_thieu(co, tu, den):
	"""Ngày nằm giữa báo cáo đầu và cuối của một cửa hàng mà không có báo cáo.

	co: tập ngày đã có báo cáo. Ngoài khoảng [đầu, cuối] thì chưa kết luận (cửa hàng
	có thể mới mở, hoặc báo cáo hôm nay chưa tới)."""
	co = sorted(x for x in co if x)
	if not co:
		return []
	a, b = max(co[0], tu), min(co[-1], den)
	s = set(co)
	ra, x = [], a
	while x <= b:
		if x not in s:
			ra.append(x)
		x += datetime.timedelta(days=1)
	return ra


def dau_van_tay(x):
	"""Dấu nội dung của số một ngày: đổi số liệu nguồn (bản sửa, thư đến muộn,
	giá vốn tính lại) thì dấu đổi và máy ghi lịch sử."""
	bo = {k: v for k, v in x.items() if k not in ("dau", "tinh_luc", "nhat_ky")}
	return hashlib.sha256(json.dumps(bo, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:20]


def them_nhat_ky(nk, luc, viec, giu=30):
	try:
		ds = json.loads(nk) if nk else []
	except ValueError:
		ds = []
	ds.append({"luc": str(luc)[:19], "viec": viec})
	return json.dumps(ds[-giu:], ensure_ascii=False)


def doi_chu(cu, moi):
	"""Câu lịch sử khi số một ngày đổi giữa hai lượt."""
	if not cu:
		return "Lập số ngày: %s." % moi["trang_thai"]
	doi = []
	if cu.get("trang_thai") != moi["trang_thai"]:
		doi.append("%s thành %s" % (cu.get("trang_thai"), moi["trang_thai"]))
	for k, ten in (("so_don", "số đơn"), ("thuc_nhan_don", "thực nhận"), ("gia_von", "giá vốn"), ("lai_truoc_qc", "lãi trước quảng cáo"),
			("qc_cp", "quảng cáo")):
		if so(cu.get(k)) != so(moi.get(k)):
			doi.append("%s %s thành %s" % (ten, _dt(cu.get(k)), _dt(moi.get(k))))
	return ("Tính lại: " + "; ".join(doi) + ".") if doi else "Tính lại, số không đổi."


def _dt(x):
	v = so(x)
	return "-" if v is None else "{:,}".format(v).replace(",", ".")


# ------------------------------------------------------------ lãi tăng thêm


def chuoi_chay(ngay_qc, gap=0):
	"""Các đợt chạy quảng cáo: chuỗi ngày liền nhau có chi phí quảng cáo.
	ngay_qc: tập ngày có qc_cp > 0. Trả [(từ, đến)] mới nhất trước."""
	ds = sorted(ngay_qc)
	ra = []
	for x in ds:
		if ra and (x - ra[-1][1]).days <= 1 + gap:
			ra[-1][1] = x
		else:
			ra.append([x, x])
	return [tuple(r) for r in reversed(ra)]


def chon_doi_chung(ngay_chay, theo_ngay, ngay_loai=()):
	"""Ngày đối chứng cho từng ngày chạy: cùng thứ, đủ dữ liệu, không quảng cáo,
	không phải ngày bị loại (lễ, bất thường), không nằm trong đợt chạy.
	theo_ngay: {ngày: số ngày của cửa hàng}. Trả {ngày chạy: [ngày đối chứng]}."""
	chay = set(ngay_chay)
	loai = set(ngay_loai or ())
	ra = {}
	for x in ngay_chay:
		ds = []
		for lech in LECH_DOI_CHUNG:
			y = x + datetime.timedelta(days=lech)
			r = theo_ngay.get(y)
			if (y in chay or y in loai or not r or r.get("trang_thai") != TT_DU or (r.get("qc_cp") or 0) > 0
					or r.get("ngay_loai")):
				continue
			ds.append(y)
			if len(ds) >= TOI_DA_DOI_CHUNG:
				break
		ra[x] = ds
	return ra


def hoa_von(chi_phi, lai_moi_don):
	"""Số đơn tăng thêm để hoà vốn một khoản chi. Không chia khi lãi mỗi đơn <= 0."""
	if chi_phi is None or not lai_moi_don or lai_moi_don <= 0:
		return None
	return int(math.ceil(chi_phi / float(lai_moi_don) - 1e-9))


def danh_gia(ngay_chay, theo_ngay, ngay_loai=(), chi_phi_goc=None, tai_tro=None, don_quy_nguon=None):
	"""Lãi tăng thêm của một đợt quảng cáo so với ngày đối chứng cùng thứ.

	Lãi tăng thêm trước quảng cáo = tổng lãi kỳ chạy - mức đối chứng tương ứng
	(trung bình ngày đối chứng của từng ngày chạy). Hiện song song:
	  sau tiền tiệm chịu = lãi tăng thêm - quảng cáo tiệm chịu (đã cấn trừ trên báo cáo);
	  nếu tự trả toàn bộ = lãi tăng thêm - chi phí gốc (khi có số gốc).
	Đơn Grab quy nguồn (don_quy_nguon) chỉ để hiện cạnh số tăng thêm, không cộng vào.
	Mọi số tiền là số trước thuế."""
	ly = []
	dc = chon_doi_chung(ngay_chay, theo_ngay, ngay_loai)
	so_chay = so_nen = 0.0
	lai_chay = lai_nen = 0.0
	qc = 0
	du = True
	lai_don_nen = []
	for x in ngay_chay:
		r = theo_ngay.get(x)
		if not r or r.get("trang_thai") != TT_DU:
			du = False
			ly.append("Ngày %s chưa đủ dữ liệu." % x.strftime("%d/%m"))
			continue
		if not dc[x]:
			du = False
			ly.append("Ngày %s không có ngày đối chứng cùng thứ đủ dữ liệu." % x.strftime("%d/%m"))
			continue
		nen = [theo_ngay[y] for y in dc[x]]
		so_chay += r["so_don"]
		lai_chay += r["lai_truoc_qc"]
		qc += r.get("qc_cp") or 0
		so_nen += sum(n["so_don"] for n in nen) / float(len(nen))
		lai_nen += sum(n["lai_truoc_qc"] for n in nen) / float(len(nen))
		lai_don_nen += [n["lai_truoc_qc"] / float(n["so_don"]) for n in nen if n["so_don"]]
	ket = {"ngay_chay": [x.isoformat() for x in ngay_chay], "doi_chung": {x.isoformat(): [y.isoformat() for y in v] for x, v in dc.items()},
		"so_don_chay": round(so_chay, 2), "so_don_nen": round(so_nen, 2), "don_quy_nguon": don_quy_nguon,
		"qc_tiem_chiu": int(qc), "chi_phi_goc": so(chi_phi_goc), "tai_tro": so(tai_tro)}
	if not du:
		ket.update(tin_cay="Chưa đủ dữ liệu", ly_do=ly)
		return ket
	tang = so_chay - so_nen
	lai_tang = lai_chay - lai_nen
	lai_moi_don = sum(lai_don_nen) / len(lai_don_nen) if lai_don_nen else None
	goc = so(chi_phi_goc)
	ket.update(tang_don=round(tang, 2), lai_tang_truoc_qc=int(round(lai_tang)),
		lai_sau_tiem_chiu=int(round(lai_tang - qc)),
		lai_neu_tu_tra=None if goc is None else int(round(lai_tang - goc)),
		lai_moi_don=None if lai_moi_don is None else int(round(lai_moi_don)),
		hoa_von_don=hoa_von(goc if goc is not None else qc, lai_moi_don),
		chi_phi_moi_don_tang=int(round((goc if goc is not None else qc) / tang)) if tang > 0 else None)
	if goc is None:
		ly.append("Chưa có chi phí quảng cáo gốc: lãi nếu tự trả chưa tính được.")
	else:
		tt = so(tai_tro)
		if tt is not None and tt + qc != goc:
			ket["lech_goc"] = goc - tt - qc
			ly.append("Chi phí gốc khác tài trợ + tiền tiệm chịu %s đ." % _dt(goc - tt - qc))
	so_dc = [len(v) for v in dc.values()]
	ket["tin_cay"] = "Cao" if min(so_dc) >= 2 and not ly else ("Vừa" if min(so_dc) >= 1 else "Thấp")
	if min(so_dc) < 2:
		ly.append("Có ngày chạy chỉ có một ngày đối chứng.")
	ket["ly_do"] = ly
	return ket
