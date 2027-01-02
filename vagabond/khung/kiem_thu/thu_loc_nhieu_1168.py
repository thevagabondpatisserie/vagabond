"""v1168: bộ lọc kiểu Pancake cho mọi màn (anh Việt chọn "Cả hai đợt" và nhắc "mọi màn" 28/12/2026).

Chọn nhiều, loại trừ, dấu X từng bộ lọc, lưu và áp bộ lọc chạy mã thật trên cây DOM giả (hanh_vi/loc_nhieu_1168.js).
Phần máy chủ (quyền, bảng thật, SQL) ở kiem_that/thu_loc_nhieu_1168.py. Thao tác trên Chromium:
cong_cu/ui_b/kich_ban_1168_loc_nhieu.cjs. Dữ liệu giả.
"""

import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem

from vagabond import bo_loc_luu as b
from vagabond import bo_loc_thuan as bt
from vagabond import hop_thu_thuan as t
from vagabond import so_don_thuan as sd

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")
_NHO = {}


def _chay():
	if not _NHO:
		r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "loc_nhieu_1168.js")], capture_output=True, text=True, timeout=60)
		if r.returncode:
			raise AssertionError(r.stderr[-800:])
		_NHO.update(json.loads(r.stdout))
	return _NHO


@ca("v1168 bộ lọc: màn và máy chủ hiểu chuỗi chọn nhiều, loại trừ giống nhau")
def _hai_dau():
	k = _chay()["thuan"]
	la("màn", k["khop"], [True, True, True, False, False, True, True, True, False])
	la("máy chủ", [b.khop_loc("", "a"), b.khop_loc("a", "a"), b.khop_loc("a|b", "b"), b.khop_loc("a|b", "c"), b.khop_loc("!a|b", "b"),
		b.khop_loc("!a|b", "c"), b.khop_loc("!a", None)], [True, True, True, False, False, True, True])
	la("chữ trên chip", k["chu"], ["a", "Trừ a, b", "mot muc rat dai và 2 mục"])
	la("tên mục bỏ số đếm, giữ số nằm trong tên", k["ten"], ["5 sao", "Còn nháp", "Đã đếm", "Kho 2", "Chờ duyệt"])
	la("chữ trong tệp xuất", b.chu_loc("!x|y", {"x": "Đã giao"}), "Trừ Đã giao, y")
	la("ghép", k["ghep"], ["", "!a|b", "a"])
	la("locTim bỏ giá trị lạ, không còn gì thì về Tất cả", k["tim"], ["cho", "", "Trừ Chờ, Đã giao", "Đang giao"])
	la("máy chủ bỏ giá trị lạ", [b.tri_sach("!a|la", ("a",)), b.tri_sach("la", ("a",)), b.tri_sach("a|b", ("a", "b"))], ["!a", "", "a|b"])


@ca("v1168 bộ lọc: hàng chip màn tự vẽ có bảng Chọn nhiều, loại trừ; đưa giá trị qua đúng bộ nghe của màn")
def _bang():
	k = _chay()
	la("chưa lọc: có chip Đã lưu, chưa chip nào đậm", [k["dau"]["gon"], k["dau"]["luu"], k["dau"]["nhieu"]], [[], "Đã lưu", 2])
	la("bảng có đủ mục, có Chọn tất cả", k["bang"], {"muc": ["Chờ1", "Đang giao1", "Đã giao2", "Đã huỷ1"], "tc": "Chọn tất cả"})
	la("nút nói rõ sắp loại trừ", k["nut"], "Loại trừ 2 mục")
	la("loại trừ hai trạng thái", [k["tru"]["tt"], k["tru"]["ra"], k["tru"]["gon"], k["tru"]["bang"]], ["!xong|huy", 2, ["Trừ Đã giao, Đã huỷ"], False])
	la("chip mượn để đưa giá trị trở lại như cũ", k["tru"]["chip"], ["", "cho", "dang", "xong", "huy"])


@ca("v1168 bộ lọc: dấu X từng bộ lọc chỉ bỏ bộ đó, Bỏ lọc bỏ hết")
def _x():
	k = _chay()
	la("đang hai bộ lọc", k["hai"]["gon"], ["Trừ Đã giao, Đã huỷ", "Kênh A 2"])
	la("X Kênh", k["x"], {"L": {"tt": "!xong|huy", "k": ""}, "ra": 2})
	la("Bỏ lọc", k["bo"], {"tt": "", "k": ""})


@ca("v1168 bộ lọc đã lưu: lưu đúng các chip đang chọn; áp lại ra đúng danh sách, kể cả mục đang 0 dòng; mục không còn thì báo")
def _luu():
	k = _chay()
	la("gửi lên", k["luu"], ["luu", "/thu:tt", "Bộ thử", {"Trạng thái": ["tt=!xong|huy"], "Kênh": ["ke=A"]}, 1])
	la("áp lại", [k["ap"]["L"], k["ap"]["ra"], k["ap"]["ten"]], [{"tt": "!xong|huy", "k": "A"}, 2, "Bộ thử"])
	la("mục 0 dòng vẫn áp, bộ lọc khác về mặc định", k["ap_an"], {"L": {"tt": "treo", "k": ""}, "ra": 0, "ten": "Treo"})
	la("mục không còn trên màn: có câu báo", k["ap_la"], 1)
	la("màn dùng dsCongCu", [k["cc"]["M"], k["cc"]["ten"], k["cc"]["man"]], [{"diem": "D3", "gio": "chieu"}, "Ba chiều", "cc-thu"])
	la("dsCongCu có thêm hàng màn tự vẽ: áp đủ cả hai loại hàng", [k["tu_ve"]["N"]["diem"], k["tu_ve"]["N"]["tt"], k["tu_ve"]["ten"]],
		["!D1|D3", "!cho|dang", "Hàng tự vẽ"])
	la("mã không áp được thì có câu báo", k["tu_ve_la"], 1)
	la("Đơn hàng: bộ ghi rõ cả ngày nhận và ngày lên đơn thì giữ cả hai; chỉ ghi ngày lên đơn thì mở mọi ngày nhận", k["hai_ngay"],
		[["hom_nay", "hom_qua"], ["hom_nay", "hom_qua"], ["", "hom_qua"]])
	la("Đơn hàng: bấm tay thì vẫn mở mọi ngày nhận, bỏ thì trả lại Hôm nay", k["tay"], ["", "hom_nay"])
	la("đang chọn dở mà màn tự tải lại: vẫn áp đủ, không mất im lặng", k["tai_lai"], {"tt": "xong|huy", "tin": 0})
	la("hàng chip không còn trên màn thì có câu báo", k["mat_hang"], ["xong|huy", 1])
	la("bảng có ô tìm (trên 8 mục) cũng áp được sau khi màn tải lại", k["bang_tim"], "i")
	for i, gt in enumerate(["nhap", "nhap|gui", "!nhap", "!nhap|gui"]):
		la("hàng không có mục Tất cả (như Trạng thái của Báo giá), đang lọc " + gt + ": X, Bỏ lọc, áp bộ đã lưu, bỏ hết trong bảng đều về trống và không mở bảng",
			k["khong_ca"][i * 5:i * 5 + 4], [[gt, "", "b1", False], [gt, "", "", False], [gt, "", "b2", False], [gt, "", "b1", False]])
		la("mở bảng chọn rồi áp dụng mà không đổi gì thì bộ lọc giữ nguyên: " + gt, k["khong_ca"][i * 5 + 4], [gt, gt, "b1", False])
	la("hàng có mục Tất cả mà màn bật tắt cũng giữ nguyên", k["bep_giu"], "!b1|b2")
	la("bỏ hết mục trong bảng khi đang ở mục mặc định thì xem tất cả", k["bo_het"], "all")
	la("hàng dưới ba lựa chọn không bày Chọn nhiều", k["cc_nhieu"], ["diem|"])
	la("chọn thêm từ một thành hai", k["cc2"]["diem"], "D1|D3")


@ca("v1168 bộ lọc đã lưu: dữ liệu lạ bị từ chối; riêng thì chủ sửa, dùng chung thì quản lý sửa")
def _sach():
	la("đọc được", b.loc_sach('{"Điểm": ["dscc=diem|X"]}'), {"Điểm": ["dscc=diem|X"]})
	for x in ("[]", "{}", '{"a": "x"}', '{"a": []}', '{"a": [1]}', "hỏng", json.dumps({"a": ["x" * 401]})):
		nem("loc " + x[:20], lambda x=x: b.loc_sach(x), ValueError)
	for x in ("", "a b", "x';--", "a" * 141):
		nem("man", lambda x=x: b.man_sach(x), ValueError)
	r, c = {"owner": "a", "chung": 0}, {"owner": "a", "chung": 1}
	la("quyền sửa", [b.duoc_sua(r, "a", False), b.duoc_sua(r, "b", True), b.duoc_sua(c, "a", False), b.duoc_sua(c, "b", True)], [True, False, False, True])


@ca("v1168 Chat: lọc nhiều kênh, loại trừ, số điện thoại, nhân viên; Đợi lâu nhất dùng chung câu với Khách chờ tiếp theo")
def _chat():
	def dk(**k):
		w, p = t.dk_loc("", k.get("kenh", ""), 0, "", "", "2026-12-28 10:00:00", "", k.get("loai", ""), k.get("sdt", ""), k.get("sales", ""))
		return w, list(p)
	k1, k2 = list(t.KENH)[:2]
	w, p = dk(kenh=k1)
	dung("một kênh giữ câu cũ", "h.kenh = %s" in w and k1 in p)
	w, p = dk(kenh="!%s|%s" % (k1, k2))
	dung("loại trừ", "ifnull(h.kenh, '') not in %s" in w and (k1, k2) in p)
	nem("kênh lạ", lambda: dk(kenh=k1 + "|la"), ValueError)
	nem("số điện thoại lạ", lambda: dk(sdt="la"), ValueError)
	w, p = dk(sales="a@vi-du.test|" + t.CHUA_CO_NGUOI)
	dung("chưa có người là ô trống", ("a@vi-du.test", "") in p)
	dung("không có số", "not (ifnull(h.sdt, '')" in dk(sdt="khong")[0])
	la("mặc định tin mới nhất", t.thu_tu("", "Bang"), (t.THU_TU_DS, 0))
	w, n = t.thu_tu("doi", "Bang")
	la("đủ tham số", [n, w.count("%s")], [2, 2])
	nguon = open(os.path.join(os.path.dirname(os.path.dirname(_DAY)), "khach_cho.py"), encoding="utf-8").read()
	dung("một nguồn", "CHO_TU" in nguon and "min(m.luc)" not in nguon)


@ca("v1168 Đơn hàng: khách cũ là đã mua trước ngày lên đơn; mua lần đầu đúng ngày lên đơn vẫn là mới; không có số thì để trống")
def _khach_cu():
	rows = [{"khoa": "1", "tao": "2026-12-20 09:00"}, {"khoa": "2", "tao": "2026-12-20 09:00"}, {"khoa": "3", "ngay": "2026-12-22"}, {"khoa": "4"}]
	sd.gan_khach_cu(rows, {"1": "0900000001", "2": "0900000002", "3": "0900000003", "4": ""}, {"0900000001": "2026-12-19", "0900000002": "2026-12-20", "0900000003": "2026-12-21"})
	la("cờ", [r.get("khach_cu") for r in rows], [1, 0, 1, None])


@ca("v1168 dòng để trống ô đang lọc: loại trừ thì vẫn còn trên màn, chọn đích danh thì không hiện")
def _giu_dong_trong():
	r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "loai_tru_1168.js")], capture_output=True, text=True, timeout=60)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	k = json.loads(r.stdout)
	la("Chuyển hồ sơ: người chưa có ngày gia nhập khi loại trừ thâm niên", k.pop("tham_nien"), [["thieu", "lau"], ["thieu"], ["moi"], ["moi", "lau"]])
	a, b, c, ev = "PX-GIA-1", "PX-GIA-2", "PX-GIA-3", "EV-GIA"
	la("Phiếu yêu cầu sản xuất: đơn event không gán bếp, loại trừ bếp thì vẫn còn, chọn đích danh bếp thì ẩn", k.pop("event"),
		[[ev, a, b, c], [ev, b, c], [ev], [a, b], [ev, a, b, c], [ev, c], [a, c]])
	la("Lập biên nhận nộp tiền: đang lọc nhiều điểm thì phiếu mới vẫn mang đúng một điểm", k.pop("nop_tien"), ["D1", "D2", "D1", "D1"])
	dung("đủ màn", len(k) >= 15)
	for man, so in k.items():
		la(man + ": tất cả, trừ một, trừ hết, chọn một, chọn hết", so, [1, 1, 1, 0, 0])
	loi = []
	for ten in sorted(os.listdir(_BEP)):
		if ten.endswith(".js"):
			s = open(os.path.join(_BEP, ten), encoding="utf-8").read()
			loi += [ten + ": " + x for x in re.findall(r"(?:null|!\w[\w.]*) \|\| !loc(?:Khop|Qua)\([^\n]{0,40}", s)]
	la("ô trống bị loại trước khi tới phép lọc chung", loi, [])


@ca("v1168 mọi màn khai chọn nhiều thì không còn so bằng dấu bằng với biến lọc đó")
def _khong_so_bang():
	loi = []
	for ten in sorted(os.listdir(_BEP)):
		if not ten.endswith(".js"):
			continue
		s = open(os.path.join(_BEP, ten), encoding="utf-8").read()
		for m in re.finditer(r"\{ k: '\w+', nhieu: 1,[^\n]*?\bchon: ([\w.]+)", s):
			bien = re.escape(m.group(1))
			if re.search(r"\br\.\w+ (?:===|!==) %s\b" % bien, s):
				loi.append(ten + " " + m.group(1))
	la("còn so bằng", loi, [])


# Bộ lọc cố ý không cho chọn nhiều, kèm lý do. Thêm bộ lọc mới mà không khai tap hay nhieu thì ca dưới đỏ.
_IT = "dưới ba lựa chọn"
_TAM = "lọc tạm trên kết quả vừa tính, đổi sang mục khác là xem lại từ đầu"
_THAO_TAC = "chọn để làm việc tiếp, không phải để xem"
_BO_QUA = {
	"04-tao-phieu.js": {"Trạng thái": "ba tab hàng việc của người duyệt"},
	"06-nhap-kho-kiem-ke.js": {"Cách xem": _IT, "Ngày lập phiếu": "khoảng ngày"},
	"09-tinh-tien-quay.js": {"Tài khoản": _THAO_TAC},
	"18-doi-chieu-may-in.js": {"Xem": "chọn một phần của màn, mỗi phần một danh sách và việc riêng"},
	"19-ho-so-tt.js": {"Loại chi phí": _IT},
	"20-danh-muc-quyen.js": {"Gợi ý": _IT},
	"21-ke-toan-khac.js": {"Sao kê": _IT, "Chiều tiền": _IT},
	"23-khop-sepay.js": {"Tài khoản": _THAO_TAC, "Xếp theo": "cách xếp"},
	"31-nhan-banh.js": {"Mọi trạng thái": _IT},
	"35-tro-ly.js": {"Trạng thái": _IT},
	"38-ke-hoach-sx.js": {"Bếp": _IT},
	"40-phieu-hoan-huy.js": {"Điểm bán": _THAO_TAC},
	"45-xuat-kho-them.js": {"Trạng thái": _IT, "Mọi hạn": "khoảng ngày"},
	"49-tru-kho-bu.js": {"Cả các điểm": "điểm để trừ kho", "Tất cả tkLocChon": "điểm để trừ kho"},
	"52-doi-soat-vendor.js": {"Trạng thái": _IT},
	"58-crm.js": {"Mọi mẫu": _IT, "Tất cả crmDyLoc": _IT, "Tất cả crmHqTt": _IT},
	"56-doi-soat-ck.js": {"Mọi bill": _IT},
	"63-don-dat-truoc.js": {"Mọi cách nhận": _IT, "Mọi đơn": _IT, "Mọi lúc lên đơn": "khoảng ngày"},
	"64-banh-si.js": {"Mọi người": _IT},
	"67-hoa-hong-gioi-thieu.js": {"Phạm vi": _IT},
	"70-gom-mua.js": {"Trạng thái": _TAM, "Nguồn": _IT},
	"73-ban-moi.js": {"Trạng thái": _IT},
	"75-bai-dang.js": {"Chủ đề": "thư mục bài, bấm lại để sửa tên", "Lọc thẻ": "đi theo chủ đề", "Thương hiệu": _IT, "Người làm": _IT},
	"76-don-giao-quay.js": {"Cách nhận": _IT},
	"80-chi-phi-meta.js": {"Tài khoản": _THAO_TAC, "Mọi sàn": _IT},
	"87-cham-cong.js": {"Tặng kèm": _IT},
	"90-bang-cong.js": {"Trạng thái": _IT},
	"94-nhan-su-them.js": {"Tình trạng bộ phận": _IT, "Kết quả": _IT},
	"97-hop-thu.js": {"Kênh": "đã tự gắn chip Chọn nhiều", "Loại chat": "đã tự gắn chip Chọn nhiều", "Thứ tự": "cách xếp",
		"Số điện thoại": _IT, "Nhân viên": "đã tự gắn chip Chọn nhiều"},
}


def _khoi_quanh(s, i):
	"""Cả khối { ... } chứa vị trí i, dù khai trên nhiều dòng hay có khối con ở giữa."""
	def di(i, buoc, mo, dong):
		sau = 0
		while 0 <= i < len(s):
			if s[i] == dong:
				sau += 1
			elif s[i] == mo:
				if not sau:
					return i
				sau -= 1
			i += buoc
		return i
	return s[di(i - 1, -1, "{", "}"):di(i, 1, "}", "{") + 1]


@ca("v1168 mọi màn (anh Việt 28/12: \"Tưởng phải dùng được bộ lọc cho mọi màn\"): bộ lọc nào chưa cho chọn nhiều đều có lý do ghi sẵn")
def _moi_man():
	con, thua = [], {(t, n) for t, d in _BO_QUA.items() for n in d}
	so = 0
	for ten in sorted(os.listdir(_BEP)):
		if not ten.endswith(".js") or ten == "15-khuon-danh-sach.js":
			continue
		s = open(os.path.join(_BEP, ten), encoding="utf-8").read()
		tim = [(m.group(1), m.group(2)) for m in re.finditer(r"\{ *ten: '([^']+)'([^{}]*?)html:", s)]
		for m in re.finditer(r"\btatCa: *(?:\w+ \? )?'([^']+)'", s):
			khoi = _khoi_quanh(s, m.start())
			bien = re.search(r"\bchon: ([\w.]+)", khoi)
			# Chữ "Tất cả" dùng ở nhiều bộ lọc: ghi kèm tên biến để lý do bỏ qua không trùm sang bộ khác.
			tim.append((m.group(1) + (" " + bien.group(1) if m.group(1) == "Tất cả" and bien else ""), khoi))
		for ho, khai in tim:
			so += 1
			if re.search(r"\btap: |\bnhieu: *1|\bngay: 1|\bphai: 1", khai) or ho.startswith("Mọi ngày"):
				continue
			if ho in _BO_QUA.get(ten, {}):
				thua.discard((ten, ho))
				continue
			con.append(ten + ": " + ho)
	la("chưa khai chọn nhiều, chưa có lý do", con, [])
	la("lý do ghi thừa", sorted(thua), [])
	dung("quét được đủ bộ lọc (%s)" % so, so > 230)


@ca("v1168 máy chủ: câu SQL viết tay luôn đưa chữ chọn qua tham số; loại trừ giữ dòng để trống")
def _dk_sql():
	la("một giá trị giữ dấu bằng", bt.dk_sql("n.kenh", "A"), ("n.kenh = %s", "A"))
	la("chọn nhiều", bt.dk_sql("n.kenh", "A|B"), ("n.kenh in %s", ("A", "B")))
	la("loại trừ, tham số có tên", bt.dk_sql("n.kenh", "!A", None, "k"), ("ifnull(n.kenh, '') not in %(k)s", ("A",)))
	la("giá trị lạ bị bỏ", bt.dk_sql("n.kenh", "x' or 1=1", ("A",)), ("", None))
	la("theo điều kiện: trễ hoặc xong", [x for x in range(6) if bt.qua("le|lon", lambda k: x % 2 if k == "le" else x > 3)], [1, 3, 4, 5])
	la("trừ cả hai", [x for x in range(6) if bt.qua("!le|lon", lambda k: x % 2 if k == "le" else x > 3)], [0, 2])


@ca("v1168 Chat: Trạng thái chọn nhiều và loại trừ; mỗi trạng thái giữ đúng điều kiện cũ; tham số đúng thứ tự")
def _chat_tt():
	def dk(tt):
		w, p = t.dk_loc(tt, "", 0, "", "toi@vi-du.test", "2026-12-28 10:00:00")
		return w, list(p)
	w, p = dk("cua_toi|chua_tra_loi")
	dung("nối bằng or, có ngoặc", "((h.sales = %s) or (" in w)
	la("tham số", p, ["toi@vi-du.test", "toi@vi-du.test", "2026-12-28 10:00:00"])
	dung("loại trừ không làm rơi hội thoại chưa có hạn nhắn", "not ifnull((" in dk("!het_gio")[0])
	la("số chỗ điền bằng số tham số", [x[0].count("%s") - len(x[1]) for x in (dk("cua_toi|chua_tra_loi"), dk("!het_gio|hua_nhan_lai|da_doc"), dk("het_gio"))], [0, 0, 0])
	nem("trạng thái lạ lẫn vào", lambda: dk("cua_toi|la"), ValueError)


@ca("v1168 máy chủ: từng màn lọc bằng Python hiểu chọn nhiều, loại trừ và nhóm gộp; chọn một mục ra đúng như trước")
def _phep_thuan():
	from vagabond import co_hoi_thuan, cong_no_ncc, doi_chieu_ncc_thuan as dc, doi_soat_vendor as v, ky_hieu_bep, mau_zalo, phan_tich, ton_chang

	ds = [{"ma": "a", "chang": "SC"}, {"ma": "b", "chang": ""}, {"ma": "c", "chang": "TP", "sai_kho": 1}]
	loc = lambda c: "".join(x["ma"] for x in ton_chang.loc_theo_chang(ds, c))  # noqa: E731
	la("Tồn theo chặng", [loc("SC"), loc("chua"), loc("sai_kho"), loc("SC|chua"), loc("!sai_kho"), loc("!chua|SC")], ["a", "b", "c", "ab", "ab", "c"])

	hd = [{"name": str(i), "supplier": "NCC giả", "outstanding_amount": no, "grand_total": 100, "account_currency": "VND", "due_date": han, "posting_date": "2026-08-01"}
		for i, (no, han) in enumerate(((100, "2026-08-01"), (40, "2026-12-01"), (0, "2026-08-01")))]
	goc = cong_no_ncc.tong_theo_so
	cong_no_ncc.tong_theo_so = lambda r: r["grand_total"]
	try:
		loc = lambda tt: "".join(sorted(x["name"] for x in cong_no_ncc.tong_hop(hd, "2026-08-15", tt)["dong"]))  # noqa: E731
		la("Công nợ phải trả", [loc("tat_ca"), loc("con_no"), loc("qua_han"), loc("mot_phan"), loc("het_no"), loc("qua_han|het_no"), loc("!qua_han")],
			["012", "01", "0", "1", "2", "02", "12"])
	finally:
		cong_no_ncc.tong_theo_so = goc

	ds = [{"nhom": "", "ten": x, "chip": x, "tong": {}} for x in ("lech", "xong", "cho")]
	la("Đối chiếu công nợ", ["".join(r["ten"][0] for r in dc.loc(ds, c)[0]) for c in ("", "xong", "lech|cho", "!xong")], ["lcx", "x", "lc", "lc"])

	ds = [{"name": "1", "trang_thai": "Cần xử lý", "vendor": "A", "nhom": "Tiền bán"}, {"name": "2", "so_chua_noi": 3, "vendor": "B", "nhom": "Tiền bán"},
		{"name": "3", "xac_nhan_luc": "2026-08-01", "vendor": "A", "nhom": "Tiền bán"}]
	loc = lambda tt: "".join(r["name"] for r in ds if v.hop_trang_thai(r, tt))  # noqa: E731
	la("Đối soát nhà cung cấp", [loc(""), loc("Chưa nối đủ"), loc("Cần xử lý|Chưa nối đủ"), loc("!" + v.TT_HOAN_TAT)], ["123", "2", "12", "12"])
	la("số đếm theo nguồn chọn nhiều", v.dem_nguon(ds, "Tiền bán", "!B")[0]["tat_ca"], 2)

	ds = [{"viet": x, "khoa": x, "ten_day": x, "ten_ma": "", "ma": "", "nguon": n, "tat": tat} for x, n, tat in
		(("a", "Bếp thêm", 0), ("b", "Máy nhớ", 0), ("c", "Có sẵn", 1))]
	loc = lambda n: "".join(x["viet"] for x in ky_hieu_bep.loc_man(ds, n)["ds"])  # noqa: E731
	la("Ký hiệu viết tắt", [loc(""), loc("tat"), loc("Bếp thêm|tat"), loc("!Bếp thêm"), loc("!tat")], ["ab", "c", "ac", "b", "ab"])

	ds = [{"ngay": "2026-08-10", "ten": x, "ma": x, "dung": [], "tt": x} for x in "abc"]
	la("Mẫu tin Zalo", ["".join(r["ma"] for r in mau_zalo.loc_dong(ds, tt)[0]) for tt in ("", "a|c", "!a")], ["abc", "ac", "bc"])

	ds = {"xong": [{"bo_phan": ["kho", "bep"]}, {"bo_phan": ["marketing"]}, {}]}
	la("Việc giao nhiều bộ phận", [phan_tich.dem_theo_loc(ds, bp, "", "2026-08-15")["xong"] for bp in ("", "bep", "kho|marketing", "!bep")], [3, 1, 2, 2])
	from vagabond import de_nghi_chi as D
	tat_ca = "|".join(k for k, _t, ds in D.CHIP_TRANG_THAI if ds)
	dung("Đề nghị chi: loại trừ hết mọi trạng thái là không phiếu nào, khác với không lọc", D.gan_loc_chip({}, "!" + tat_ca) == {"trang_thai": ["in", [""]]})
	la("Đề nghị chi: Tất cả là không lọc", [D.gan_loc_chip({}, x) for x in ("", "tat_ca")], [{}, {}])
	dung("Cơ hội dùng chung phép lọc", "khop_loc(tt" in open(co_hoi_thuan.__file__, encoding="utf-8").read())
