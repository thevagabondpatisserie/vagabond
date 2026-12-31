# -*- coding: utf-8 -*-
"""Nhắc người phụ trách duyệt đơn nhân sự trong 24 giờ.

Anh Việt 29/12/2026: bổ sung công, xác nhận lượt chấm, xin nghỉ, mọi loại đơn "là phải báo cho trưởng bộ phận, nhắc
trưởng bộ phận duyệt những đơn này trong vòng 24 tiếng kể từ lúc được lập đơn, hoặc là duyệt hoặc là không duyệt. Nhắc
liên tục cho đến khi nào duyệt thì thôi", để bảng công cuối tháng sạch, không phải sửa.

- Có đơn là báo ngay cho người phụ trách bộ phận. Chưa duyệt thì nhắc lại, quá 24 giờ thì nhắc dày hơn. Đêm không rung.
- Một người có nhiều đơn thì nhận MỘT tin tổng, không phải mỗi đơn một tin.
- Ai chưa bật thông báo mà đã nối Zalo thì nhận Zalo riêng, nhiều nhất hai tin một ngày.
- Trong app: hộp nhắc hiện mỗi lần vào app (88-duyet-ns.js), duyệt ngay trên hộp. Chỉ nhắc, không khoá app.
- 08:30 giám đốc nhận một tin tổng số đơn đã quá 24 giờ theo bộ phận.

Quyền duyệt không đổi: vẫn ở yeu_cau_ns.xu_ly. Tệp này chỉ chọn NGƯỜI NHẮC. Phần THUẦN ở trên.
"""

import datetime

import frappe

from vagabond import cham_cong as cc
from vagabond import yeu_cau_ns as yc

HAN_GIO = 24
GIAN, GIAN_TRE = 180, 60          # phút giữa hai lần nhắc: còn hạn, đã quá hạn
GIO_TU, GIO_TOI = 7, 21           # chỉ rung trong khoảng giờ này
GIU_PHUT = 180                    # máy tắt mạng thì giữ tin chừng này phút; lâu hơn đã có tin nhắc sau
DANG_DUYET = (yc.CHO_DUYET, yc.CHO_CAP_2)
COT = ["name", "loai", "nhan_vien", "ho_ten", "bo_phan", "diem", "ngay", "trang_thai", "nguoi_gui", "creation", "nhac_luc", "nhac_so", "nhac_hong", "thong_tin"]


# ------------------------------------------------------------------ THUẦN

def han_cua(r):
	"""THUẦN: hạn duyệt, tính từ lúc lập đơn."""
	return cc.luc(r.get("creation")) + datetime.timedelta(hours=HAN_GIO)


def chu_han(r, bg):
	"""THUẦN: {"tre", "chu", "mau"} cho chip hạn trên thẻ. MỘT chỗ tính cho màn, hộp nhắc và thông báo."""
	phut = int((han_cua(r) - bg).total_seconds() // 60)
	if phut > 0:
		return {"tre": 0, "chu": "Còn %d giờ" % (phut // 60) if phut >= 60 else "Còn dưới 1 giờ", "mau": "y"}
	gio = -phut // 60
	return {"tre": 1, "chu": "Quá hạn" + (" %d ngày" % (gio // 24) if gio >= 48 else " %d giờ" % gio if gio else ""), "mau": "r"}


def nguoi_nhan(cd, r, giam_doc, ke_toan, con_dung):
	"""THUẦN: ai phải được nhắc cho đơn này. Người phụ trách bộ phận; chưa có thì phụ trách điểm làm, rồi người được gán
	Duyệt đúng bộ phận ở Quyền nhân sự; không còn ai thì giám đốc. Cấp 2 là Kế toán, giám đốc; tăng ca cấp 2 và tăng ca
	không có người phụ trách là Kế toán (v957). Bỏ người gửi (không ai tự duyệt) và tài khoản đã khoá."""
	def con(ds):
		return {u for u in ds if u and u != r.get("nguoi_gui") and u in con_dung}

	tc = r.get("loai") == "tang_ca"
	cuoi = [ke_toan] if tc else [giam_doc, ke_toan]
	if r.get("trang_thai") == yc.CHO_CAP_2:
		return con(ke_toan if tc else set(giam_doc) | set(ke_toan))
	bac = [((cd.get("bo_phan") or {}).get(r.get("bo_phan")) or {}).get("phu_trach") or [],
		[d.get("phu_trach") for d in cd.get("diem") or [] if r.get("diem") and d.get("ma") == r.get("diem")],
		[u for u in cd.get("quyen") or {} for pv in [cc.pham_vi_quyen(cd["quyen"], u, "duyet")]
			if isinstance(pv, set) and r.get("bo_phan") in pv]] + cuoi
	return next((x for x in map(con, bac) if x), set())


def trong_gio(bg):
	"""THUẦN: giờ này được rung điện thoại."""
	return GIO_TU <= bg.hour < GIO_TOI


def toi_nhac(r, bg):
	"""THUẦN: đơn đã tới lượt nhắc chưa. Chưa nhắc lần nào, vừa quá hạn từ sau lần nhắc trước, hoặc đủ giãn cách."""
	truoc = cc.luc(r.get("nhac_luc"))
	if not truoc:
		return True
	han = han_cua(r)
	if truoc < han <= bg:
		return True
	return bg - truoc >= datetime.timedelta(minutes=GIAN_TRE if bg >= han else GIAN)


def hong_cua(r):
	"""THUẦN: tập người lượt trước gửi hỏng, lượt sau phải thử lại dù đơn chưa tới giờ nhắc."""
	return {x for x in str(r.get("nhac_hong") or "").split("\n") if x}


def gom(ds, nhan, bg):
	"""THUẦN: ({người: các đơn ghi trong tin}, {đơn tính là vừa nhắc}). Ai có MỘT đơn tới lượt thì tin ghi hết đơn của
	người đó. Đơn chỉ tính là vừa nhắc khi MỌI người phải nhận đều có tin lượt này: người khác chưa được báo thì nhịp của
	họ giữ nguyên. Ai lượt trước gửi hỏng thì thử lại RIÊNG người đó, đồng nghiệp đã nhận không bị rung theo (Codex #1215)."""
	nguoi = {u for r in ds for u in (nhan[r["name"]] if toi_nhac(r, bg) else nhan[r["name"]] & hong_cua(r))}
	return {u: [r for r in ds if u in nhan[r["name"]]] for u in sorted(nguoi)}, \
		{r["name"] for r in ds if nhan[r["name"]] and nhan[r["name"]] <= nguoi}


def soan(ds, bg):
	"""THUẦN: (tiêu đề, thân, đơn cần mở). Đơn mới thì tên người đứng đầu; nhắc lại nhiều đơn thì số đơn đứng đầu. Không
	ghi lý do xin nghỉ: tin hiện trên màn hình khoá."""
	from vagabond.bao_cham_cong import ten_gon

	ds = sorted(ds, key=lambda r: cc.luc(r["creation"]))
	moi = [r for r in ds if not r.get("nhac_luc")]
	tre = sum(chu_han(r, bg)["tre"] for r in ds)
	if len(ds) == 1 or len(moi) == 1:
		r = moi[0] if len(moi) == 1 else ds[0]
		x = chu_han(r, bg)
		dong = ["%s · %s" % (cc.TEN_YC.get(r["loai"], "Đơn nhân sự"), cc.ten_ngay(r["ngay"])),
			"%s, bấm để duyệt hoặc từ chối" % x["chu"]]
		if len(ds) > 1:
			dong.append("Còn %d đơn khác chờ bạn duyệt%s" % (len(ds) - 1, ", %d đơn quá 24 giờ" % (tre - x["tre"]) if tre > x["tre"] else ""))
		return ten_gon(r["ho_ten"]), "\n".join(dong), r["name"]
	ten = []
	for r in ds:
		t = ten_gon(r["ho_ten"])
		if t not in ten:
			ten.append(t)
	dong = ["%d đơn đã quá 24 giờ" % tre if tre else "Duyệt hoặc từ chối trong 24 giờ kể từ lúc gửi",
		", ".join(ten[:4]) + (" và %d người nữa" % (len(ten) - 4) if len(ten) > 4 else "")]
	return "%d đơn chờ duyệt" % len(ds), "\n".join(dong), ds[0]["name"]


def soan_tong(tre):
	"""THUẦN: tin 08:30 cho giám đốc. tre: [(tên bộ phận, số đơn quá hạn)]."""
	tre = sorted(tre, key=lambda x: (-x[1], x[0]))
	return "%d đơn quá 24 giờ" % sum(x[1] for x in tre), "Đơn nhân sự chưa ai duyệt:\n" + "\n".join("%s: %d đơn" % x for x in tre[:8])


# ------------------------------------------------------------- phần chạm Frappe

def _bo_nguoi():
	from vagabond.bao_cham_cong import _giam_doc
	from vagabond.giao_viec import _nguoi_theo_vai

	return _giam_doc(), set(_nguoi_theo_vai(yc.VAI_KE_TOAN))


def _dang_cho(chi_ma=None, khoa=False):
	loc = "trang_thai in %(tt)s"
	if chi_ma is not None:
		loc += " and name in %(ma)s"
	return frappe.db.sql("select %s from `tab%s` where %s order by name%s" % (", ".join(COT), yc.DT, loc, " for update" if khoa else ""),
		{"tt": DANG_DUYET, "ma": tuple(chi_ma or [""])}, as_dict=True)


def _nhan_cua(ds):
	"""{mã đơn: tập người phải nhắc}."""
	cd = cc._cd()
	gd, kt = _bo_nguoi()
	nghi = {u for v in (cd.get("bo_phan") or {}).values() for u in v.get("phu_trach") or []} | \
		{d.get("phu_trach") for d in cd.get("diem") or [] if d.get("phu_trach")} | set(cd.get("quyen") or {}) | gd | kt
	con = set(frappe.get_all("User", filters={"name": ["in", list(nghi) or [""]], "enabled": 1}, pluck="name", limit_page_length=0))
	return {r.name: nguoi_nhan(cd, r, gd, kt, con) for r in ds}


def phan_cua(nguoi, vai, ds=None):
	"""Tập mã các đơn thuộc phần CHÍNH người này phải duyệt. MỘT nguồn cho màn duyệt, số đếm, Việc cần làm và hộp nhắc:
	Kế toán duyệt thay được mọi bộ phận nhưng đơn đã có người phụ trách thì không phải phần của Kế toán (anh Việt 30/12/2026)."""
	ds = _dang_cho() if ds is None else ds
	nhan = _nhan_cua(ds)
	return {r.name for r in ds if nguoi in nhan[r.name] and not yc._khong_nhac_gd(r, vai, nguoi)}


def xep(ma):
	"""Đơn vừa tới lượt người duyệt: chờ đơn lưu xong rồi báo ngay ở hàng đợi nền. Không bao giờ ném lỗi vào lượt gửi đơn;
	hỏng thì nhịp 10 phút báo bù."""
	if frappe.flags.get("vagabond_kiem_that"):
		return

	def chay():
		try:
			frappe.enqueue("vagabond.nhac_duyet_ns.quet", queue="short")
		except Exception:
			frappe.log_error("Chưa xếp được tin báo đơn %s, nhịp 10 phút sẽ báo bù." % ma, "nhac_duyet_ns: xep")
	frappe.db.after_commit.add(chay)


def quet(chi_ma=None, bay_gio=None):
	"""Việc nền: ngay sau khi có đơn, và mỗi 10 phút. Đánh dấu SAU khoá dòng rồi mới gửi, nên hai lượt chạy cùng lúc không
	báo hai lần. Ai có điện thoại, Zalo mà gửi hỏng thì ghi tên vào nhac_hong để lượt sau thử lại riêng người đó. chi_ma: ca bench truyền đúng đơn
	của ca. Trả số người đã nhận tin."""
	bg = cc.luc(bay_gio) or cc._bay_gio()
	if not trong_gio(bg):
		return 0
	from vagabond import doi_may
	# v1234: đơn Thiết bị mới còn chờ điện thoại cũ xác nhận thì chưa rung người duyệt.
	ds = [r for r in _dang_cho(chi_ma) if not doi_may.dang_cho(r, bg)]
	if not any(toi_nhac(r, bg) or hong_cua(r) for r in ds):
		return 0
	# Đọc lại SAU khoá: đơn vừa duyệt, hoặc lượt chạy khác vừa nhắc thì thôi.
	ds = _dang_cho([r.name for r in ds], khoa=True)
	nhan = _nhan_cua(ds)
	theo, vua = gom(ds, nhan, bg)
	tin = {u: soan(theo[u], bg) for u in theo}
	for r in ds:
		if r.name in vua:
			_ghi(r.name, nhac_luc=bg, nhac_so=int(r.nhac_so or 0) + 1)
		con = (hong_cua(r) & nhan[r.name]) - set(theo)     # vừa thử lại, hoặc không còn phải duyệt đơn này thì bỏ tên
		if con != hong_cua(r):
			_ghi(r.name, nhac_hong="\n".join(sorted(con)))
	if not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.commit()     # nhả khoá dòng trước khi gọi ra ngoài: gửi chậm không được làm người đang bấm Duyệt phải chờ
	kq = {u: _gui(u, tin[u], bg) for u in theo}
	hong = {u for u, x in kq.items() if x == "loi"}
	if hong:
		# Khoá đọc lại: trong lúc gửi, đơn có thể đã duyệt xong hoặc sang tay người duyệt khác.
		cu = {r.name: r.trang_thai for r in ds if nhan[r.name] & hong}
		for r in _dang_cho(list(cu), khoa=True):
			if r.trang_thai != cu[r.name]:
				continue
			_ghi(r.name, nhac_hong="\n".join(sorted(hong_cua(r) | (nhan[r.name] & hong))))
	return sum(1 for x in kq.values() if x == "duoc")


def _ghi(ma, **cot):
	"""Ghi dấu nhắc, không đổi mốc sửa của đơn: người đang mở đơn không bị báo đơn vừa đổi."""
	frappe.db.set_value(yc.DT, ma, cot, update_modified=False)


def _gui(u, tin, bg):
	"""Trả "duoc", "loi" (có kênh mà gửi hỏng) hoặc "khong_kenh"."""
	from vagabond import thong_bao

	tieu_de, than, ma = tin
	duong = "/duyet-nhan-su?don=%s" % ma
	try:
		if (thong_bao.gui(u, tieu_de, than, duong, "duyetns", giu_phut=GIU_PHUT) or {}).get("gui"):
			return "duoc"
		co_may = frappe.db.exists(thong_bao.DT_DK, {"nguoi": u, "con_dung": 1})
		z = _zalo(u, tieu_de, than, duong, bg)
		return "loi" if co_may and z == "khong_kenh" else z
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhac_duyet_ns: gui")
		return "loi"


def _zalo(u, tieu_de, than, duong, bg):
	"""Kênh dự phòng cho người chưa bật thông báo. Sáng một tin, chiều một tin: bot Zalo có hạn mức. Trả như _gui. Chỉ
	"duoc" khi tin CÓ THẬT trong sổ (vừa ghi, hoặc buổi này đã ghi): kenh_zalo.bao nuốt lỗi ghi và trả rỗng (Codex #1215)."""
	from frappe.utils import get_url
	from vagabond import kenh_zalo, zalo_rieng

	z = zalo_rieng._ban_ghi(u)
	if not z or not z.bat or not z.chat_id or not kenh_zalo._bat():
		return "khong_kenh"
	khoa = "ns-duyet:%s:%s:%s" % (u, bg.date(), "sang" if bg.hour < 14 else "chieu")
	ten = kenh_zalo.bao("viec", "tuyen_dung", "Đơn nhân sự chờ duyệt: %s" % tieu_de, than.split("\n"), link=get_url("/bep" + duong),
		khoa=khoa, ma_tin="ns_don_cho_duyet", nguoi_giu=[[u]], chi_chat=z.chat_id, chuong_giu=0, vao_nhom=0)
	return "duoc" if ten or frappe.db.exists("Vagabond Tin Kenh", kenh_zalo.khoa_tin(khoa, z.chat_id)) else "loi"


def bao_giam_doc(chi_ma=None, bay_gio=None):
	"""08:30 mỗi ngày: đơn quá hạn theo bộ phận. Không có đơn quá hạn thì không gửi."""
	from vagabond import thong_bao
	from vagabond.onboard import _ten_bp

	bg = cc.luc(bay_gio) or cc._bay_gio()
	dem = {}
	for r in _dang_cho(chi_ma):
		if chu_han(r, bg)["tre"]:
			dem[r.bo_phan or ""] = dem.get(r.bo_phan or "", 0) + 1
	if not dem:
		return 0
	td, than = soan_tong([(_ten_bp(b) if b else "Chưa có bộ phận", n) for b, n in dem.items()])
	return sum(1 for u in sorted(_bo_nguoi()[0]) if (thong_bao.gui(u, td, than, "/duyet-nhan-su", "duyetns-tong", giu_phut=GIU_PHUT) or {}).get("gui"))


@frappe.whitelist()
def cua_toi(chi_ma=None):
	"""Hộp nhắc trong app: các đơn CHÍNH người đang đăng nhập phải duyệt, đơn gấp nhất trước. nhan = 0: không phụ trách
	duyệt đơn nào thì app thôi hỏi. Thẻ lấy từ yeu_cau_ns.lam_ds_duyet nên cùng quyền, cùng bằng chứng với màn duyệt."""
	if not cc.la_quan_ly(chuc="duyet"):
		return {"nhan": 0, "dong": []}
	if not frappe.flags.get("vagabond_kiem_that"):
		chi_ma = None
	cua = phan_cua(frappe.session.user, cc._vai(), _dang_cho(chi_ma))
	dong = [x for x in yc.lam_ds_duyet(chi_ma=cua)["dong"] if x["duyet"]] if cua else []
	return {"nhan": 1, "dong": dong}
