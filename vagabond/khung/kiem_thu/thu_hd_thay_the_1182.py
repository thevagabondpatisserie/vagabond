"""v1182 Hoá đơn mua đã bị nhà cung cấp thay thế hoặc huỷ (hd_thay_the.quet).

Anh Việt 29/12/2026: "Cái này sửa hoài vậy. Đã sửa mấy lần rồi." Bẫy đã làm hỏng ba lần sửa
trước: hoá đơn mua dựng lúc tờ gốc còn là "Gốc", tờ thay thế về sau hơn một tháng, lượt kéo
không quay lại hỏi tờ gốc nên bảng M-Invoice vẫn ghi "Gốc". Ca dựng đúng chuỗi đó rồi chạy
CHÍNH hàm quet() với bảng giả. Dữ liệu giả.
"""

import re
from contextlib import ExitStack
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import vagabond
from vagabond import hd_dieu_chinh as hdc
from vagabond import hd_thay_the as tt
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC_MA = Path(__file__).resolve().parents[2]
MST = "0300000001"


def _mi(ten, so, trang_thai="Gốc", hd_goc="", mst=MST, ky="C26THU", loai="Đầu vào"):
	return dict(name=ten, so_hd=so, ky_hieu=ky, mst_doi_tac=mst, trang_thai=trang_thai, hd_goc=hd_goc, loai=loai,
		ngay_lap="2026-10-01")


def _pi(ten, mi, docstatus=0, huy=0, dau=""):
	return dict(name=ten, custom_minvoice_id=mi, docstatus=docstatus, vgb_huy=huy, bill_no=ten[-3:],
		supplier_name="NCC THỬ", grand_total=1000000, company="C", creation="1", vgb_to_thay_the=dau)


def _du_lieu(**pi_goc):
	mi = [_mi("G", "00000100"), _mi("T", "205", "Thay thế", "KH C26THU - So 100 - Ngay 2026-10-01"),
		# Dễ nhầm: số đuôi 100, khác ký hiệu, khác người bán, chiều bán ra.
		_mi("X1", "9100"), _mi("X2", "100", ky="C25KHAC"), _mi("X3", "100", mst="0300000002"),
		_mi("X4", "100", loai="Đầu ra")]
	pi = [dict(_pi("HD-100", "G"), **pi_goc), _pi("HD-205", "T"), _pi("HD-X1", "X1"), _pi("HD-X2", "X2"), _pi("HD-X3", "X3")]
	return mi, pi


class _Nem(Exception):
	pass


def _hop(v, dk):
	if not isinstance(dk, (list, tuple)):
		return v == dk
	op, gt = dk
	return {"in": lambda: v in gt, "<": lambda: v < gt, "!=": lambda: v != gt,
		"like": lambda: bool(re.fullmatch(re.escape(gt).replace("%", ".*"), str(v or "")))}[op]()


class _He:
	"""Bảng giả sống qua nhiều lượt quet()."""

	def __init__(self, mi, pi, giu=()):
		self.bang = {hdc.DT_HD: {r["name"]: r for r in deepcopy(mi)}, hdc.PI: {r["name"]: r for r in deepcopy(pi)}}
		self.kenh_tat = False
		self.giu, self.tin, self.ly_do, self.ghi = set(giu), [], {}, 0
		self.fr = SimpleNamespace(ValidationError=_Nem, local=SimpleNamespace(message_log=["tin cũ"]),
			get_all=self.get_all, get_doc=lambda dt, ten: SimpleNamespace(**self.bang[dt][ten]),
			db=SimpleNamespace(exists=lambda *a: True, get_value=self.get_value, set_value=self.set_value))

	def get_all(self, dt, filters=None, fields=None, **k):
		return [dict(r) for r in self.bang[dt].values() if all(_hop(r.get(o), d) for o, d in (filters or {}).items())]

	def get_value(self, dt, ten, f=None, as_dict=False, **k):
		r = self.bang[dt].get(ten)
		return None if r is None else dict(r) if as_dict else r.get(f)

	def set_value(self, dt, ten, f, v=None, **k):
		self.ghi += 1
		self.bang[dt][ten].update(f if isinstance(f, dict) else {f: v})

	def huy(self, doc, ly_do):
		if doc.docstatus != 0 or doc.name in self.giu:
			self.fr.local.message_log.append("lời từ chối")
			raise _Nem("không huỷ được")
		self.bang[hdc.PI][doc.name]["vgb_huy"] = 1
		self.ly_do[doc.name] = ly_do

	def bao(self, *a, **k):
		if self.kenh_tat or k["khoa"] in [x["khoa"] for x in self.tin]:
			return []
		self.tin.append(dict(k, dong=a[3]))
		return ["TIN"]

	def chay(self, ham, *a, **k):
		with ExitStack() as s:
			s.enter_context(patch.object(tt, "_frappe", lambda: self.fr))
			s.enter_context(patch.object(hdc, "_frappe", lambda: self.fr))
			s.enter_context(patch.object(hdc, "co_truong", lambda *x: True))
			for ten, gia in (("chung_tu", dict(danh_dau_huy=self.huy)), ("kenh_zalo", dict(bao_hoac_ghi_loi=self.bao)),
					("tin_kho", dict(_app=lambda d: d, tien=str))):
				s.enter_context(patch.object(vagabond, ten, SimpleNamespace(**gia), create=True))
			return ham(*a, **k)

	def pi(self, ten):
		return self.bang[hdc.PI][ten]


@ca("v1182 tờ gốc dựng nháp từ trước, tờ thay thế về sau, bảng vẫn ghi Gốc: máy tự huỷ nháp tờ gốc, không đụng tờ nào khác")
def _huy_nhap():
	he = _He(*_du_lieu())
	kq = he.chay(tt.quet)
	la("huỷ đúng một tờ", kq, {"huy": ["HD-100"], "bao": []})
	la("tờ gốc là phiếu huỷ nháp, vẫn docstatus 0", (he.pi("HD-100")["vgb_huy"], he.pi("HD-100")["docstatus"]), (1, 0))
	dung("lý do nêu tờ thay thế", "C26THU/205" in he.ly_do["HD-100"])
	la("dấu trên tờ gốc", he.pi("HD-100")["vgb_to_thay_the"], "Thay bởi hoá đơn C26THU/205")
	la("bảng M-Invoice ghi lại đúng", he.bang[hdc.DT_HD]["G"]["trang_thai"], "Bị thay thế")
	la("tờ thay thế và các tờ dễ nhầm giữ nguyên",
		[(p["vgb_huy"], p["vgb_to_thay_the"]) for t, p in he.bang[hdc.PI].items() if t != "HD-100"], [(0, "")] * 4)
	la("các tờ M-Invoice khác giữ trạng thái", [he.bang[hdc.DT_HD][x]["trang_thai"] for x in ("T", "X1", "X2", "X3", "X4")],
		["Thay thế", "Gốc", "Gốc", "Gốc", "Gốc"])
	la("không phiền ai", he.tin, [])


@ca("v1182 chạy lại không đổi gì; Kế toán gỡ dấu huỷ thì máy không huỷ lại")
def _chay_lai():
	he = _He(*_du_lieu())
	he.chay(tt.quet)
	truoc = he.ghi
	la("lượt hai không làm gì", he.chay(tt.quet), {"huy": [], "bao": []})
	la("lượt hai không ghi", he.ghi, truoc)
	he.pi("HD-100")["vgb_huy"] = 0
	he.chay(tt.quet)
	la("giữ quyết định của Kế toán", he.pi("HD-100")["vgb_huy"], 0)


@ca("v1182 tờ gốc đã ghi sổ: máy KHÔNG đụng, báo Kế toán đúng một lần dù chạy nhiều lượt")
def _da_ghi_so():
	he = _He(*_du_lieu(docstatus=1))
	la("chỉ báo", he.chay(tt.quet), {"huy": [], "bao": ["HD-100"]})
	he.chay(tt.quet)
	la("chứng từ giữ nguyên", (he.pi("HD-100")["docstatus"], he.pi("HD-100")["vgb_huy"]), (1, 0))
	la("màn vẫn thấy tờ này hết hiệu lực", he.pi("HD-100")["vgb_to_thay_the"], "Thay bởi hoá đơn C26THU/205")
	la("một tin", len(he.tin), 1)
	dung("tin nói đã ghi sổ và tờ nào thay", "đã ghi sổ" in " ".join(he.tin[0]["dong"]) and "C26THU/205" in " ".join(he.tin[0]["dong"]))
	dung("bấm tin mở đúng tờ", he.tin[0]["link"].endswith("mo=HD-100"))


@ca("v1190 Kế toán ghi sổ, hoặc Kế toán huỷ, đúng lúc máy đang quét: đọc lại dưới khoá rồi mới quyết (Codex #1201)")
def _chen_giua():
	def chay(**moi):
		he = _He(*_du_lieu())
		cu = he.get_value

		def doc(dt, ten, f=None, as_dict=False, for_update=False, **k):
			if dt == hdc.PI and for_update:
				he.pi(ten).update(moi)
			return cu(dt, ten, f, as_dict)
		he.fr.db.get_value = doc
		return he, he.chay(tt.quet)
	he, kq = chay(docstatus=1)
	la("vừa ghi sổ: chỉ báo, không huỷ", (kq, he.pi("HD-100")["vgb_huy"]), ({"huy": [], "bao": ["HD-100"]}, 0))
	la("tin nói đúng là đã ghi sổ", [x["khoa"] for x in he.tin], ["hd-thay-the:HD-100:so"])
	he, kq = chay(docstatus=2)
	la("vừa bị huỷ: không làm gì", (kq, he.tin), ({"huy": [], "bao": []}, []))


@ca("v1182 kênh báo tắt lúc phát hiện: chưa đóng dấu, bật lại thì lượt sau vẫn báo Kế toán đúng một lần")
def _kenh_tat():
	he = _He(*_du_lieu(docstatus=1))
	he.kenh_tat = True
	la("chưa báo được", he.chay(tt.quet), {"huy": [], "bao": []})
	la("chưa đóng dấu", he.pi("HD-100")["vgb_to_thay_the"], "")
	he.kenh_tat = False
	la("bật lại thì báo", he.chay(tt.quet)["bao"], ["HD-100"])
	he.chay(tt.quet)
	la("một tin", len(he.tin), 1)
	he = _He(*_du_lieu(), giu=["HD-100"])
	he.chay(tt.quet)
	he.pi("HD-100")["docstatus"] = 1
	la("nháp đã báo rồi mới ghi sổ: báo tiếp vì việc cần làm đã khác", (he.chay(tt.quet)["bao"], len(he.tin)), (["HD-100"], 2))


@ca("v1182 tờ nháp đang làm chứng từ của hồ sơ chi: không huỷ, báo một lần, gỡ khỏi hồ sơ thì lượt sau huỷ")
def _dang_giu():
	he = _He(*_du_lieu(), giu=["HD-100"])
	la("chỉ báo", he.chay(tt.quet), {"huy": [], "bao": ["HD-100"]})
	he.chay(tt.quet)
	la("không huỷ", he.pi("HD-100")["vgb_huy"], 0)
	la("một tin", len(he.tin), 1)
	la("lời từ chối không hiện lên màn người bấm Đồng bộ", he.fr.local.message_log, ["tin cũ"])
	he.giu.clear()
	la("lượt sau huỷ", he.chay(tt.quet)["huy"], ["HD-100"])


@ca("v1182 M-Invoice báo Đã huỷ mà không có tờ thay: nháp cũng được huỷ, lý do nói đúng")
def _da_huy():
	mi, pi = _du_lieu()
	mi = [dict(r, trang_thai="Đã huỷ") if r["name"] == "G" else r for r in mi if r["name"] != "T"]
	he = _He(mi, [p for p in pi if p["name"] != "HD-205"])
	la("huỷ nháp", he.chay(tt.quet)["huy"], ["HD-100"])
	dung("lý do", "đã huỷ" in he.ly_do["HD-100"])
	la("dấu", he.pi("HD-100")["vgb_to_thay_the"], "Nhà cung cấp đã huỷ")


@ca("v1182 thay hai lần (100 bị 205 thay, 205 bị 310 thay) về cùng lượt: huỷ cả hai nháp cũ, giữ tờ cuối")
def _chuoi():
	mi, pi = _du_lieu()
	he = _He(mi + [_mi("T2", "310", "Thay thế", "KH C26THU - So 205")], pi + [_pi("HD-310", "T2")])
	la("huỷ cả hai", he.chay(tt.quet)["huy"], ["HD-100", "HD-205"])
	la("tờ cuối còn nguyên", he.pi("HD-310")["vgb_huy"], 0)
	la("mở tờ đầu vẫn đọc được tờ thay nó", he.chay(tt.thong_tin, "HD-100")["bi_thay"], "Thay bởi hoá đơn C26THU/205")


@ca("v1182 không chắc thì không đoán: hai tờ cùng số cùng ký hiệu, hoặc tờ thay thế không ghi thay số nào")
def _khong_doan():
	mi, pi = _du_lieu()
	he = _He(mi + [_mi("G2", "100")], pi)
	la("hai ứng viên", he.chay(tt.quet), {"huy": [], "bao": []})
	he = _He([dict(r, hd_goc="") for r in mi], pi)
	la("người bán khác cùng ký hiệu, cùng số", tt.chon_to_goc(mi[1], [mi[4]]), None)
	la("không ghi số gốc", he.chay(tt.quet), {"huy": [], "bao": []})
	he = _He([dict(r, trang_thai="Điều chỉnh") if r["name"] == "T" else r for r in mi], pi)
	la("tờ điều chỉnh không phải thay thế", he.chay(tt.quet), {"huy": [], "bao": []})


@ca("v1182 giới hạn theo mã: chỉ xử đúng các mã được truyền (ca trên site không đụng tờ thật)")
def _gioi_han():
	mi, pi = _du_lieu()
	he = _He([dict(r, trang_thai="Đã huỷ") if r["name"] == "X2" else r for r in mi], pi)
	la("mã khác", he.chay(tt.quet, ["X1"]), {"huy": [], "bao": []})
	la("không ghi gì", he.ghi, 0)


@ca("v1182 mọi đường kéo hoá đơn đều chạy bước xử tờ hết hiệu lực; nút Đồng bộ chạy TRƯỚC khi dựng chứng từ")
def _moi_duong_keo():
	for tep in ("minvoice_dong_bo.py", "minvoice_chung_tu.py"):
		ma = (GOC_MA / tep).read_text(encoding="utf-8")
		for ham in re.split(r"\n(?=def )", ma):
			ten = re.match(r"def (\w+)", ham)
			if ten and ten.group(1) != "_keo" and re.search(r"(?<!def )\b_keo\(", ham):
				dung("%s.%s" % (tep, ten.group(1)), "xu_hd_mua_thay_the()" in ham)
				if "_chay()" in ham:
					dung("xử trước khi dựng", ham.index("xu_hd_mua_thay_the()") < ham.index("_chay()"))


@ca("v1182 tờ đã huỷ nháp không còn bị cộng vào tiền nháp của hồ sơ thanh toán hay bày ra ở tiền cọc")
def _het_ro():
	for tep, moc in (("ho_so_tt.py", '"docstatus": 0'), ("coc_app.py", '"docstatus": 0')):
		ma = (GOC_MA / tep).read_text(encoding="utf-8")
		thay = 0
		for m in re.finditer(r'get_(?:all|list)\(\s*(?:"Purchase Invoice"|HD_MUA)', ma):
			doan = ma[m.start():m.start() + 500].split("limit_page_length")[0]
			if moc in doan:
				thay += 1
				dung("%s bỏ tờ huỷ nháp" % tep, '"vgb_huy": ["!=", 1]' in doan)
		dung("%s: có câu đọc hoá đơn mua nháp để kiểm" % tep, thay >= 1)


# ---------------------------------------------------------- chạy thật màn hình


@ca("v1182 chạy thật màn: tờ cũ nói hết hiệu lực và mở được tờ mới; tờ mới nói thay cho tờ nào")
def _man_hinh():
	from vagabond.khung.kiem_thu import thu_doi_chieu_252 as t252
	from vagabond.khung.kiem_thu.thu_hd_dieu_chinh_666 import _man
	hd = {"name": "HD-100", "supplier_name": "NCC THỬ", "posting_date": "2026-10-01", "grand_total": 1, "docstatus": 0,
		"update_stock": 0, "bill_no": "100", "vgb_huy": 1, "vgb_to_thay_the": "Thay bởi hoá đơn C26THU/205"}
	k = _man(t252._xem_mau(hd=hd, nhom="huy", goi_y=[], lam_duoc=0,
		thay_the={"bi_thay": "Thay bởi hoá đơn C26THU/205", "to": {"name": "HD-205", "docstatus": 0}}))["khung"]
	dung("nói hết hiệu lực, tờ nào thay", "hết hiệu lực: Thay bởi hoá đơn C26THU/205" in k)
	dung("nút mở tờ mới", 'data-dcmthay="HD-205"' in k and "Mở hoá đơn mới" in k)
	dung("nhãn", "🔁 Hết hiệu lực" in k)
	k = _man(t252._xem_mau(hd=dict(hd, name="HD-205", vgb_huy=0, vgb_to_thay_the=""),
		thay_the={"thay_cho": "C26THU/100", "to": {"name": "HD-100", "docstatus": 1}}))["khung"]
	dung("tờ mới nói thay cho tờ cũ", "thay cho hoá đơn C26THU/100" in k)
	dung("tờ cũ đã ghi sổ thì nhắc Kế toán", "Tờ cũ đã ghi sổ" in k)
	dung("tờ thường không có thẻ", "hết hiệu lực" not in _man(t252._xem_mau())["khung"])


@ca("v1182 thông tin cho màn: tờ cũ trỏ tờ mới, tờ mới trỏ tờ cũ, tờ thường không có gì")
def _thong_tin():
	he = _He(*_du_lieu())
	la("tờ mới", he.chay(tt.thong_tin, "HD-205")["thay_cho"], "C26THU/100")
	he.chay(tt.quet)
	moi = he.chay(tt.thong_tin, "HD-205")["to"]
	la("máy huỷ nháp tờ cũ rồi, từ tờ mới vẫn mở được tờ cũ", (moi["name"], moi["huy"]), ("HD-100", 1))
	r = he.chay(tt.thong_tin, "HD-100")
	la("tờ cũ", (r["bi_thay"], r["to"]["name"]), ("Thay bởi hoá đơn C26THU/205", "HD-205"))
	la("tờ thường", he.chay(tt.thong_tin, "HD-X1"), {})


@ca("v1182 mở màn tờ cũ chỉ đọc tờ Thay thế của đúng người bán đó, không đọc của nhà cung cấp khác (Codex #1193)")
def _doc_dung_nguoi_ban():
	mi, pi = _du_lieu()
	he = _He(mi + [_mi("T9", "905", "Thay thế", "KH C26THU - So 900 - Ngay 2026-10-01", mst="0300000009"),
		_mi("TN", "906", "Thay thế", "KH C26THU - So 901 - Ngay 2026-10-01", mst=MST + "-001")], pi)
	he.chay(tt.quet)
	doc, that = [], he.get_all

	def ghi(dt, filters=None, **k):
		ra = that(dt, filters=filters, **k)
		doc.extend(x["name"] for x in ra if dt == hdc.DT_HD)
		return ra
	he.fr.get_all = ghi
	la("vẫn trỏ đúng tờ mới", he.chay(tt.thong_tin, "HD-100").get("bi_thay"), "Thay bởi hoá đơn C26THU/205")
	la("không đọc tờ của người bán khác; chi nhánh cùng mã số thuế vẫn đọc", ("T9" in doc, "TN" in doc, "T" in doc), (False, True, True))
	he.bang[hdc.DT_HD]["G"]["mst_doi_tac"] = ""
	doc.clear()
	he.chay(tt.thong_tin, "HD-100")
	la("tờ không có mã số thuế thì không quét cả bảng", doc, [])


@ca("v1182 lượt quét có danh sách mã thì tờ gốc ngoài danh sách cũng không bị đổi (Codex #1193)")
def _gioi_han_to_goc():
	he = _He(*_du_lieu())
	truoc = deepcopy(he.bang)
	doc, that = [], he.get_all

	def ghi(dt, filters=None, **k):
		ra = that(dt, filters=filters, **k)
		doc.extend(x["name"] for x in ra if dt == hdc.DT_HD)
		return ra
	he.fr.get_all = ghi
	for ma, mong in ((["T"], {"T"}), ([], set())):
		doc.clear()
		la("quet(%s) không xử gì" % ma, he.chay(tt.quet, ma), {"huy": [], "bao": []})
		la("quet(%s) chỉ đọc trong danh sách" % ma, set(doc), mong)
		la("quet(%s) không ghi gì" % ma, (he.ghi, he.bang == truoc), (0, True))
	la("đưa cả hai thì xử như thường", he.chay(tt.quet, ["G", "T"]), {"huy": ["HD-100"], "bao": []})
	lan_dau, lan_ghi = deepcopy(he.bang), he.ghi
	la("chạy lại không làm gì thêm", he.chay(tt.quet, ["G", "T"]), {"huy": [], "bao": []})
	la("chạy lại không ghi thêm", (he.ghi, he.bang == lan_dau, he.tin), (lan_ghi, True, []))
