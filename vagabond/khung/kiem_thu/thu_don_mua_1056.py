"""v1056: dòng thuế luôn có trên đơn mua, soạn đơn từ báo giá, tên hồ sơ cho mọi tệp.

Anh Việt 25/12/2026: đơn không có thuế vẫn phải có dòng thuế, chọn Không chịu thuế (KCT); mọi
chỗ tải tệp lên phải tự đổi tên theo quy ước. Mọi tên, số trong ca là dữ liệu giả.
Bench tính tiền thật ở kiem_that/thu_don_mua_1056.py.
"""
import json
import re
from pathlib import Path

from vagabond import bao_gia_mua as bg, in_don_mua, ten_ho_so as th, thue_don_mua as tm
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = Path(tm.__file__).parent
TK = "1331 - Thuế - TV"


def _don(chon="", thue=(), mon=(), **k):
	return dict({tm.O_CHON: chon, "taxes": [dict({"account_head": TK, "rate": 0, "tax_amount": 0}, **t) for t in thue], "items": list(mon)}, **k)


@ca("v1056 dòng thuế: KCT, 0% và chưa chọn đều 0 đ nhưng hiện ba chữ khác nhau; chưa chọn luôn được báo thiếu")
def _dong_thue():
	hien = lambda *a, **k: tm.thue_hien(_don(*a, **k))  # noqa: E731
	la("KCT", hien(tm.KCT), {"chon": tm.KCT, "nhan": "KCT", "tien": 0, "phi": 0, "thieu": 0})
	la("0%", (hien("0%", [{}])["nhan"], hien("0%", [{}])["thieu"]), ("0%", 0))
	la("chưa chọn", (hien(tm.CHUA_CHON)["nhan"], hien(tm.CHUA_CHON)["thieu"]), ("chưa chọn", 1))
	la("đơn cũ không ô chọn, không thuế: báo thiếu, không đoán là KCT", (hien()["nhan"], hien()["thieu"]), ("chưa chọn", 1))
	la("đơn cũ mẫu không chịu thuế", hien(taxes_and_charges="Không chịu thuế - TV")["nhan"], "KCT")
	la("8% đã thành 10% theo ngày", hien("8%", [{"rate": 10, "tax_amount": 100}], vgb_thue_10=1)["nhan"], "10%")
	la("phí vận chuyển không tính vào thuế", (lambda r: (r["tien"], r["phi"]))(hien("10%", [{"tax_amount": 100}, {"account_head": "6417 - TV", "tax_amount": 30}])), (100, 30))
	la("mỗi món một mức, một món chưa chọn", hien(tm.NHIEU, [{}], [{tm.O_DONG: "8%"}, {tm.O_DONG: ""}])["thieu"], 1)
	la("mức của món KCT cạnh món 8%", (tm.muc_dong(tm.NHIEU, tm.KCT), tm.muc_dong(tm.NHIEU, "8%"), tm.muc_dong("10%", "8%")), (0.0, 8.0, None))
	la("KCT không có dòng thuế, 0% có dòng 0%", (tm.dong_thue_can(tm.KCT), tm.dong_thue_can("0%")), (None, 0.0))


@ca("v1056 bản in gửi nhà cung cấp: đơn KCT in KCT, món KCT cạnh món 8% in đúng từng dòng, chưa chọn không in thành 0%")
def _in():
	mon = lambda c, m=None: {"amount": 100000, tm.O_DONG: c, "item_tax_rate": json.dumps({TK: m} if m is not None else {})}  # noqa: E731
	i = lambda d, m: in_don_mua.vgb_thue_in(d, m)["nhan"]  # noqa: E731
	la("cả đơn", (i(_don(tm.KCT), mon("")), i(_don("0%", [{}]), mon("")), i(_don(tm.CHUA_CHON), mon(""))), ("KCT", "0%", "-"))
	d = _don(tm.NHIEU, [{}])
	la("từng món", (i(d, mon("8%", 8)), i(d, mon(tm.KCT, 0)), i(d, mon("0%", 0)), i(d, mon("", 0))), ("8%", "KCT", "0%", "-"))


@ca("v1056 đọc số trên báo giá: dấu chấm, dấu phẩy hàng nghìn, số lẻ; chữ và số âm không thành số")
def _so():
	for vao, ra in (("1.250.000", 1250000), ("1,250,000 đ", 1250000), ("12,5", 12.5), ("1.250.000,5", 1250000.5), (0, 0), ("0", 0),
			("liên hệ", None), (-5, None), (True, None), (None, None)):
		la(repr(vao), bg.so_vn(vao), ra)


def _bao(**k):
	return bg.doc_tra_loi(json.dumps(dict({"ncc": "Nhà in Mẫu", "dong": [{"ten": "Hộp mẫu", "dvt": "cái", "sl": 100, "gia": 5000, "tien": 500000, "thue": None, "chac": True}]}, **k)))


@ca("v1056 đọc báo giá: thiếu số, nhân không ra thành tiền, chữ mờ đều được nhắc; không có dòng hàng thì báo lỗi, không ra đơn rỗng")
def _doc():
	d = _bao(dong=[{"ten": "A", "sl": 2, "gia": 100, "tien": 300}, {"ten": "B", "sl": 2, "tien": 300}, {"ten": "C", "gia": 5}, {"ten": "", "sl": 1}, {"ten": "D", "sl": 1, "gia": 1, "chac": False}])["dong"]
	la("bốn dòng", [x["viet"] for x in d], ["A", "B", "C", "D"])
	la("suy đơn giá từ thành tiền", d[1]["gia"], 150)
	la("số lời nhắc", [len(x["nhac"]) for x in d], [1, 0, 1, 1])
	for hong in ('{"dong": []}', "không phải JSON"):
		try:
			bg.doc_tra_loi(hong)
			dung("phải báo lỗi", False)
		except ValueError as e:
			dung("câu lỗi nói việc cần làm", "tệp" in str(e))


@ca("v1056 gợi ý thuế: báo giá không ghi thì để Chưa chọn, KHÔNG tự điền 8% hay 0%; cá nhân chỉ gợi ý KCT; ghi rõ thì theo báo giá")
def _goi_y():
	g = lambda ca_nhan=False, **k: (lambda r: (r["chon"], r["chac"]))(bg.goi_y_thue(_bao(**k), ca_nhan))  # noqa: E731
	la("không ghi", g(), (tm.CHUA_CHON, False))
	la("không ghi, cá nhân", g(True), (tm.KCT, False))
	la("ghi không chịu thuế", g(khong_chiu_thue=True), (tm.KCT, True))
	la("ghi 8% chung", g(thue_chung=8), ("8%", True))
	la("ghi 0% chung", g(thue_chung=0), ("0%", True))
	la("mức lạ 7%", g(thue_chung=7), (tm.CHUA_CHON, False))
	la("chỉ ghi tiền thuế", g(tien_hang=500000, tien_thue=50000), ("10%", True))
	hai = [{"ten": "A", "sl": 1, "gia": 1, "thue": 8}, {"ten": "B", "sl": 1, "gia": 1, "thue": None}]
	r = bg.goi_y_thue(_bao(dong=hai))
	la("một món 8%, một món không ghi: mỗi món một mức, món kia để trống", (r["chon"], r["dong"], r["chac"]), (tm.NHIEU, ["8%", ""], False))
	la("giá đã gồm VAT", bg.goi_y_thue(_bao(thue_chung=10, gia_gom_thue=True))["gom"], True)
	la("KCT thì không có chuyện đã gồm VAT", bg.goi_y_thue(_bao(khong_chiu_thue=True, gia_gom_thue=True))["gom"], False)


@ca("v1056 khớp nhà cung cấp: đúng mã số thuế hoặc tên giống hệt mới nhận; tên na ná, mã số thuế khác thì để người chọn")
def _ncc():
	ds = [{"name": "N1", "supplier_name": "Công ty TNHH Bao Bì Mẫu", "tax_id": "0000000001"}, {"name": "N2", "supplier_name": "Bao bì Mẫu Miền Nam", "tax_id": ""},
		{"name": "N3", "supplier_name": "Nhà vườn Thử", "tax_id": "0000000003"}, {"name": "N4", "supplier_name": "Nhà vườn Thử chi nhánh", "tax_id": "0000000003"}]
	la("theo mã số thuế", bg.khop_ncc("CTY khác tên", "0000000001", ds)["ma"], "N1")
	la("theo tên", bg.khop_ncc("BAO BÌ MẪU", "", ds)["ma"], "N1")
	la("tên giống, mã số thuế khác", (bg.khop_ncc("Bao bì Mẫu", "0000000009", ds)["ma"]), "")
	la("na ná", bg.khop_ncc("Bao bì Mẫu Miền Bắc", "", ds)["ma"], "")
	dung("có gợi ý để chọn", "N1" in bg.khop_ncc("Bao bì Mẫu Miền Bắc", "", ds)["chon"])
	la("hai hồ sơ cùng mã số thuế, xét tới tên", bg.khop_ncc("Nhà vườn Thử", "0000000003", ds)["ma"], "N3")


@ca("v1056 khớp mã hàng: tên từng mua thắng; một tên từng nối hai mã thì không tự chọn; đơn vị lạ thì nhắc")
def _mon():
	from vagabond.ten_hang_ncc import khoa

	uv = [{"ma": "M1", "ten": "Hộp bánh lớn", "dvt": "Cái", "kho": "Cái"}, {"ma": "M2", "ten": "Túi giấy", "dvt": "Cái", "kho": "Cái"}]
	la("từng mua", bg.khop_mon("Box size L", {khoa("Box size L"): ["M1"]}, uv)["ma"], "M1")
	k = bg.khop_mon("Box size L", {khoa("Box size L"): ["M1", "M2"]}, uv)
	la("hai mã", (k["ma"], [c["ma"] for c in k["chon"]]), ("", ["M1", "M2"]))
	la("mã đã ngừng dùng thì không nhận", bg.khop_mon("Xyz", {khoa("Xyz"): ["M9"]}, uv)["ma"], "")
	la("chiếc là cái", bg.khop_dvt("Chiếc", ["Cái", "Thùng"], "Cái"), ("Cái", True))
	la("đơn vị lạ", bg.khop_dvt("cuộn", ["Cái", "Thùng"], "Cái"), ("Cái", False))


@ca("v1056 so tổng và kiểm bản soạn: lệch quá 1 đ là lệch; thiếu mã, thiếu ngày, thuế lạ đều không lưu được")
def _kiem():
	la("khớp trong 1 đ", bg.so_tong(1000001, 1000000), {"khop": 1, "lech": 1.0})
	la("cao hơn, thấp hơn đều là lệch", (bg.so_tong(1100000, 1000000), bg.so_tong(900000, 1000000)), ({"khop": 0, "lech": 100000.0}, {"khop": 0, "lech": -100000.0}))
	la("báo giá không ghi tổng", bg.so_tong(5, None)["khop"], None)
	goc = {"ncc": "N", "ngay_can": "2027-01-05", "thue": "8%", "gom": 1, "mon": [{"viet": "A", "ma": "M", "dvt": "Cái", "sl": 2, "gia": 0}]}
	k = lambda **s: bg.kiem_nhap(dict(goc, **s))[1]  # noqa: E731
	la("đủ, giá 0 đ là hợp lệ", k(), "")
	la("thiếu ngày", k(ngay_can="2027-13-01"), "Chưa chọn ngày cần hàng.")
	dung("thiếu nhà cung cấp", "nhà cung cấp" in k(ncc=""))
	dung("thuế lạ", "không có trong danh sách" in k(thue="7%"))
	for m, chu in (({"ma": ""}, "chưa chọn mã"), ({"sl": 0}, "số lượng"), ({"gia": None}, "đơn giá")):
		dung(chu, chu in k(mon=[dict(goc["mon"][0], **m)]))
	la("KCT thì bỏ ô đã gồm VAT", (bg.kiem_nhap(dict(goc, thue=tm.KCT))[0]["gom"], bg.kiem_nhap(goc)[0]["gom"]), (0, 1))
	la("mức riêng của món chỉ có nghĩa khi mỗi món một mức", bg.kiem_nhap(dict(goc, mon=[dict(goc["mon"][0], thue="5%")]))[0]["mon"][0]["thue"], "")


@ca("v1056 tên hồ sơ: đúng quy ước, không dấu, không quá dài; gỡ tệp ở giữa rồi thêm vẫn không trùng số; bộ tải về không tệp nào đè nhau")
def _ten():
	la("chuẩn", th.ten_tep_chuan("DMH-000001", "bao-gia", "Công ty In Mẫu", 2, "PDF"), "DMH-000001_bao-gia_cong-ty-in-mau_2.pdf")
	la("không đối tác", th.ten_tep_chuan("PNK/01", "anh", "", 1, "jpg"), "PNK-01_anh_1.jpg")
	dai = th.ten_tep_chuan("X" * 200, "hop-dong", "chữ dài " * 40, 1, "pdf")
	dung("dài tối đa, còn đủ đuôi và loại", len(dai) <= th.DAI_TEN and dai.endswith("_1.pdf") and "_hop-dong_" in dai)
	co = ["D1_bao-gia_a_1.pdf", "D1_bao-gia_a_3.pdf", "D1_hop-dong_a_7.pdf"]
	la("số kế tiếp cùng loại", (th.stt_ke(co, "D1", "bao-gia"), th.stt_ke(co, "D1", "hoa-don")), (4, 1))
	la("bộ nén", th.khong_trung(["a.pdf", "A.pdf", "a.pdf"]), ["a.pdf", "A (2).pdf", "a (3).pdf"])
	la("người chọn loại thắng bảng", th.loai_giay("Purchase Invoice", "", "x.pdf", "hop-dong"), "hop-dong")
	la("theo bảng, theo đuôi", (th.loai_giay("Purchase Invoice"), th.loai_giay("Khac", "", "a.JPG"), th.loai_giay("Khac", "", "a.pdf")), ("hoa-don", "anh", "chung-tu"))
	la("mọi loại trong bảng đều có chữ", [v for v in list(th.LOAI_THEO_O.values()) + list(th.LOAI_DON_MUA) if v not in th.LOAI], [])


# Chỗ gọi thẳng cổng tải tệp của Frappe. Thêm chỗ mới thì bảng này đỏ: gắn tệp vào chứng từ ngay
# lúc tải (hook đặt tên), hoặc đi qua tdkKhoi, rồi khai loại giấy ở ten_ho_so.LOAI_THEO_O.
TAI_TEP = {"03-kho-chung-tu.js": 1, "09-tinh-tien-quay.js": 1, "12-van-don.js": 1, "13-khuyen-mai.js": 1, "17-cai-dat.js": 1, "19-ho-so-tt.js": 2,
	"22-bao-gia.js": 2, "68-bien-tap-menu.js": 1, "75-bai-dang.js": 3, "80-chi-phi-meta.js": 1, "96-de-xuat-mon.js": 1}


@ca("v1056 toàn app: mọi chỗ tải tệp lên đều đã khai, tệp tạo ra được đặt tên ngay và có nhịp quét tệp cũ")
def _toan_app():
	co = {}
	for f in sorted((GOI / "public/js/bep").glob("*.js")):
		n = len(re.findall(r"/api/method/upload_file", f.read_text(encoding="utf-8")))
		if n:
			co[f.name] = n
	la("chỗ tải tệp", co, TAI_TEP)
	hk = (GOI / "hooks.py").read_text(encoding="utf-8")
	dung("hook và nhịp quét", '"vagabond.ten_ho_so.sau_them_tep"' in hk and '"vagabond.ten_ho_so.quet"' in hk)


@ca("v1056 khối Hồ sơ của đơn hàng: nhiều tệp thì nút đứng trước, chỉ hiện ba tệp đầu và nút Xem thêm; đơn huỷ không có nút Thêm hồ sơ")
def _khoi_ho_so():
	import subprocess

	js = (GOI / "public/js/bep/16-mua-hang.js").read_text(encoding="utf-8")
	doan = js[js.index("var BGM_HS"):js.index("function bgmThemHoSo(")]
	chay = "var h=function(x){return String(x)};" + doan + """
	var d=function(n,s){return {name:'D',docstatus:s,ho_so:Array.from({length:n},function(_,i){return {url:'/t'+i,ten_loai:'L',ten:'ten'+i,goc:'g'+i}})}};
	var a=bgmHoSo(d(20,1)), b=bgmHoSo(d(3,1)), c=bgmHoSo(d(0,2));
	var dem=function(x){return x.split('Tên gốc').length-1};
	console.log(JSON.stringify([dem(a), a.indexOf('data-bgmthem')<a.indexOf('/t0'), a.indexOf('Xem thêm 17 tệp')>0, dem(b), b.indexOf('Xem thêm')<0, c.indexOf('data-bgmthem')<0]));"""
	r = subprocess.run(["node", "-e", chay], capture_output=True, text=True, timeout=30)
	la("20 tệp, 3 tệp, đơn huỷ", json.loads(r.stdout or "[]"), [3, True, True, 3, True, True])


@ca("v1056 mở lại bản soạn dở có nhiều món: từng ô số lượng, đơn giá hiện đúng số của mình; bản nháp chỉ giữ một nguồn số")
def _mo_lai_ban_soan():
	import re
	import subprocess

	js = (GOI / "public/js/bep/16-mua-hang.js").read_text(encoding="utf-8")
	sd = (GOI / "public/js/bep/48-ban-soan-do.js").read_text(encoding="utf-8")

	def ham(ma, ten):
		tu = ma[ma.index("function %s(" % ten):]
		return tu[:tu.index("\n}\n") + 3]

	khoa = sd[sd.index("function sdKieu("):sd.index("function sdPhat(")]
	chay = "var h=function(x){return String(x)},slChuoi=h,BGM_O='',bgmChip=function(){return ''},SD_BO_KIEU={};" + ham(js, "bgmSoanHtml") + ham(js, "bgmMonHtml") + khoa + ham(sd, "sdApO") + """
	var man=function(ds){
		var o=(ds.map(bgmMonHtml).join('').match(/<input[^>]*>/g)||[]).map(function(t){
			var a=[],r=/([\\w-]+)="([^"]*)"/g,m,e={};
			while((m=r.exec(t))) a.push({name:m[1],value:m[2]});
			e.attributes=a; e.getAttribute=function(n){var x=a.filter(function(y){return y.name===n})[0];return x?x.value:null};
			e.type='text'; e.value=e.getAttribute('value'); return e;
		});
		return {o:o,querySelectorAll:function(){return o}};
	};
	var ds=[{ma:'A',ten:'a',viet:'a',sl:2,gia:5000},{ma:'B',ten:'b',viet:'b',sl:3,gia:7000}];
	var cu=man(ds), moi=man(ds);
	sdApO(moi, sdDocO(cu), 0);
	console.log(JSON.stringify([sdCacO(cu).length, moi.o.map(function(e){return e.value})]));"""
	r = subprocess.run(["node", "-e", chay], capture_output=True, text=True, timeout=30)
	la("mở lại đúng số từng ô", json.loads(r.stdout or "[%s]" % json.dumps(r.stderr[:300])), [4, ["2", "5000", "3", "7000"]])
	khai = re.search(r"sdKhai\('don_bao_gia'.*?\n\}\);", sd, re.S).group(0)
	dung("bản soạn đơn từ báo giá không chụp thêm ô nhập", "khongO: 1" in khai)


@ca("v1056 không mã nào đọc frappe.local.__dict__: ERPNext thật không có ô đó, mọi đơn mua sẽ không lưu được")
def _khong_dict_local():
	tep = [p for p in GOI.rglob("*.py") if "khung" not in p.parts]
	dung("có quét tệp", len(tep) > 100)
	la("tệp vi phạm", [p.name for p in tep if "frappe.local.__dict__" in p.read_text(encoding="utf-8")], [])


@ca("v1056 (Codex #1032) đơn giá chưa đọc được khác giá 0 đ: chưa đọc được thì ô trống và chưa lưu được; 0 đ ghi trên báo giá thì hiện 0 và lưu được")
def _gia_trong():
	import subprocess

	d = _bao(dong=[{"ten": "A", "sl": 2, "gia": None, "tien": None}, {"ten": "B", "sl": 2, "gia": 0, "tien": 0, "chac": False}, {"ten": "C", "sl": 2, "tien": 0},
		{"ten": "D", "sl": 2, "gia": 0, "tien": 500}])["dong"]
	la("đơn giá", [x["gia"] for x in d], [None, 0, 0, 0])
	la("nhắc", ["Chưa đọc được đơn giá." in x["nhac"] for x in d], [True, False, False, False])
	dung("giá 0 mà thành tiền khác 0 thì nhắc so lại", any("không ra thành tiền" in x for x in d[3]["nhac"]))
	gui = lambda x: bg.kiem_nhap({"ncc": "N", "ngay_can": "2027-01-05", "thue": "8%", "mon": [dict(x, ma="M", dvt="Cái")]})[1]  # noqa: E731
	la("lưu được không", [gui(x) for x in d[:3]], ["A: chưa có đơn giá.", "", ""])
	js = (GOI / "public/js/bep/16-mua-hang.js").read_text(encoding="utf-8")
	tu = js[js.index("function bgmSoanHtml("):js.index("/* Mở mã từ bản nháp s.")] + js[js.index("function bgmMonHtml("):]
	chay = "var h=function(x){return String(x)},slChuoi=function(x){return x==null||x===''?'':String(x)},BGM_O='',bgmChip=function(){return ''};" + tu[:tu.index("\n}\n", tu.index("function bgmMonHtml(")) + 3] + \
		"console.log(JSON.stringify(%s.map(function(m,i){return /data-bgmgia=\"\\d+\" value=\"([^\"]*)\"/.exec(bgmMonHtml(m,i))[1]})))" % json.dumps(d[:3])
	r = subprocess.run(["node", "-e", chay], capture_output=True, text=True, timeout=30)
	la("ô đơn giá trên màn", json.loads(r.stdout or json.dumps(r.stderr[:300])), ["", "0", "0"])
