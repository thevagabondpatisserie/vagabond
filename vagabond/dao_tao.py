"""Pâtisserie University (v896, anh Việt chốt 17/12/2026): chương trình học chung cho mọi nhân viên.

Ba bộ Dễ, Vừa, Khó (ứng với ba bậc Học việc, Vững nghề, Kèm người mới). Mỗi ca 3 câu trắc nghiệm,
trả lời xong hiện ngay đáp án và lời giải. Chuỗi ngày không phạt, không bảng xếp hạng.
CHƯA có bài thi lên bậc và CHƯA có thưởng: kho câu hỏi do anh Việt duyệt và nhập sau (Desk, Data Import).
Chỉ câu trạng thái "Dùng" mới ra đề. Mọi thao tác của nhân viên đi qua tệp này."""
import hashlib
import random

import frappe

DT_CAU = "Vagabond Cau Hoi Dao Tao"
DT_LUOT = "Vagabond Dao Tao Luot"
# Cùng mã với PU_* trong bep/96-dao-tao.js (ca thu_dao_tao_896 chốt hai nơi khớp).
BO = {"de": "Dễ", "vua": "Vừa", "kho": "Khó"}
BAC = {"de": "Học việc", "vua": "Vững nghề", "kho": "Kèm người mới"}
CHU_DE = {"thuong_hieu": "Thương hiệu", "cong_thuc": "Công thức", "bao_quan": "Bảo quản", "chao_khach": "Chào khách",
	"nghi_le": "Nghi lễ", "tieng_anh": "Tiếng Anh Pastry", "chung": "Kiến thức chung"}
TRANG_THAI = ("cho_duyet", "dung", "bo")
DAP_AN = ("a", "b", "c", "d")
SO_CAU = 3          # mỗi ca 3 câu
NGHI_DUNG = 14      # câu đã trả lời đúng thì 14 ngày sau mới hỏi lại
CHO_PHEP_NGHI = 2   # chuỗi giữ khi cách nhau tối đa 2 ngày (ngày nghỉ không bị tính là đứt chuỗi)
DAI_CAU = 300
DAI_CHON = 140
DAI_GIAI = 400


# ---------- phép thuần ----------

def kiem_cau(d):
	"""THUẦN: kiểm một câu hỏi (mọi đường ghi: Desk, Data Import). Trả câu lỗi hoặc None."""
	def s(k):
		return " ".join(str(d.get(k) or "").split())
	cau = s("cau_hoi")
	if not cau:
		return "Câu hỏi đang trống."
	if len(cau) > DAI_CAU:
		return "Câu hỏi dài quá %d chữ cái, viết ngắn lại." % DAI_CAU
	if d.get("do_kho") not in BO:
		return "Độ khó phải là de, vua hoặc kho."
	if d.get("chu_de") not in CHU_DE:
		return "Chủ đề không có trong danh sách: " + ", ".join(CHU_DE) + "."
	if d.get("trang_thai", "cho_duyet") not in TRANG_THAI:
		return "Trạng thái phải là cho_duyet, dung hoặc bo."
	chon = {k: s("lua_chon_" + k) for k in DAP_AN}
	co = [v for v in chon.values() if v]
	if len(co) < 2:
		return "Cần ít nhất hai lựa chọn."
	if len(set(x.lower() for x in co)) < len(co):
		return "Có hai lựa chọn giống nhau."
	if any(len(v) > DAI_CHON for v in co):
		return "Có lựa chọn dài quá %d chữ cái." % DAI_CHON
	if not chon.get("a") or not chon.get("b"):
		return "Điền lựa chọn A và B trước, rồi mới tới C và D."
	if (chon.get("d") and not chon.get("c")):
		return "Điền lựa chọn C trước khi điền D."
	da = str(d.get("dap_an") or "").strip().lower()
	if da not in DAP_AN or not chon.get(da):
		return "Đáp án đúng phải là một lựa chọn đã điền (a, b, c hoặc d)."
	if len(s("giai_thich")) > DAI_GIAI:
		return "Lời giải dài quá %d chữ cái." % DAI_GIAI
	return None


def chuoi(ngay_hoc, hom_nay, cho_phep=CHO_PHEP_NGHI):
	"""THUẦN: số ca liên tục. ngay_hoc là các ngày đã xong đủ lượt. Chuỗi còn khi ngày học gần nhất
	cách hôm nay không quá cho_phep ngày, và hai ngày học kề nhau cách không quá cho_phep ngày.
	Bỏ lỡ lâu thì về 0, không phạt gì thêm."""
	ds = sorted({d for d in ngay_hoc if d and d <= hom_nay}, reverse=True)
	if not ds or (hom_nay - ds[0]).days > cho_phep:
		return 0
	n = 1
	for i in range(1, len(ds)):
		if (ds[i - 1] - ds[i]).days > cho_phep:
			break
		n += 1
	return n


def _de_goc(ung_vien, lich_su, hom_nay, ma_nguoi, n):
	"""THUẦN: đề gốc của ngày, KHÔNG phụ thuộc câu đã trả lời hôm nay. Mỗi câu nhận số ngẫu nhiên cố định
	theo (người, ngày, mã câu) nên loại câu nào cũng không làm các câu còn lại đổi chỗ."""
	bac = []
	for u in sorted(ung_vien, key=lambda x: x["ma"]):
		r = random.Random(hashlib.md5(("%s|%s|%s" % (ma_nguoi, hom_nay.isoformat(), u["ma"])).encode()).hexdigest()).random()
		h = lich_su.get(u["ma"])
		if h is None:
			hang = 1
		elif not h["dung"]:
			hang = 0
		elif (hom_nay - h["ngay"]).days > NGHI_DUNG:
			hang = 2
		else:
			continue
		bac.append((hang, r, u))
	bac.sort(key=lambda x: (x[0], x[1]))
	chon, thay = [], set()
	for _h, _r, u in bac:
		if len(chon) >= n:
			break
		if u["chu_de"] not in thay:
			chon.append(u["ma"])
			thay.add(u["chu_de"])
	for _h, _r, u in bac:
		if len(chon) >= n:
			break
		if u["ma"] not in chon:
			chon.append(u["ma"])
	return chon


def rut_cau(ung_vien, lich_su, hom_nay, ma_nguoi, da_hom_nay=(), n=SO_CAU):
	"""THUẦN: chọn câu cho hôm nay. ung_vien: [{ma, chu_de}] của bộ đang học (đã Dùng).
	lich_su: {ma: {"ngay": ngày gần nhất TRƯỚC hôm nay, "dung": bool}}. da_hom_nay: câu đã trả lời hôm nay.
	Đề gốc tính một lần từ lịch sử trước hôm nay nên trả lời tuần tự không làm đề đổi (Codex #858); chỉ khi câu
	đã trả lời không còn nằm trong đề gốc (kho đổi giữa ngày) thì nó thay chỗ câu chưa trả lời cuối đề.
	Thứ tự: câu từng sai, câu chưa gặp, câu đúng đã quá NGHI_DUNG ngày. Trộn chủ đề: mỗi chủ đề một câu trước."""
	da = list(dict.fromkeys(da_hom_nay))[:n]
	de = _de_goc(ung_vien, lich_su, hom_nay, ma_nguoi, n)
	for m in da:
		if m in de:
			continue
		chua = [x for x in de if x not in da]
		if chua:
			de.remove(chua[-1])
		de.append(m)
	return de[:n]


def ngay_xong(luot):
	"""THUẦN: các ngày đã học xong đủ lượt. luot: [{ngay, so_cau_de}]; so_cau_de là số câu được giao lúc trả lời
	(ghi trên từng lượt) nên kho đổi về sau không làm mất ngày đã xong. Dòng cũ không có số thì tính theo SO_CAU."""
	dem, muc = {}, {}
	for r in luot:
		d = r["ngay"]
		dem[d] = dem.get(d, 0) + 1
		t = int(r.get("so_cau_de") or 0) or SO_CAU
		muc[d] = min(muc.get(d, t), t)
	return [d for d, n in dem.items() if n >= muc[d]]


def bo_hien_tai(_hs=None):
	"""Bộ đang học. Bậc chỉ lên sau bài thi (chưa làm, PR sau), nên hiện tại ai cũng học bộ Dễ."""
	return "de"


# ---------- phần chạm hệ ----------

def _toi():
	from vagabond import cham_cong as cc
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân sự nên chưa vào được Pâtisserie University. Báo Kế toán.")
	return hs


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _lich_su(nv, truoc):
	"""Câu đã trả lời TRƯỚC ngày `truoc` của nhân viên: lần gần nhất và đúng hay sai."""
	ls = {}
	for r in frappe.get_all(DT_LUOT, filters={"nhan_vien": nv, "ngay": ["<", truoc]},
			fields=["cau_hoi", "ngay", "dung"], order_by="ngay asc, luc asc", limit_page_length=0):
		ls[r.cau_hoi] = {"ngay": r.ngay, "dung": bool(r.dung)}
	return ls


def _de_hom_nay(hs, hom_nay, cau_loc=None):
	"""Danh sách mã câu của hôm nay (đã trả lời hôm nay luôn ở trong đề). cau_loc: ca bench truyền để giới hạn kho."""
	bo = bo_hien_tai(hs)
	loc = {"trang_thai": "dung", "do_kho": bo}
	if cau_loc is not None:
		loc["name"] = ["in", list(cau_loc) or [""]]
	uv = [{"ma": r.name, "chu_de": r.chu_de} for r in frappe.get_all(DT_CAU, filters=loc, fields=["name", "chu_de"],
		order_by="name asc", limit_page_length=0)]
	da = [r.cau_hoi for r in frappe.get_all(DT_LUOT, filters={"nhan_vien": hs.nhan_vien, "ngay": hom_nay},
		fields=["cau_hoi"], order_by="luc asc", limit_page_length=0)]
	return rut_cau(uv, _lich_su(hs.nhan_vien, hom_nay), hom_nay, hs.nhan_vien, da)


def _dong_cau(ma, tra):
	c = frappe.db.get_value(DT_CAU, ma, ["name", "cau_hoi", "chu_de", "do_kho", "lua_chon_a", "lua_chon_b", "lua_chon_c",
		"lua_chon_d", "dap_an", "giai_thich"], as_dict=True)
	if not c:
		return None
	r = {"ma": c.name, "cau_hoi": c.cau_hoi, "chu_de": c.chu_de, "chu_de_ten": CHU_DE.get(c.chu_de, ""), "do_kho": c.do_kho,
		"lua_chon": [{"k": k, "chu": c.get("lua_chon_" + k)} for k in DAP_AN if c.get("lua_chon_" + k)], "da_tra_loi": 0}
	if tra:  # đáp án và lời giải chỉ gửi sau khi người học đã trả lời câu đó
		r.update(da_tra_loi=1, chon=tra.chon, dung=int(tra.dung or 0), dap_an=c.dap_an, giai_thich=c.giai_thich or "")
	return r


@frappe.whitelist()
def luot_hom_nay():
	"""Đề hôm nay của chính mình. Chưa trả lời thì không gửi đáp án."""
	hs = _toi()
	hn = _bay_gio().date()
	de = _de_hom_nay(hs, hn)
	tra = {r.cau_hoi: r for r in frappe.get_all(DT_LUOT, filters={"nhan_vien": hs.nhan_vien, "ngay": hn},
		fields=["cau_hoi", "chon", "dung"], limit_page_length=0)}
	ds = [x for x in (_dong_cau(m, tra.get(m)) for m in de) if x]
	return {"cau": ds, "xong": 1 if ds and all(x["da_tra_loi"] for x in ds) else 0}


@frappe.whitelist(methods=["POST"])
def tra_loi(cau_hoi=None, chon=None):
	"""Ghi một câu trả lời. Khoá theo người học: hai lần bấm chỉ ghi một lượt (sổ mẫu lỗi loại 1, 4)."""
	hs = _toi()
	k = "vgb_dt_" + hashlib.md5(hs.nhan_vien.encode()).hexdigest()[:16]
	if not frappe.db.sql("select get_lock(%s, 10)", (k,))[0][0]:
		frappe.throw("Đang ghi câu trước. Đợi vài giây rồi bấm lại.")
	try:
		return _tra_loi(hs, cau_hoi, chon)
	finally:
		frappe.db.sql("select release_lock(%s)", (k,))


def _tra_loi(hs, cau_hoi, chon, bay_gio=None, cau_loc=None):
	bg = bay_gio or _bay_gio()
	hn = bg.date()
	chon = str(chon or "").strip().lower()
	if chon not in DAP_AN:
		frappe.throw("Chọn một đáp án.")
	khoa = "%s:%s:%s" % (hs.nhan_vien, hn.isoformat(), cau_hoi)
	cu = frappe.db.get_value(DT_LUOT, {"khoa": khoa}, ["chon", "dung"], as_dict=True)
	c = frappe.db.get_value(DT_CAU, cau_hoi, ["dap_an", "giai_thich", "trang_thai", "do_kho", "chu_de"], as_dict=True)
	if not c or c.trang_thai != "dung":
		frappe.throw("Câu này không còn trong đề. Mở lại lượt hôm nay.")
	if cu:  # bấm lại: giữ kết quả lần đầu, không đổi
		return {"dung": int(cu.dung or 0), "chon": cu.chon, "dap_an": c.dap_an, "giai_thich": c.giai_thich or "", "lap": 1}
	de = _de_hom_nay(hs, hn, cau_loc)
	if cau_hoi not in de:
		frappe.throw("Câu này không nằm trong lượt hôm nay của bạn.")
	if len(frappe.get_all(DT_LUOT, filters={"nhan_vien": hs.nhan_vien, "ngay": hn}, limit_page_length=SO_CAU + 1)) >= SO_CAU:
		frappe.throw("Hôm nay bạn đã xong %d câu. Mai học tiếp nhé." % SO_CAU)
	dung = 1 if chon == c.dap_an else 0
	so_de = len(de)
	d = frappe.get_doc({"doctype": DT_LUOT, "nhan_vien": hs.nhan_vien, "ngay": hn, "cau_hoi": cau_hoi, "do_kho": c.do_kho,
		"chu_de": c.chu_de, "chon": chon, "dung": dung, "luc": bg, "khoa": khoa, "so_cau_de": so_de})
	d.flags.vgb_dt = True
	d.insert(ignore_permissions=True)
	return {"dung": dung, "chon": chon, "dap_an": c.dap_an, "giai_thich": c.giai_thich or ""}


@frappe.whitelist()
def tong_quan():
	"""Màn chính: chuỗi, tiến độ hôm nay, mỗi bộ đã đúng bao nhiêu câu khác nhau trên tổng câu Dùng."""
	hs = _toi()
	bg = _bay_gio()
	hn = bg.date()
	bo = bo_hien_tai(hs)
	tong = {r.do_kho: r.so for r in frappe.db.sql(
		"select do_kho, count(*) so from `tab%s` where trang_thai='dung' group by do_kho" % DT_CAU, as_dict=True)}
	luot = frappe.get_all(DT_LUOT, filters={"nhan_vien": hs.nhan_vien}, fields=["cau_hoi", "ngay", "dung", "do_kho", "so_cau_de"],
		limit_page_length=0)
	dung_bo, da_hn = {}, 0
	for r in luot:
		if r.ngay == hn:
			da_hn += 1
		if r.dung:
			dung_bo.setdefault(r.do_kho, set()).add(r.cau_hoi)
	de = _de_hom_nay(hs, hn)
	return {"chuoi": chuoi(ngay_xong([{"ngay": r.ngay, "so_cau_de": r.so_cau_de} for r in luot]), hn), "bo_hien_tai": bo,
		"co_cau_hoi": 1 if tong.get(bo, 0) else 0, "hom_nay": {"da": da_hn, "tong": max(len(de), da_hn)},
		"bo": {k: {"ten": BO[k], "bac": BAC[k], "dung": len(dung_bo.get(k, ())), "tong": int(tong.get(k, 0))} for k in BO}}
