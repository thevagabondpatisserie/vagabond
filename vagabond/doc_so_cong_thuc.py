# -*- coding: utf-8 -*-
"""Chụp trang sổ công thức thành phiếu Đề xuất công thức nháp (v880, anh Việt 16/12/2026).

Vì sao có tệp này
-----------------
16/12 Khải (Kế toán) nhắn nhóm ERP Văn phòng: Bếp viết công thức bánh mới vào sổ tay
(ví dụ Đào ganache, Xuân đào confit, Crepe đào), Khải phác Excel, đi hỏi lại rồi mới
khai hệ thống. Khải xin Bếp khai thẳng, Khải chỉ duyệt. Đo trên app: nhập đủ một bánh
vào phiếu dài 8 màn, khoảng 80 lần bấm. Anh Việt chọn phương án A: Bếp chụp trang sổ,
máy đọc thành phiếu nháp, Bếp chọn dòng máy chưa chắc rồi gửi; anh dặn dùng AI rẻ.

Cách làm cho rẻ
- Mô hình rẻ nhất đọc được ảnh (MO_HINH_DOC), ảnh đã thu nhỏ ở điện thoại.
- AI chỉ chép chữ trên sổ (tên viết, số, đơn vị). KHÔNG gửi danh mục hàng cho AI:
  khớp tên với mã làm ở máy chủ bằng de_xuat_cong_thuc.xep_goi_y (không tốn tiền).
- Dòng khớp không chắc thì để Bếp chọn (can_chon); còn dòng đó thì không Gửi được.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import base64
import json
import re

from vagabond import de_xuat_cong_thuc as dx
from vagabond import mo_hinh_ai

# ------------------------------------------------------------ phần thuần

MO_HINH_DOC = mo_hinh_ai.MO_HINH_DOC_ANH
VIEC_AI = "doc_so_cong_thuc"
TOKEN_TRA_LOI = 6000
CHO_GIAY = 120
ANH_TOI_DA = 5
BYTE_TOI_DA = 4 * 1024 * 1024
TRAN_THANG = 400

AI_DANG = "Đang đọc"
AI_XONG = "Đã đọc"
AI_LOI = "Lỗi"

CAC_DVT = {"g": "Gram", "gr": "Gram", "gram": "Gram", "gam": "Gram", "kg": "Kg", "ml": "Ml", "l": "Lít", "lit": "Lít",
	"cai": "Cái", "qua": "Quả", "trung": "Quả", "hop": "Hộp", "goi": "Gói", "la": "Lá"}

HE_THONG = (
	"Bạn chép công thức làm bánh viết tay trong sổ bếp thành JSON. Chỉ chép đúng chữ và số thấy trên ảnh, "
	"không đoán nguyên liệu, không đổi tên, không tự tính lại. Chữ không đọc được thì để chac=false.")

HOI = (
	"Ảnh là các trang sổ của bếp. Mỗi công thức con có một tên (dòng tiêu đề) và các dòng nguyên liệu: "
	"tên viết tắt hoặc tiếng Anh, số lượng, đôi khi có nhiều cột số (ví dụ cột gốc, cột 20, cột 40). "
	"Trả về DUY NHẤT một khối JSON, không chữ nào khác:\n"
	'{"ten_banh": "<tên bánh nếu sổ có, không thì rỗng>", "cong_thuc": [{"ten": "<tên công thức con>", '
	'"me": <tổng gram một mẻ nếu sổ ghi, không thì null>, "cot": ["<nhãn cột thứ 2>", ...], '
	'"dong": [{"viet": "<tên đúng như viết>", "sl": <số ở cột đầu, dấu phẩy đổi thành chấm>, '
	'"dvt": "<g, kg, ml, cái... nếu có, không thì rỗng>", "sl_cot": [<số ở các cột sau>], "chac": <true nếu đọc rõ cả tên và số>}]}]}\n'
	"Ghi chú cách làm (nấu, xay, để lạnh) thì bỏ qua. Một nguyên liệu ghi hai lần thì giữ hai dòng.\n"
	"Chữ bếp hay viết (để đọc nét chữ cho đúng, vẫn chép đúng như viết, không viết đầy đủ ra): "
	"Đường, Đường icing, Bơ, Trứng, Bột, Sữa, Kem, Whip, Gel, Mas, White-C, Dark-C.")


def _so(x):
	"""Số từ AI: nhận 1,5 hay "1.5"; âm, rỗng, chữ thì None. THUẦN."""
	if isinstance(x, bool):
		return None
	if isinstance(x, (int, float)):
		v = float(x)
	else:
		s = str(x or "").strip().replace(",", ".")
		m = re.match(r"^-?\d+(?:\.\d+)?", s)
		if not m:
			return None
		v = float(m.group(0))
	if v <= 0 or v > 1000000:
		return None
	return round(v, 4)


def dvt_chuan(s):
	"""Đơn vị chữ trên sổ thành đơn vị ERP. Trống thì "" (dùng đơn vị của mã); chữ lạ
	(muỗng, chén...) thì None: dòng phải để Bếp kiểm lại số, không tự coi là gram. THUẦN."""
	k = dx.chuan_hoa(s).replace(" ", "")
	if not k:
		return ""
	return CAC_DVT.get(k)


# Đổi được giữa hai đơn vị thì nhân hệ số; còn lại (Ml sang Gram, Quả sang Gram) không đoán.
HE_SO = {("Kg", "Gram"): 1000, ("Lít", "Ml"): 1000}


def quy_doi(sl, tu, den):
	"""Số lượng theo đơn vị sổ (tu) đổi sang đơn vị của mã (den). Không đổi được thì None.
	Codex #839: đổi đơn vị mà giữ số (1 kg thành 1 Gram) làm sai công thức. THUẦN."""
	if not tu or tu == den:
		return sl
	if (tu, den) in HE_SO:
		return round(sl * HE_SO[(tu, den)], 4)
	if (den, tu) in HE_SO:
		return round(sl / HE_SO[(den, tu)], 6)
	return None


def lay_json(chu):
	"""Khối JSON đầu tiên trong câu trả lời (AI hay bọc ```json). Hỏng thì None. THUẦN."""
	t = str(chu or "")
	t = re.sub(r"```(?:json)?", "", t)
	a, b = t.find("{"), t.rfind("}")
	if a < 0 or b <= a:
		return None
	try:
		v = json.loads(t[a:b + 1])
	except (TypeError, ValueError):
		return None
	return v if isinstance(v, dict) else None


def doc_tra_loi(chu):
	"""Câu trả lời của AI thành {"ten_banh", "cong_thuc": [{"ten", "me", "cot", "dong": [...]}]}.
	Bỏ dòng không tên, bỏ công thức không còn dòng. Dòng có tên mà không đọc được số
	vẫn GIỮ (sl None) để Bếp nhập lại, không bỏ âm thầm (Codex #839). Không đọc được
	thì ValueError (câu báo cho người dùng). THUẦN."""
	v = lay_json(chu)
	if v is None:
		raise ValueError("Máy chưa đọc được trang sổ. Chụp lại rõ hơn, đủ sáng, thẳng trang.")
	ra = {"ten_banh": str(v.get("ten_banh") or "").strip()[:140], "cong_thuc": []}
	for c in v.get("cong_thuc") or []:
		if not isinstance(c, dict):
			continue
		dong = []
		for d in c.get("dong") or []:
			if not isinstance(d, dict):
				continue
			viet = str(d.get("viet") or "").strip()[:140]
			sl = _so(d.get("sl"))
			if not viet:
				continue
			khac = [s for s in (_so(x) for x in (d.get("sl_cot") or []) if not isinstance(d.get("sl_cot"), str)) if s is not None]
			dv = dvt_chuan(d.get("dvt"))
			y = {"viet": viet, "sl": sl, "dvt": dv or "", "sl_cot": khac[:6], "chac": d.get("chac") is not False}
			if dv is None:
				y["dvt_la"] = str(d.get("dvt")).strip()[:20]
			dong.append(y)
		if not dong:
			continue
		cot = [str(x).strip()[:20] for x in (c.get("cot") or []) if str(x).strip()] if isinstance(c.get("cot"), list) else []
		ra["cong_thuc"].append({"ten": str(c.get("ten") or "").strip()[:140] or "Công thức %d" % (len(ra["cong_thuc"]) + 1),
			"me": _so(c.get("me")), "cot": cot[:6], "dong": dong})
	if not ra["cong_thuc"]:
		raise ValueError("Máy không thấy dòng nguyên liệu nào trên ảnh. Chụp gần hơn, đủ sáng.")
	return ra


# Bếp chọn cùng một mã cho cùng một chữ viết ở từ bấy nhiêu phiếu đã gửi thì máy tự khớp.
HOC_CHAC = 2


def khop_ma(viet, ung_vien, chac=True):
	"""Chọn mã cho một tên viết trên sổ. THUẦN.

	ung_vien: [{"ma", "ten", "dvt"}] (đã lấy theo chữ, đã lọc nhóm nguyên liệu), mã Bếp
	từng chọn cho đúng chữ viết này có thêm "hoc": số phiếu. Trả {"ma": mã chắc hoặc "",
	"chon": [tối đa 3 mã gợi ý khi chưa chắc]}.
	- Máy nhớ (19/12): Bếp đã chọn một mã duy nhất cho chữ này từ HOC_CHAC phiếu trở lên
	  thì khớp luôn; chọn ít hơn hoặc từng chọn nhiều mã thì mã đã chọn đứng đầu gợi ý.
	- Còn lại chắc khi: AI đọc rõ, có đúng một mã đứng đầu, và mã đó chứa ĐỦ mọi chữ
	  của tên viết (hoặc của tên đầy đủ khi Bếp viết tắt: Whip, Gel). Còn lại để Bếp chọn."""
	ung_vien = list(ung_vien or ())
	hoc = sorted([u for u in ung_vien if u.get("hoc")], key=lambda u: (-u["hoc"], u["ma"]))
	ma_hoc = {u["ma"] for u in hoc}
	cach = dx.mo_rong(viet)
	xep = dx.xep_nhieu_cach(cach, [u for u in ung_vien if not u.get("hoc")], toi_da=6)
	chon = [{"ma": u["ma"], "ten": u.get("ten") or u["ma"], "dvt": u.get("dvt") or "Gram"}
		for u in (hoc + [x for x in xep if x["ma"] not in ma_hoc])[:3]]
	if hoc:
		if chac and len(hoc) == 1 and hoc[0]["hoc"] >= HOC_CHAC:
			return {"ma": hoc[0]["ma"], "chon": []}
		return {"ma": "", "chon": chon}
	if not xep or not chac:
		return {"ma": "", "chon": chon}
	for c in cach:
		k = _khop_mot(c, viet, [u for u in ung_vien if not u.get("hoc")])
		if k:
			return {"ma": k, "chon": []}
	return {"ma": "", "chon": chon}


def _khop_mot(ten, viet, ung_vien):
	"""Mã chắc cho một cách gọi (ten) của chữ viết, không có thì "". THUẦN."""
	xep = dx.xep_goi_y(ten, ung_vien, toi_da=6)
	chu = dx.tach_chu(ten)
	if not xep or not chu:
		return ""
	dau = xep[0]
	hoa = [u for u in xep if u["diem"] == dau["diem"]]
	# Số trong tên (Kem vani 2, Bơ 82) phải có trong tên mã: tach_chu bỏ số nên không tự
	# khớp "Kem vani 2" vào mã "Kem vani 1" (Codex #839 vòng 3).
	if _so_ten(viet) - _so_ten(dau.get("ten")):
		return ""
	if dau["diem"] == len(chu) and (len(hoa) == 1 or dx.chuan_hoa(dau.get("ten")) == dx.chuan_hoa(ten)):
		return dau["ma"]
	return ""


def hoc_lua_chon(cac_du_lieu):
	"""Bếp và Kế toán đã chọn mã nào cho chữ viết nào, đọc từ du_lieu các phiếu đã gửi.
	Trả {chữ viết đã bỏ dấu: {mã: số phiếu}}; mỗi phiếu đếm một lần cho một cặp. THUẦN."""
	ra = {}
	for du in cac_du_lieu or ():
		try:
			d = dx.doc_du_lieu(du)
		except (TypeError, ValueError):
			continue
		cap = set()
		for x in d.get("dong") or ():
			if not isinstance(x, dict):
				continue
			for y in [x] + list(((x.get("con") or {}).get("dong") or [])):
				if isinstance(y, dict) and y.get("viet") and y.get("ma") and not y.get("can_chon"):
					k = dx.chuan_hoa(y["viet"])
					if k:
						cap.add((k, y["ma"]))
		for k, m in cap:
			ra.setdefault(k, {})
			ra[k][m] = ra[k].get(m, 0) + 1
	return ra


XEM_SO_CHUA_CHAC = "Máy đọc dòng này chưa chắc: so với sổ rồi nhập lại số."


def _so_ten(s):
	"""Các con số đứng riêng trong tên (1, 2, 82...). THUẦN."""
	return {t for t in dx.chuan_hoa(s).split() if t.isdigit()}


def _cung_ten(a, b):
	"""Hai tên chỉ cùng một công thức con trong phiếu (bỏ dấu, bỏ chữ chung chung, GIỮ số:
	"Kem vani 1" khác "Kem vani 2"). THUẦN."""
	x, y = dx.tach_chu(a), dx.tach_chu(b)
	return bool(x) and sorted(x) == sorted(y) and _so_ten(a) == _so_ten(b)


def _noi_trong(viet, ct, i):
	"""Các công thức con khác trong phiếu mà dòng sổ trỏ tới. Tên khớp nguyên văn (bỏ dấu)
	thì ưu tiên; không có thì khớp theo chữ. Trả danh sách chỉ số; hơn một là chưa rõ,
	không được tự chọn cái đầu (Codex #839 vòng 3). THUẦN."""
	khac = [j for j in range(len(ct)) if j != i]
	dung = [j for j in khac if dx.chuan_hoa(viet) and dx.chuan_hoa(viet) == dx.chuan_hoa(ct[j]["ten"])]
	return dung or [j for j in khac if _cung_ten(viet, ct[j]["ten"])]


def dung_nhap(kq, tim_ung_vien, id_moi=None):
	"""Kết quả đọc sổ thành du_lieu của phiếu Mới (de_xuat_cong_thuc.doc_du_lieu). THUẦN.

	tim_ung_vien(viet) -> [{"ma", "ten", "dvt"}] (phần chạm hệ đưa vào).
	Mỗi công thức con là một thành phần mới có công thức con. Dòng nguyên liệu trùng
	tên một công thức con khác trong cùng phiếu thì trỏ vào nó (dong_id), không tìm mã.
	Mẻ ra: sổ ghi thì giữ, không thì để trống cho lúc lưu cộng. Bếp không chọn cấp (dich trống):
	Kế toán xếp lúc lên mã."""
	id_moi = id_moi or (lambda i: "s%d" % i)
	ct = kq.get("cong_thuc") or []
	ids = [id_moi(i) for i in range(len(ct))]
	dong = []
	for i, c in enumerate(ct):
		con = []
		for d in c["dong"]:
			so = d.get("dvt") or ""
			y = {"viet": d["viet"], "ten": d["viet"], "sl": d["sl"] or 0, "dvt": so or "Gram", "dvt_so": so}
			if d.get("sl_cot"):
				y["sl_cot"] = d["sl_cot"]
			if d.get("dvt_la"):
				y["xem_so"] = 'Sổ ghi đơn vị "%s": nhập lại số theo đơn vị của mã.' % d["dvt_la"]
			if not d["sl"]:
				y["xem_so"] = "Máy không đọc được số trên sổ: nhập số."
			elif not d.get("chac", True):
				# Một nguồn cho MỌI nhánh (mã danh mục, thành phần trong phiếu, dòng trùng):
				# số máy đọc chưa chắc phải được Bếp nhập lại, chọn mã không xoá cảnh báo này
				# (Codex #839 vòng 2 và 4).
				y["xem_so"] = XEM_SO_CHUA_CHAC
			noi = _noi_trong(d["viet"], ct, i)
			trong = [ids[j] for j in noi]
			if len(trong) > 1:
				# Trùng nhiều thành phần trong phiếu: không tự nối cái đầu; dòng vàng để Bếp
				# chọn đúng thành phần (chon_trong), còn chờ thì không Gửi được.
				y["can_chon"] = 1
				y["chon"] = []
				y["chon_trong"] = [{"id": ids[j], "ten": ct[j]["ten"]} for j in noi]
			elif trong:
				y["dong_id"] = trong[0]
				y["ten"] = ct[ids.index(trong[0])]["ten"]
				y["dvt"] = "Gram"
				if d["sl"] and quy_doi(d["sl"], so, "Gram") is None:
					y["xem_so"] = "Sổ ghi %s %s, thành phần trong phiếu tính bằng gram: nhập lại số." % (d["sl"], so)
				elif d["sl"]:
					y["sl"] = quy_doi(d["sl"], so, "Gram")
			else:
				k = khop_ma(d["viet"], tim_ung_vien(d["viet"]), d.get("chac", True))
				u = [x for x in tim_ung_vien(d["viet"]) if x["ma"] == k["ma"]][:1] if k["ma"] else []
				dv = (u[0].get("dvt") or "Gram") if u else ""
				q = quy_doi(d["sl"], so, dv) if u and d["sl"] else None
				if u and (q is not None or not d["sl"]):
					y.update({"ma": u[0]["ma"], "ten": u[0].get("ten") or u[0]["ma"], "dvt": dv})
					if q is not None:
						y["sl"] = q
				else:
					# Đơn vị sổ không đổi được sang đơn vị của mã: để Bếp chọn, không tự khớp.
					y["can_chon"] = 1
					y["chon"] = k["chon"] or [{"ma": x["ma"], "ten": x.get("ten") or x["ma"], "dvt": x.get("dvt") or "Gram"} for x in u]
			con.append(y)
		# Sổ không ghi mẻ ra thì để trống: lúc lưu máy cộng các dòng gram theo số Bếp đã sửa
		# (chuan_bi_luu), không chốt tổng từ số máy vừa đọc.
		me = c.get("me") or 0
		x = {"id": ids[i], "ten": c["ten"], "viet": c["ten"], "dvt": "Gram", "dich": "", "gram": {},
			"con": {"me": me, "dong": con}}
		if c.get("cot"):
			x["cot"] = c["cot"]
		dong.append(x)
	return {"sizes": [], "dong": dong}


def dau_phieu(ten_banh, sizes):
	"""Tên bánh và size Bếp đã nhập trên phiếu trống trước khi chụp sổ (v887). Đầu vào
	từ trình duyệt: chỉ nhận chuỗi, cắt độ dài, bỏ size rỗng, trùng. THUẦN."""
	if isinstance(sizes, str):
		try:
			sizes = json.loads(sizes or "[]")
		except ValueError:
			sizes = []
	ra = []
	for x in sizes if isinstance(sizes, list) else []:
		t = str(x).strip()[:20] if isinstance(x, (str, int)) else ""
		if t and t not in ra:
			ra.append(t)
	ten = ten_banh.strip()[:140] if isinstance(ten_banh, str) else ""
	return {"ten_banh": ten, "sizes": ra[:12]}


def giu_sizes(d, du_lieu_cu):
	"""Kết quả máy đọc thay phần thành phần, giữ size đã có trên phiếu (v887). THUẦN."""
	d = dict(d)
	d["sizes"] = dx.doc_du_lieu(du_lieu_cu)["sizes"] or d.get("sizes") or []
	return d


def tong_gram(dong_con):
	"""Mẻ ra mặc định: một nguồn với lúc lưu phiếu (de_xuat_cong_thuc.tong_gram_con). THUẦN."""
	return dx.tong_gram_con(dong_con)


def dem(du_lieu):
	"""Số dòng con đã có mã (hoặc trỏ công thức con trong phiếu) và số dòng còn chờ chọn. THUẦN."""
	d = dx.doc_du_lieu(du_lieu)
	khop = cho = 0
	for x in d["dong"]:
		for y in ((x.get("con") or {}).get("dong") or []):
			if not isinstance(y, dict):
				continue
			if (y.get("can_chon") and not y.get("ma")) or y.get("xem_so"):
				cho += 1
			else:
				khop += 1
	return {"khop": khop, "cho": cho}


def loai_anh(b):
	"""Loại ảnh theo byte đầu. Chỉ nhận JPEG, PNG, WebP. THUẦN."""
	if b[:3] == b"\xff\xd8\xff":
		return "image/jpeg"
	if b[:8] == b"\x89PNG\r\n\x1a\n":
		return "image/png"
	if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
		return "image/webp"
	return None


def giai_anh(ds):
	"""Danh sách chuỗi base64 (có hay không tiền tố data:) thành [(byte, loại)]. Kiểm số ảnh,
	cỡ, loại; sai thì ValueError câu báo. THUẦN."""
	if isinstance(ds, str):
		try:
			ds = json.loads(ds or "[]")
		except ValueError:
			ds = []
	ds = [x for x in (ds or []) if isinstance(x, str) and x.strip()]
	if not ds:
		raise ValueError("Chưa có ảnh nào. Chụp hoặc chọn ảnh trang sổ.")
	if len(ds) > ANH_TOI_DA:
		raise ValueError("Mỗi lần chụp tối đa %d trang sổ." % ANH_TOI_DA)
	ra = []
	for s in ds:
		if "," in s[:80]:
			s = s.split(",", 1)[1]
		try:
			b = base64.b64decode(s, validate=False)
		except Exception:
			raise ValueError("Ảnh hỏng, chụp lại.")
		if len(b) > BYTE_TOI_DA:
			raise ValueError("Ảnh lớn hơn 4 MB, chụp lại.")
		k = loai_anh(b)
		if not k:
			raise ValueError("Chỉ nhận ảnh JPG, PNG hoặc WebP.")
		ra.append((b, k))
	return ra


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402


def _ung_vien(viet):
	"""Mã có sẵn gần với một tên viết: một nguồn với nút gợi ý mã gần giống của phiếu
	(chỉ nhóm nguyên liệu, bán thành phẩm; dòng sổ là công thức con nên không có bao bì)."""
	return dx.ung_vien_ma(viet)


SO_PHIEU_HOC = 300


def _da_hoc():
	"""Lựa chọn của Bếp và Kế toán trên các phiếu Mới đã gửi gần nhất (hoc_lua_chon)."""
	ds = frappe.get_all(dx.DT, filters={"loai": dx.LOAI_MOI, "trang_thai": ["in", [dx.TT_CHO, dx.TT_DA_TAO, dx.TT_XONG]]},
		fields=["du_lieu"], order_by="modified desc", limit_page_length=SO_PHIEU_HOC)
	return hoc_lua_chon([r.du_lieu for r in ds])


def _bo_nho():
	cache, hoc = {}, []

	def tim(viet):
		k = dx.chuan_hoa(viet)
		if k not in cache:
			if not hoc:
				hoc.append(_da_hoc())
			da = hoc[0].get(k) or {}
			# Mã đã học phải còn trong nhóm được vào công thức (lọc lại ở máy chủ).
			uv = [dict(u, hoc=da[u["ma"]]) for u in dx.ma_trong_nhom(list(da))]
			co = {u["ma"] for u in uv}
			cache[k] = uv + [u for u in _ung_vien(viet) if u["ma"] not in co]
		return cache[k]
	return tim


def _ghi(name, v):
	doc = frappe.get_doc(dx.DT, name)
	for k, x in v.items():
		doc.set(k, x)
	dx._luu_doc(doc)
	frappe.db.commit()


def _luot_thang():
	"""Giữ một lượt đọc trong tháng; quá trần thì False (chặn vòng lặp hỏng đốt tiền)."""
	k = "vgb:doc_so_ct:%s" % frappe.utils.nowdate()[:7]
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) <= TRAN_THANG


@frappe.whitelist()
def doc_anh(anh, ten_banh=None, sizes=None):
	"""Bếp chụp trang sổ: lưu ảnh vào một phiếu Nháp mới (ảnh riêng tư, gắn phiếu) rồi xếp
	việc nền đọc. Màn mở phiếu ngay, hỏi lại tới khi đọc xong.

	v887: chụp từ phiếu mới còn trống thì mang theo tên bánh và size Bếp đã nhập
	(Codex #845), máy đọc xong vẫn giữ."""
	dx._kiem_lap()
	dau = dau_phieu(ten_banh, sizes)
	try:
		anh = giai_anh(anh)
	except ValueError as e:
		frappe.throw(str(e))
	doc = frappe.new_doc(dx.DT)
	doc.loai = dx.LOAI_MOI
	doc.trang_thai = dx.TT_NHAP
	doc.nguoi_de_xuat = frappe.session.user
	doc.ten_banh = dau["ten_banh"]
	doc.du_lieu = json.dumps({"sizes": dau["sizes"], "dong": []}, ensure_ascii=False)
	doc.ai_trang_thai = AI_DANG
	doc.flags.vgb_de_xuat_ct = True
	doc.insert(ignore_permissions=True)
	urls = []
	for i, (b, k) in enumerate(anh, 1):
		duoi = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[k]
		f = frappe.get_doc({"doctype": "File", "file_name": "so-%s-%d.%s" % (doc.name, i, duoi), "content": b,
			"attached_to_doctype": dx.DT, "attached_to_name": doc.name, "is_private": 1})
		try:
			f.insert(ignore_permissions=True)
		except (OSError, ValueError, TypeError):
			# Đầu tệp đúng mà thân hỏng: thư viện ảnh của Frappe không mở được.
			frappe.throw("Ảnh hỏng, chụp lại.")
		urls.append(f.file_url)
	doc.anh_so = json.dumps(urls)
	dx._luu_doc(doc)
	_xep(doc.name)
	return dx._cho_man(doc)


@frappe.whitelist()
def doc_lai(name):
	"""Đọc lại ảnh sổ của phiếu (lần trước lỗi). Chỉ lúc phiếu còn Nháp và chưa có dòng nào."""
	dx._kiem_lap()
	doc = dx._doc_khoa(name)
	if doc.nguoi_de_xuat != frappe.session.user and not dx._la_duyet():
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	if doc.trang_thai != dx.TT_NHAP or not json.loads(doc.anh_so or "[]"):
		frappe.throw("Chỉ đọc lại được phiếu Nháp có ảnh sổ.")
	if dx.doc_du_lieu(doc.du_lieu)["dong"]:
		frappe.throw("Phiếu đã có thành phần. Sửa thẳng trên phiếu, hoặc chụp trang sổ thành phiếu mới.")
	doc.ai_trang_thai = AI_DANG
	doc.ai_loi = ""
	dx._luu_doc(doc)
	_xep(doc.name)
	return dx._cho_man(doc)


def _xep(name):
	frappe.enqueue("vagabond.doc_so_cong_thuc.chay", queue="long", timeout=300, job_id="doc-so-ct-" + name,
		deduplicate=True, enqueue_after_commit=True, name=name)


def _khoa():
	from vagabond.lib import cfg, key
	return key(cfg(), "tro_ly_khoa")


def _goi_ai(anh):
	"""Gọi AI đọc ảnh, trả chữ. Lỗi thì RuntimeError câu báo."""
	try:
		import requests
	except ImportError:
		raise RuntimeError("Máy chủ thiếu thư viện gọi AI.")
	from vagabond import mo_hinh_ai, tro_ly_loi
	khoa = _khoa()
	if not khoa:
		raise RuntimeError("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý). Báo quản trị hệ thống.")
	noi = [{"type": "image", "source": {"type": "base64", "media_type": k, "data": base64.b64encode(b).decode()}} for b, k in anh]
	noi.append({"type": "text", "text": HOI})
	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, MO_HINH_DOC,
		lambda m: mo_hinh_ai.than_yeu_cau(m, HE_THONG, noi, TOKEN_TRA_LOI, 0), CHO_GIAY, viec=VIEC_AI)
	if r.status_code >= 400:
		try:
			than = r.json()
		except Exception:
			than = getattr(r, "text", "")[:2000]
		raise RuntimeError(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
	return mo_hinh_ai.doc_chu(r.json())


def _anh_cua(doc):
	ra = []
	for u in json.loads(doc.anh_so or "[]"):
		ten = frappe.db.get_value("File", {"file_url": u, "attached_to_doctype": dx.DT, "attached_to_name": doc.name}, "name")
		if not ten:
			continue
		b = frappe.get_doc("File", ten).get_content(encodings=[])
		if isinstance(b, str):
			b = b.encode("latin-1")
		k = loai_anh(b)
		if k:
			ra.append((b, k))
	return ra


def chay(name):
	"""Việc nền: đọc ảnh, khớp mã, ghi nháp vào phiếu. Mọi lỗi ghi lên phiếu (ai_loi) để
	màn nói đúng chuyện. Phiếu đã có người sửa (không còn Đang đọc) thì không ghi đè."""
	try:
		doc = frappe.get_doc(dx.DT, name)
		if doc.ai_trang_thai != AI_DANG:
			return
		anh = _anh_cua(doc)
		if not anh:
			_ghi(name, {"ai_trang_thai": AI_LOI, "ai_loi": "Không thấy ảnh sổ của phiếu. Chụp lại."})
			return
		if not _luot_thang():
			_ghi(name, {"ai_trang_thai": AI_LOI, "ai_loi": "Đã dùng đủ %d lượt đọc sổ trong tháng. Báo quản trị hệ thống." % TRAN_THANG})
			return
		kq = doc_tra_loi(_goi_ai(anh))
		d = dung_nhap(kq, _bo_nho(), lambda i: "s%d%s" % (i, frappe.generate_hash(length=4)))
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % dx.DT, (name,))
		doc = frappe.get_doc(dx.DT, name)
		if doc.ai_trang_thai != AI_DANG:
			return
		d = giu_sizes(d, doc.du_lieu)
		v = {"du_lieu": json.dumps(d, ensure_ascii=False), "ai_trang_thai": AI_XONG, "ai_loi": ""}
		if not (doc.ten_banh or "").strip() and kq.get("ten_banh"):
			v["ten_banh"] = kq["ten_banh"]
		_ghi(name, v)
	except Exception as e:
		frappe.db.rollback()
		if not isinstance(e, (ValueError, RuntimeError)):
			frappe.log_error(frappe.get_traceback(), "doc_so_cong_thuc: %s" % name)
		try:
			_ghi(name, {"ai_trang_thai": AI_LOI, "ai_loi": (str(e) or "Lỗi không rõ khi đọc sổ.")[:300]})
		except Exception:
			frappe.log_error(frappe.get_traceback(), "doc_so_cong_thuc: ghi loi")
