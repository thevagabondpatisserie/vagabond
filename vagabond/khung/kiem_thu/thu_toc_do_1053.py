"""v1053 tốc độ đợt 2: trang chủ hỏi số một lần cho cả chuông và ô Việc cần làm; chỉ mục hai ô hoá đơn."""
import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(*p):
	with open(os.path.join(GOC, *p), encoding="utf-8") as f:
		return f.read()


@ca("v1053 trang chủ: mở một lần chỉ hỏi máy chủ một lần cho cả chuông và Việc cần làm; mở lại trong một phút ô Việc vẫn lấy số mới; hỏi hỏng thì im lặng và lần sau hỏi lại")
def _():
	from vagabond.khung.kiem_thu.thu_so_don_745 import _ham_js

	ch, tc = _doc("public", "js", "bep", "59-chuong.js"), _doc("public", "js", "bep", "02-trang-chu.js")
	def lay(nguon, ten):
		return ("async " if "async function %s(" % ten in nguon else "") + _ham_js(nguon, ten)
	ma = """
var CH_SO={luc:0,kq:null},CH_CHO=null,window={},S={},goi=[],hong=false,so=3,TC_LUOT=0,TC_NEN=null,APPNAME='',cho=1,nap=null;
function O(){return {textContent:'',style:{display:'none'}};}
var o={vgbChuong:{}};
var document={getElementById:function(i){return o[i];}};
function nenCoQuyen(){return true;}
function vgbGo(){}
function nghi(t){return new Promise(function(x){setTimeout(x,t);});}
function api(m){goi.push(m);var s=so,g=hong;return nghi(8).then(function(){if(g)throw new Error('x');return {viec:s,tin:2,tong:s+2};});}
function frame(){o.vgbChuongSo=O();vgbGanChuong();}
function loadMasters(){return nghi(cho);}
async function tcDungHtml(){return '';}
function tcConO(l){return l===TC_LUOT;}
/* Vẽ xong, đếm nền xong thì vẽ lại ô nhóm: đúng như vgbGomNhom chạy hai lần. */
function scrHomeVe(){o.vgbSoVCL=O();nap=vgbDemVCL();}
function tcNapNen(){return nghi(4).then(function(){o.vgbSoVCL=O();nap=vgbDemVCL();});}
""" + lay(tc, "vgbDemVCL") + "\n" + "\n".join(lay(ch, x) for x in ("chVeSo", "vgbChuongHoi", "vgbGanChuong")) + """
window.vgbChuongHoi=vgbChuongHoi;var TC_DEM_VIEC=null;
""" + lay(tc, "scrHome") + """
async function mo(){var n=goi.length;await scrHome();await TC_NEN;await nap;await nghi(12);
 return [goi.slice(n),o.vgbChuongSo.textContent,o.vgbSoVCL.textContent];}
(async function(){var r={};r.dau=await mo();cho=40;CH_SO={luc:0,kq:null};r.cham=await mo();cho=1;
 so=1;r.lai=await mo();so=0;r.het=await mo();r.an=[o.vgbChuongSo.style.display,o.vgbSoVCL.style.display];
 CH_SO={luc:0,kq:null};hong=true;r.hong=await mo();hong=false;so=4;r.sau=await mo();process.stdout.write(JSON.stringify(r));})();"""
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	mot = ["vagabond.chuong.dem"]
	la("mở đầu: một lời gọi, đủ hai số", k["dau"], [mot, "5", "3"])
	la("nạp danh mục chậm hơn lời đáp đếm: vẫn một lời gọi", k["cham"], [mot, "5", "3"])
	la("vừa xử xong hai việc rồi về trang chủ: số mới ngay ở cả hai chỗ", k["lai"], [mot, "3", "1"])
	la("hết việc: ô Việc ẩn số", (k["het"], k["an"]), ([mot, "2", ""], ["", "none"]))
	la("máy chủ hỏng: im lặng", k["hong"], [mot, "", ""])
	la("lần sau hỏi lại được", k["sau"], [mot, "6", "4"])


@ca("v1053 chuông: `viec` trả cho trang chủ đúng bằng số của Việc cần làm")
def _():
	from vagabond import chuong, viec_can_lam

	with um.patch.object(viec_can_lam, "dem", lambda: {"tong": 7}), um.patch.object(chuong, "_ma_tin_cua_toi", lambda: (None, [])), \
			um.patch.object(chuong, "_da_xem", lambda: ""), um.patch.object(chuong, "_doc_tin", lambda *a, **k: []):
		la("cùng số", chuong.dem()["viec"], 7)


@ca("v1053 bản vá: khai chỉ mục trước rồi mới tạo, đủ hai ô; site thiếu ô thì bỏ qua, không hỏng cập nhật")
def _():
	from vagabond.patches import v1047_chi_muc_ma_pancake as goc
	from vagabond.patches import v1053_chi_muc_hoa_don as v

	viec, thieu = [], {"vgb_ma_tham_chieu"}
	db = types.SimpleNamespace(get_value=lambda dt, f, c: None if f["fieldname"] in thieu else "CF-" + f["fieldname"],
		set_value=lambda dt, ten, c, x: viec.append((ten, c, x)), add_index=lambda dt, o: viec.append((dt, tuple(o))))
	with um.patch.object(goc, "frappe", types.SimpleNamespace(db=db, clear_cache=lambda **k: None)):
		v.execute()
		la("bỏ ô thiếu", viec, [("CF-custom_pancake_display_id", "search_index", 1), ("Sales Invoice", ("custom_pancake_display_id",))])
		thieu.clear()
		del viec[:]
		v.execute()
	la("đủ hai ô", [x[1][0] for x in viec if x[0] == "Sales Invoice"], ["custom_pancake_display_id", "vgb_ma_tham_chieu"])
	dung("đăng ký bản vá", "vagabond.patches.v1053_chi_muc_hoa_don" in _doc("patches.txt").split("\n"))
