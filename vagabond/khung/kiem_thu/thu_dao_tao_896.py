"""Ca kiểm v896: Pâtisserie University (dao_tao.py, bep/94-nhan-su-them.js).

Anh Việt chốt 17/12/2026: chương trình chung, 3 bộ Dễ/Vừa/Khó, mỗi ca 3 câu, chuỗi không phạt, CHƯA thi, CHƯA thưởng.
Dữ liệu trong ca là dữ liệu giả."""

import datetime
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import dao_tao as dt  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
JS = GOC / "vagabond/public/js/bep/94-nhan-su-them.js"
D = datetime.date


def _cau(**k):
	c = {"cau_hoi": "Bánh kem lạnh cất đâu?", "do_kho": "vua", "chu_de": "bao_quan", "lua_chon_a": "Tủ mát", "lua_chon_b": "Kệ thường",
		"lua_chon_c": "", "lua_chon_d": "", "dap_an": "a", "giai_thich": "Tủ mát sau 2 đến 6 độ."}
	c.update(k)
	return c


@ca("v896 kiểm câu hỏi: trống, quá dài, độ khó, chủ đề, thiếu lựa chọn, trùng, đáp án trỏ lựa chọn trống, C trước D")
def _kiem():
	la("câu đúng", dt.kiem_cau(_cau()), None)
	la("câu 4 lựa chọn đúng", dt.kiem_cau(_cau(lua_chon_c="Quầy", lua_chon_d="Kho", dap_an="d")), None)
	dung("trống", "trống" in dt.kiem_cau(_cau(cau_hoi="  "), ))
	dung("quá dài", "dài quá" in dt.kiem_cau(_cau(cau_hoi="x" * (dt.DAI_CAU + 1))))
	la("đúng 300 vẫn được", dt.kiem_cau(_cau(cau_hoi="x" * dt.DAI_CAU)), None)
	dung("độ khó lạ", "Độ khó" in dt.kiem_cau(_cau(do_kho="rat_kho")))
	dung("chủ đề lạ", "Chủ đề" in dt.kiem_cau(_cau(chu_de="bong_da")))
	dung("trạng thái lạ", "Trạng thái" in dt.kiem_cau(_cau(trang_thai="xong")))
	dung("một lựa chọn", "hai lựa chọn" in dt.kiem_cau(_cau(lua_chon_b="")))
	dung("hai lựa chọn giống nhau (không phân biệt hoa thường)", "giống nhau" in dt.kiem_cau(_cau(lua_chon_b="TỦ MÁT")))
	dung("đáp án trỏ lựa chọn trống", "Đáp án" in dt.kiem_cau(_cau(dap_an="c")))
	dung("đáp án lạ", "Đáp án" in dt.kiem_cau(_cau(dap_an="e")))
	dung("đáp án trống", "Đáp án" in dt.kiem_cau(_cau(dap_an="")))
	dung("D khi thiếu C", "C trước" in dt.kiem_cau(_cau(lua_chon_d="Kho", dap_an="a")))
	dung("A trống B có", "A và B" in dt.kiem_cau(_cau(lua_chon_a="", lua_chon_c="Quầy", dap_an="c")))
	dung("lời giải quá dài", "Lời giải" in dt.kiem_cau(_cau(giai_thich="x" * (dt.DAI_GIAI + 1))))
	la("đáp án viết hoa vẫn nhận", dt.kiem_cau(_cau(dap_an="A")), None)


@ca("v896 chuỗi ca: không phạt, nghỉ một ngày không đứt, bỏ lâu về 0, ngày tương lai không tính, qua tháng và năm")
def _chuoi():
	hn = D(2026, 12, 17)
	la("chưa học lần nào", dt.chuoi([], hn), 0)
	la("chỉ hôm nay", dt.chuoi([hn], hn), 1)
	la("liên tục 3 ngày", dt.chuoi([hn, D(2026, 12, 16), D(2026, 12, 15)], hn), 3)
	la("nghỉ một ngày (cách 2) vẫn nối", dt.chuoi([hn, D(2026, 12, 15), D(2026, 12, 13)], hn), 3)
	la("cách 3 ngày thì đứt", dt.chuoi([hn, D(2026, 12, 14)], hn), 1)
	la("hôm nay chưa học, hôm kia có thì còn chuỗi", dt.chuoi([D(2026, 12, 15), D(2026, 12, 14)], hn), 2)
	la("bỏ 3 ngày thì về 0", dt.chuoi([D(2026, 12, 14)], hn), 0)
	la("ngày trùng chỉ tính một", dt.chuoi([hn, hn, D(2026, 12, 16)], hn), 2)
	la("ngày tương lai bị bỏ", dt.chuoi([D(2026, 12, 20), hn], hn), 1)
	la("qua năm", dt.chuoi([D(2027, 1, 1), D(2026, 12, 31), D(2026, 12, 30)], D(2027, 1, 1)), 3)
	la("qua tháng 2 năm thường", dt.chuoi([D(2026, 3, 1), D(2026, 2, 28)], D(2026, 3, 1)), 2)
	la("None trong danh sách", dt.chuoi([None, hn], hn), 1)


def _kho(n=12):
	cd = list(dt.CHU_DE)
	return [{"ma": "C%02d" % i, "chu_de": cd[i % len(cd)]} for i in range(n)]


@ca("v896 rút 3 câu: cùng người cùng ngày ra cùng đề, trộn chủ đề, câu từng sai lên trước, câu đúng gần đây nghỉ 14 ngày")
def _rut():
	hn = D(2026, 12, 17)
	kho = _kho()
	a = dt.rut_cau(kho, {}, hn, "NV1")
	la("đủ 3 câu không trùng", (len(a), len(set(a))), (3, 3))
	la("cùng người cùng ngày cùng đề", dt.rut_cau(kho, {}, hn, "NV1"), a)
	dung("người khác ra đề khác (ít nhất một trong 6 người)", any(dt.rut_cau(kho, {}, hn, "NV%d" % i) != a for i in range(2, 8)))
	dung("ngày khác ra đề khác (ít nhất một trong 6 ngày)", any(dt.rut_cau(kho, {}, hn + datetime.timedelta(days=i), "NV1") != a for i in range(1, 7)))
	cd = {u["ma"]: u["chu_de"] for u in kho}
	la("ba chủ đề khác nhau khi kho đủ chủ đề", len({cd[m] for m in a}), 3)
	ls = {m: {"ngay": D(2026, 12, 10), "dung": True} for m in [u["ma"] for u in kho][:9]}
	ls["C10"] = {"ngay": D(2026, 12, 16), "dung": False}
	r = dt.rut_cau(kho, ls, hn, "NV1")
	dung("câu từng sai ra trước", r[0] == "C10")
	dung("câu đúng 7 ngày trước chưa hỏi lại", not any(m in ls and ls[m]["dung"] for m in r))
	ls2 = {u["ma"]: {"ngay": D(2026, 11, 20), "dung": True} for u in kho}
	la("đúng đã quá 14 ngày thì hỏi lại được", len(dt.rut_cau(kho, ls2, hn, "NV1")), 3)
	ls3 = {u["ma"]: {"ngay": D(2026, 12, 15), "dung": True} for u in kho}
	la("tất cả vừa đúng: hôm nay không có câu", dt.rut_cau(kho, ls3, hn, "NV1"), [])
	la("kho trống", dt.rut_cau([], {}, hn, "NV1"), [])
	la("kho chỉ 2 câu thì ra 2 câu", len(dt.rut_cau(_kho(2), {}, hn, "NV1")), 2)
	cu = dt.rut_cau(kho, {}, hn, "NV1", da_hom_nay=["C05"])
	la("câu đã trả lời hôm nay luôn nằm trong đề", ("C05" in cu, len(cu)), (True, 3))
	la("đã trả lời đủ 3 thì đề là 3 câu đó", sorted(dt.rut_cau(kho, {}, hn, "NV1", da_hom_nay=["C01", "C02", "C03", "C04"])), ["C01", "C02", "C03"])


@ca("v896 Codex #858: trả lời tuần tự toàn bộ đề ban đầu, đề không đổi; câu ngoài đề gốc thay chỗ câu chưa trả lời")
def _tuan_tu():
	cd = [str(i % 7) for i in range(12)]
	kho = [{"ma": "C%02d" % i, "chu_de": cd[i]} for i in range(12)]
	hn = D(2026, 12, 17)
	goc = dt.rut_cau(kho, {}, hn, "NV1")
	da = []
	for m in goc:
		la("đề giữ nguyên trước câu " + m, dt.rut_cau(kho, {}, hn, "NV1", da_hom_nay=da), goc)
		da.append(m)
	la("trả lời hết vẫn đúng đề gốc", dt.rut_cau(kho, {}, hn, "NV1", da_hom_nay=da), goc)
	la("trả lời ngược thứ tự cũng không đổi", dt.rut_cau(kho, {}, hn, "NV1", da_hom_nay=list(reversed(goc[1:]))), goc)
	la("loại câu đã trả lời khỏi kho thì câu đã trả lời vẫn ở trong đề", "C03" in dt.rut_cau([u for u in kho if u["ma"] != "C03"], {}, hn, "NV1", da_hom_nay=["C03"]), True)


@ca("v896 Codex #858: ngày xong tính theo số câu được giao lúc đó, kho tăng sau không làm mất ngày đã xong")
def _ngay_xong():
	d1, d2, d3 = D(2026, 12, 15), D(2026, 12, 16), D(2026, 12, 17)
	la("giao 1 câu, trả 1 câu là xong", dt.ngay_xong([{"ngay": d1, "so_cau_de": 1}]), [d1])
	la("giao 3 trả 2 chưa xong", dt.ngay_xong([{"ngay": d1, "so_cau_de": 3}, {"ngay": d1, "so_cau_de": 3}]), [])
	la("dòng cũ không có số tính theo 3", dt.ngay_xong([{"ngay": d2}] * 3), [d2])
	la("dòng cũ trả 2 chưa xong", dt.ngay_xong([{"ngay": d2}] * 2), [])
	la("nhiều ngày", sorted(dt.ngay_xong([{"ngay": d1, "so_cau_de": 2}] * 2 + [{"ngay": d3, "so_cau_de": 3}] * 3)), [d1, d3])


@ca("v896 một nguồn: mã bộ, bậc và 3 chữ trên app khớp máy chủ; đủ tranh; app không còn câu hỏi viết cứng, không có thưởng hay thi")
def _mot_nguon():
	js = JS.read_text(encoding="utf-8")
	bo = re.search(r"var PU_BO = \{([^}]*)\}", js).group(1)
	bac = re.search(r"var PU_BAC = \{([^}]*)\}", js).group(1)
	la("bộ khớp", re.findall(r"(\w+): '([^']+)'", bo), list(dt.BO.items()))
	la("bậc khớp", re.findall(r"(\w+): '([^']+)'", bac), list(dt.BAC.items()))
	for t in ("thap-banh", "de", "vua", "kho", "cu-chi", "cu-cho", "cu-lon", "cu-mung", "cu-nghi", "dung-roi", "chua-dung", "sap-mo", "xong-luot",
		"nen-nau", "nen-xanh", "croissant-1", "croissant-2", "croissant-3") + tuple("so-%d" % n for n in range(10)):
		dung("có tranh " + t, (GOC / ("vagabond/public/images/pu/%s.webp" % t)).exists())
	dung("có logo tiệm", (GOC / "vagabond/public/web_order/logo-trang.png").exists())
	khoi = js[js.index("var PU_XANH"):]
	dung("phông chữ câu hỏi có trong app", (GOC / "vagabond/public/mau_in/Qualy.otf").exists())
	dung("mọi màn dùng hàng trên cùng có logo: màn chính, câu hỏi, đáp án, Xong lượt", khoi.count("puHang(") >= 5 and "puLogo(76" in khoi)
	for tu in ("thưởng 1", "Làm bài thi", "bảng xếp hạng"):
		dung("không có " + tu, tu not in khoi)
	dung("gọi đúng ba hàm máy chủ", all(("vagabond.dao_tao." + h) in khoi for h in ("tong_quan", "luot_hom_nay", "tra_loi")))
	dung("thẻ mời ở Chấm công gắn trong Góc tĩnh", "puThe()" in (GOC / "vagabond/public/js/bep/87-cham-cong.js").read_text(encoding="utf-8"))


@ca("v896 màn Pâtisserie University chạy thật trong node (hanh_vi/dao_tao_896.js): kho trống, không lộ đáp án, bấm hai lần một lệnh ghi, Xong lượt, logo")
def _hanh_vi():
	import subprocess
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/dao_tao_896.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	dung("đủ ca", "ca dat" in r.stdout)
