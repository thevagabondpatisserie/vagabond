"""v977 Đối chiếu công nợ với nhà cung cấp: phần THUẦN, không chạm Frappe.

Anh Việt 22/12/2026: thay thư tay đề nghị đối chiếu công nợ cuối năm bằng một trang web để nhà cung
cấp tự xem số và xác nhận. Phần chạm hệ ở doi_chieu_ncc.py (Thu mua) và cong_ncc.py (trang ngoài).

MỘT NGUỒN: danh sách của Thu mua, trang của nhà cung cấp, biên bản PDF và lúc xác nhận đều đi qua
`tinh`. Số cuối kỳ luôn bằng số dư sổ cái phải trả, vì mỗi dòng sổ rơi vào đúng một cột.
"""
import datetime
import hashlib
import json

HAN_NGAY = 5  # hạn trả lời: cuối kỳ cộng 5 ngày, giống thư cũ (31/12 thì hạn 05/01)
LAP, GUI, LECH, XONG = "Chưa gửi", "Đã gửi", "Có lệch", "Đã xác nhận"
# mã chip -> (chữ trên chip, màu)
CHIP = (("chua_gui", "Chưa gửi"), ("cho", "Chờ trả lời"), ("lech", "Có lệch"), ("doi", "Số đã đổi"), ("xong", "Đã xác nhận"))
COT = ("dau", "phat_sinh", "thanh_toan", "dieu_chinh", "cuoi")
MAX_TEP = 8 * 1024 * 1024
SO_TEP = 10


def _ngay(v):
	return v if isinstance(v, datetime.date) and not isinstance(v, datetime.datetime) else datetime.date.fromisoformat(str(v)[:10])


def _so(v):
	return round(float(v or 0), 2)


def doc_ky(ky, hom_nay):
	"""(từ ngày, đến ngày, tên) của kỳ "2026" hoặc "2026-12". Kỳ sai dạng hay chưa bắt đầu thì None."""
	s, hn = str(ky or "").strip(), _ngay(hom_nay)
	try:
		if len(s) == 4 and s.isdigit():
			tu, den, ten = datetime.date(int(s), 1, 1), datetime.date(int(s), 12, 31), "Năm %s" % s
		elif len(s) == 7 and s[4] == "-" and (s[:4] + s[5:]).isdigit():
			tu = datetime.date(int(s[:4]), int(s[5:]), 1)
			den = (tu + datetime.timedelta(days=32)).replace(day=1) - datetime.timedelta(days=1)
			ten = "Tháng %d/%d" % (tu.month, tu.year)
		else:
			return None
	except ValueError:
		return None
	return (tu, den, ten) if datetime.date(2020, 1, 1) <= tu <= hn else None


def cac_ky(hom_nay):
	"""Bốn kỳ trên chip và kỳ mặc định. Tháng 1 là lúc đối chiếu năm vừa hết nên mặc định năm trước."""
	hn = _ngay(hom_nay)
	t_truoc = hn.replace(day=1) - datetime.timedelta(days=1)
	ds = [{"k": "%d" % hn.year, "ten": "Năm nay"}, {"k": "%d" % (hn.year - 1), "ten": "Năm trước"},
		{"k": hn.strftime("%Y-%m"), "ten": "Tháng này"}, {"k": t_truoc.strftime("%Y-%m"), "ten": "Tháng trước"}]
	return ds, ds[1]["k"] if hn.month == 1 else ds[0]["k"]


def han_tra_loi(den, hom_nay):
	"""Cuối kỳ cộng 5 ngày; gửi muộn thì 5 ngày từ hôm gửi, để không gửi đi một hạn đã qua."""
	return max(_ngay(den), _ngay(hom_nay)) + datetime.timedelta(days=HAN_NGAY)


def het_ky(den, hom_nay):
	"""Chỉ xác nhận được khi đã qua ngày cuối kỳ: trong ngày cuối vẫn còn phát sinh."""
	return _ngay(hom_nay) > _ngay(den)


def xep_loai(r, dau_truoc_erp):
	"""Một chứng từ trong kỳ rơi vào cột nào. Trả (loại, phát sinh, thanh toán, điều chỉnh).

	Phát sinh trừ thanh toán cộng điều chỉnh luôn bằng Có trừ Nợ của chứng từ, nên cuối kỳ khớp sổ."""
	no, co, vt = _so(r.get("no")), _so(r.get("co")), r.get("loai_ct")
	if vt == "Purchase Invoice":
		if r.get("tra_hang"):
			# Hoá đơn trả hàng: Nợ là hàng trả, Có là tiền nhà cung cấp hoàn ngay.
			return "Hàng trả lại", -no, -co, 0.0
		return "Hoá đơn", co, no, 0.0
	if vt == "Payment Entry":
		return ("Thanh toán" if no >= co else "Hoàn tiền"), 0.0, _so(no - co), 0.0
	if vt == "Journal Entry" and str(r.get("ghi_chu") or "").startswith(dau_truoc_erp):
		return "Thanh toán trước khi lên hệ thống", 0.0, _so(no - co), 0.0
	return "Điều chỉnh, cấn trừ", 0.0, 0.0, _so(co - no)


def tinh(dau_ky, dong, dau_truoc_erp):
	"""Biên bản của MỘT nhà cung cấp, tách theo đồng tiền của tài khoản công nợ.

	dau_ky: {đồng tiền: số dư}. dong: chứng từ trong kỳ, đã gộp theo chứng từ và đồng tiền.
	Trả [{tien_te, dau, phat_sinh, thanh_toan, dieu_chinh, cuoi, dong}], đồng Việt Nam đứng đầu."""
	kq = {}

	def o(t):
		return kq.setdefault(t, {"tien_te": t, "dau": 0.0, "phat_sinh": 0.0, "thanh_toan": 0.0, "dieu_chinh": 0.0, "dong": []})
	for t, v in (dau_ky or {}).items():
		o(t)["dau"] = _so(v)
	for r in sorted(dong or (), key=lambda x: (str(x.get("ngay"))[:10], str(x.get("ma")))):
		loai, ps, tt, dc = xep_loai(r, dau_truoc_erp)
		if not (ps or tt or dc):
			continue  # chuyển giữa hai tài khoản công nợ của cùng nhà cung cấp: không đổi số nợ
		k = o(r.get("tien_te") or "VND")
		k["phat_sinh"], k["thanh_toan"], k["dieu_chinh"] = _so(k["phat_sinh"] + ps), _so(k["thanh_toan"] + tt), _so(k["dieu_chinh"] + dc)
		ngay_goc = r.get("ngay_hd") if r.get("loai_ct") == "Purchase Invoice" else r.get("ngay_tra") if loai.endswith("hệ thống") else None
		k["dong"].append({"ngay": str(r.get("ngay"))[:10], "ngay_goc": str(ngay_goc or "")[:10], "loai": loai, "ma": r.get("ma") or "",
			"so_hd": r.get("so_hd") or "", "phat_sinh": ps, "thanh_toan": tt, "dieu_chinh": dc})
	for k in kq.values():
		k["cuoi"] = _so(k["dau"] + k["phat_sinh"] - k["thanh_toan"] + k["dieu_chinh"])
	return sorted((k for k in kq.values() if k["dong"] or k["dau"]), key=lambda k: (k["tien_te"] != "VND", k["tien_te"]))


def tong(khoi):
	"""Năm con số của từng đồng tiền, không kèm chi tiết: phần để lưu lúc gửi, lúc xác nhận và để so."""
	return {k["tien_te"]: {c: _so(k[c]) for c in COT} for k in khoi or ()}


def dau_so(khoi):
	"""Dấu của toàn bộ biên bản, cả từng dòng. Trang gửi lại dấu này khi xác nhận: sổ vừa đổi thì không nhận."""
	tho = [[k["tien_te"], [_so(k[c]) for c in COT], [[d["ma"], d["phat_sinh"], d["thanh_toan"], d["dieu_chinh"]] for d in k["dong"]]] for k in khoi or ()]
	return hashlib.sha256(json.dumps(tho, ensure_ascii=False).encode()).hexdigest()[:32]


def chip(tt, tong_luu, tong_nay):
	"""Mã chip của một dòng: đã xác nhận mà sổ đổi thì là "doi", không còn là xong."""
	if tt == XONG:
		return "xong" if tong_luu == tong_nay else "doi"
	return {GUI: "cho", LECH: "lech"}.get(tt, "chua_gui")


def loc(ds, trang_thai="", nhom="", tu_khoa=""):
	"""(dòng còn lại, số đếm từng chip). Số đếm tính sau nhóm và ô tìm, trước chip trạng thái."""
	from vagabond.bo_loc_thuan import khop_loc

	tim = str(tu_khoa or "").strip().casefold()
	qua = [r for r in ds if (not nhom or r["nhom"] == nhom) and (not tim or tim in " ".join(str(r.get(k) or "") for k in ("ten", "ma", "ncc", "mst")).casefold())]
	dem = {"tat_ca": len(qua)}
	for k, _t in CHIP:
		dem[k] = sum(1 for r in qua if r["chip"] == k)
	thu_tu = {"lech": 0, "doi": 1, "chua_gui": 2, "cho": 3, "xong": 4}
	ra = [r for r in qua if khop_loc(trang_thai, r["chip"])]
	ra.sort(key=lambda r: (thu_tu[r["chip"]], -abs(r["tong"].get("VND", {}).get("cuoi", 0)), r["ten"]))
	return ra, dem


def duoi_tep(b):
	"""Đuôi tệp theo NỘI DUNG thật, không theo tên. Chỉ PDF, JPG, PNG, Excel xlsx; loại khác trả ""."""
	b = b or b""
	if b[:5] == b"%PDF-":
		return "pdf"
	if b[:3] == b"\xff\xd8\xff":
		return "jpg"
	if b[:8] == b"\x89PNG\r\n\x1a\n":
		return "png"
	if b[:4] == b"PK\x03\x04":
		import io
		import zipfile
		try:
			with zipfile.ZipFile(io.BytesIO(b)) as z:
				ten = z.namelist()
				if "xl/workbook.xml" in ten and not any(t.lower().endswith("vbaproject.bin") for t in ten):
					return "xlsx"
		except Exception:
			return ""
	return ""


def doc_so(v):
	"""Số tiền người ngoài gõ: "12.500.000 đ" -> 12500000. Trống hay sai thì None, 0 vẫn là 0."""
	s = str(v if v is not None else "").lower().replace("đ", "").replace("vnd", "").strip()
	am = s.startswith("-")
	s = s.lstrip("-").strip()
	if s.isdigit():
		so = s
	else:
		phan = s.replace(",", ".").replace(" ", ".").split(".")
		if len(phan) < 2 or not phan[0].isdigit() or len(phan[0]) > 3 or any(len(p) != 3 or not p.isdigit() for p in phan[1:]):
			return None
		so = "".join(phan)
	return None if len(so) > 15 else (-int(so) if am else int(so))


def tien(v, tien_te="VND"):
	if tien_te == "VND":
		return "{:,d}".format(int(round(_so(v)))).replace(",", ".") + " đ"
	return "{:,.2f}".format(_so(v)).replace(",", " ").replace(".", ",").replace(" ", ".") + " " + tien_te


def ngay_vn(v):
	s = str(v or "")[:10].split("-")
	return "/".join(reversed(s)) if len(s) == 3 else ""


def la_trang(host, duong, mien):
	"""Trang nhà cung cấp CHỈ có ở "/" của tên miền supplier, không đường nào khác mở được."""
	return str(host or "").split(":")[0].strip().lower() == mien and str(duong or "").strip("/ ") == ""


def khoa_mst(mst):
	"""10 số đầu của mã số thuế (chi nhánh 13 số cùng một pháp nhân), 12 số thì là cá nhân, giữ đủ. Sai dạng thì ""."""
	so = "".join(x for x in str(mst or "") if x.isdigit())
	return so if len(so) == 12 else so[:10] if len(so) in (10, 13) else ""
