#!/bin/sh
# Cong kiem tra bat buoc TRUOC MOI LAN DEPLOY (anh Viet chot 15/08/2026).
#
#     sh kiem_truoc_deploy.sh
#
# Ma tra ve 0 nghia la duoc phep deploy. Khac 0 la KHONG duoc bam Deploy
# tren Frappe Cloud, du chi mot cong doan hong.
#
# Vi sao co tep nay
# -----------------
# Truoc day moi thu deu thu thang tren he dang ban hang. Loi bill in lai
# cong trung diem hom 13/08 lot toi tan luc chay that moi thay. Nay moi lan
# deploy phai qua bon cong doan may kiem, khong dua vao tri nho cua ai.
#
# Sau cong doan, hong mot cai la dung ngay:
#   1. Python bien dich duoc het           - bat loi cu phap, loi thut dong
#   2. JavaScript cua app doc duoc         - bat dau ngoac thieu, dau phay thua
#   3. Bo kiem thu tang khung xanh het     - bat loi tinh tien, dem, cat dong
#   4. Bo kiem thu phien ban bao gia       - bat bo dem so to bi vong -vN pha
#   5. Bo kiem thu tru diem tai quay       - bat tran diem, quy doi, cau bao loi
#   6. Khai bao man danh sach nap duoc     - bat typo kieu cot, thieu quyen
#   7. Moi the tren app deu bam duoc         - bat the chet, thieu nhanh dinh tuyen
#   8. app_bep.js khop voi cac phan bep/   - bat ai sua tay vao tep may sinh
#  10. Bo ca kiem hanh vi man ho so tt    - chay that chuoi bam tren DOM gia
#
# Cong doan 2 va 10 chay bang node, nen node la DIEU KIEN BAT BUOC va duoc
# kiem ngay dau script. Thieu node thi dung luon, khong chay tiep roi bao
# "duoc phep deploy" trong khi mot ca kiem bat buoc chua he chay.
#
# Cong doan 4 quan trong hon ve ngoai cua no: khai bao man nap duoc nghia la
# LoiKhaiBao khong bat duoc gi, tuc khong co man nao se vo luc nguoi dung mo.

set -e
cd "$(dirname "$0")"

echo "=============================================="
echo " CONG KIEM TRA TRUOC DEPLOY - Vagabond"
echo "=============================================="
echo ""

# NODE LA DIEU KIEN BAT BUOC, kiem NGAY DAU chu khong doi toi cong doan 10.
#
# Codex neu vong nam tren PR #211, va neu dung: truoc do cong doan 2 ghi "BO
# QUA neu khong co node" con cong doan 10 lai goi node thang duoi `set -e`.
# Nghia la may khong co node thi chay toi cong 10 moi vo, sau khi da in ra
# chin dong xanh - vua mat cong chay lai, vua de nguoi doc tuong chin cong
# doan kia da du dieu kien deploy.
#
# Bo ca kiem HANH VI la ca kiem BAT BUOC, khong duoc lang le bo qua roi bao
# "duoc phep deploy". Thieu node thi dung ngay tai day, va noi ro viec ke tiep.
if ! command -v node > /dev/null 2>&1; then
	echo "DUNG: may nay khong co node."
	echo ""
	echo "  Cong doan 2 (doc lai app_bep.js) va cong doan 10 (bo ca kiem hanh"
	echo "  vi man ho so thanh toan) deu chay bang node. Hai cong doan do la"
	echo "  bat buoc, khong duoc bo qua roi bao la du dieu kien deploy."
	echo ""
	echo "  Cai node roi chay lai:"
	echo "    Debian/Ubuntu   sudo apt-get install -y nodejs"
	echo "    macOS           brew install node"
	echo "  Kiem lai bang:  node --version"
	echo ""
	echo "  May chay CI cua GitHub co san node, nen day chi la viec cua may"
	echo "  dang ngoi. Chua cai duoc thi DUNG bam Deploy, doi CI xanh da."
	exit 1
fi
echo "Node: $(node --version). Du dieu kien chay cong doan 2 va 10."
echo ""

echo "[1/10] Bien dich Python..."
python3 -m compileall -q vagabond > /dev/null
echo "      xong, khong loi cu phap."

echo "[2/10] Doc lai JavaScript cua app..."
node --check vagabond/public/js/app_bep.js
echo "      xong, $(grep -c '' vagabond/public/js/app_bep.js) dong doc duoc."
# v622: trang khach (web_order) cung phai doc duoc. Ban dau ung-tuyen.js khai
# trung mot bien const trong cung ham: trinh duyet bo ca tep, trang trang tron,
# ma cong nay truoc day chi doc app_bep.js nen van xanh.
for f in vagabond/public/web_order/*.js; do node --check "$f"; done
echo "      va $(ls vagabond/public/web_order/*.js | wc -l | tr -d ' ') tep trang khach doc duoc."

echo "[3/10] Bo kiem thu tang khung..."
python3 vagabond/khung/kiem_thu/chay.py -im
echo "[3b/10] Chot chan tu dong (cong_cu/chot_chan.py)..."
python3 cong_cu/chot_chan.py

echo "[4/10] Bo kiem thu phien ban bao gia..."
python3 kiem_phien_ban.py

echo "[5/10] Bo kiem thu tru diem tai quay..."
python3 kiem_diem_otp.py

echo "[6/10] Nap thu khai bao cac man danh sach..."
python3 - <<'PY'
import sys
sys.path.insert(0, ".")
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung import ds
for ma in sorted(ds.NGUON_BANG):
	b = ds.lay_bang(ma)
	print("      %-4s %-22s %d cot, %d bo loc, tran %d"
		% (ma, b["ten"], len(b["cot"]), len(b["loc"]), b["tran"]))
PY

echo "[7/10] Kiem dinh tuyen: the nao cung phai bam duoc..."
python3 kiem_dinh_tuyen.py

echo "[8/10] Doi chieu bang duong dan ben JS voi danh muc ben Python..."
python3 sinh_duong.py --kiem

echo "[9/10] Doi chieu app_bep.js voi cac phan trong bep/..."
python3 dung_app_bep.py --kiem

# Cong doan 10 CHAY THAT chuoi bam tren man hinh, bang mot DOM gia viet tay.
# Chin cong doan tren chi doc ma nguon; rieng cong nay ban su kien nhu nguoi
# that go va bam. Codex neu tren PR #207: do chuoi trong ma nguon khong chung
# minh duoc hanh vi. May CI co node vi cong doan 2 da dung `node --check`.
echo "[10/10] Bo ca kiem HANH VI (DOM gia)..."
node vagabond/khung/kiem_thu/hanh_vi/thue_don_mua_227.js
node vagabond/khung/kiem_thu/hanh_vi/tai_khoan_dich_vu_252.js
node vagabond/khung/kiem_thu/hanh_vi/sua_pkt_tang.js
node vagabond/khung/kiem_thu/hanh_vi/doi_chieu_app_247.js
node vagabond/khung/kiem_thu/hanh_vi/combo_261.js
node vagabond/khung/kiem_thu/hanh_vi/kiem_ke_gia_von_547.js
node vagabond/khung/kiem_thu/hanh_vi/coc_app_247.js
node vagabond/khung/kiem_thu/hanh_vi/tham_chieu_tien_267.js
node vagabond/khung/kiem_thu/hanh_vi/chay.js
node vagabond/khung/kiem_thu/hanh_vi/ttnb_317.js
node vagabond/khung/kiem_thu/hanh_vi/kiem_ke_hom_nay_628.js
node vagabond/khung/kiem_thu/hanh_vi/quy_tien_mat_628.js
node vagabond/khung/kiem_thu/hanh_vi/ba_ca_bill_quay_628.js
# v631: diem ban tu nhan theo tai khoan, bang gia rieng NVH (09, 17, 63 that).
node vagabond/khung/kiem_thu/hanh_vi/diem_ban_631.js
# v513: man Tra ton kho (chip loc, sap xep, chi tiet ma) chay that tren DOM gia.
node vagabond/khung/kiem_thu/hanh_vi/tra_ton_513.js
# v515: them tai khoan nhan tien NCC ngay tren man Thanh toan truoc.
node vagabond/khung/kiem_thu/hanh_vi/stk_tai_cho_515.js
# #351: man Viec hom nay (Giao viec, Bo qua, Bao xong) chay that tren DOM gia.
node vagabond/khung/kiem_thu/hanh_vi/bang_sang_351.js
# #352: ma QR xuat hoa don tren bill ve tai may, khong phu thuoc mang ngoai.
node vagabond/khung/kiem_thu/hanh_vi/qr_xhd_bill_352.js
# v565: o tim nghiep vu, o ghim va viec gom nhom trong man phan he - chay
# that chuoi go va bam tren DOM gia (anh Viet 03/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/trang_chu_565.js
# v568: trang Cai dat Vagabond - chip tinh trang ket noi, the tom tat du lieu
# app tu ghi, o tim cai dat (anh Viet 04/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/cai_dat_568.js
# v571: o tim, chip nhom banh, chip trang thai tren trang /kiem-banh
# (anh Viet 04/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/kiem_banh_loc_571.js
# v571 Codex #437 F2: phieu doi no da thu du khong hien lai QR doi tien.
node vagabond/khung/kiem_thu/hanh_vi/phieu_doi_no_571.js
# v571 Codex #437 vong 11: bam lai sau khi mat phan hoi gui dung ma lan cu.
node vagabond/khung/kiem_thu/hanh_vi/khop_tay_lan_571.js
# v570: man Cai dat loi va API tren app - mo man, bat tat, go, doi khoa,
# nhom Zalo, luu chi gui o da doi; khoa bi mat khong xuong may.
node vagabond/khung/kiem_thu/hanh_vi/cai_dat_loi_570.js
# v596 Codex #480: roi man Cai dat loi khi con thay doi chua luu - nut nha va
# nut Back cua trinh duyet/Android cung hoi nhu nut ‹ (khung app that).
node vagabond/khung/kiem_thu/hanh_vi/cai_dat_roi_chua_luu_596.js
# v530: hop chon hoa don den sau muc ho so, o tim giu display:flex.
node vagabond/khung/kiem_thu/hanh_vi/hoa_don_sau_530.js
# #352: thanh bao hoa don dau vao chua thanh phieu mua tren Desk.
node vagabond/khung/kiem_thu/hanh_vi/cho_dung_352.js
# #358: may goi y Mon, nguoi chot Mon va he so; he so ghi vao Mon.
node vagabond/khung/kiem_thu/hanh_vi/go_tay_358.js
# v574: phien dang nhap bi day vang giua chung thi ve man dang nhap, khong bao
# "chua whitelist" (Loan Anh, man Cong no 05/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/phien_mat_574.js
# v575: gom hoa don cua nhieu phap nhan vao mot phieu de nghi thanh toan
# (Loan Anh, Oshima's va anh Vu Oshima 05/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/gom_chung_575.js
# v577: hop Khop tay dua moi giao dich chua noi; loi khong giao dich chi ke
# toan, bat dinh UNC (Loan Anh, Ms.Dung DNTT-26-10-00004 05/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/khop_tay_577.js
node vagabond/khung/kiem_thu/gia_lap_trang.js --bo-sao-ke
# v579 (#420): man Doi soat nha cung cap - loc, tai file xem truoc roi nhan,
# chi tiet ba lop, khoi doi soat tren Chi tiet don (anh Viet 06/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/doi_soat_vendor_579.js
# v641: doi soat tu dong qua hop thu doisoat@ - khoi hop thu, tien do sau buoc,
# chip duong vao, tai tay cho giam doc duyet, xac nhan (anh Viet 06/11/2026).
node vagabond/khung/kiem_thu/hanh_vi/doi_soat_hop_thu_641.js
# v582: goi chuc vu theo phan he, mot nguoi giu nhieu goi (anh Viet 06/10/2026).
node vagabond/khung/kiem_thu/hanh_vi/goi_nhieu_582.js
# v583: mot phep tim cho moi o tim (anh Viet 07/10/2026, ca De chocolatine mini).
node vagabond/khung/kiem_thu/hanh_vi/tim_583.js
# v586: trinh bien tap website theo the (Minh Vu de xuat), the Tiec co dang ky.
node vagabond/khung/kiem_thu/hanh_vi/bien_tap_586.js
# v1187: anh tai len trinh bien tap web duoc thu nho tren may truoc khi gui.
node vagabond/khung/kiem_thu/hanh_vi/anh_nho_1187.js
# v607: khoi Hang tang ly do chon san (mot nut luu) va khoi So du tra truoc
# tren don, ca tren man Chi tiet don Sales that.
node vagabond/khung/kiem_thu/hanh_vi/tang_tra_truoc_607.js
# #456: khoi nguoi mua khong co ma so thue Viet Nam tren man Chi tiet don Sales
node vagabond/khung/kiem_thu/hanh_vi/xhd_khong_mst_456.js
# APP-26-09-799: dinh uy nhiem chi o buoc xac nhan da chuyen tien gui dung duong dan.
node vagabond/khung/kiem_thu/hanh_vi/unc_app_518.js
node vagabond/khung/kiem_thu/hanh_vi/sinh_lai_523.js
node vagabond/khung/kiem_thu/hanh_vi/xem_truoc_tre_525.js
# v526: man hach toan truoc khi ghi so thang, chip Hoa don den sau.
node vagabond/khung/kiem_thu/hanh_vi/hach_toan_526.js
node vagabond/khung/kiem_thu/hanh_vi/noi_desk_526.js
# v533: tu luu phieu dang soan tren may (bao gia that, hop hoan tien don huy that).
node vagabond/khung/kiem_thu/hanh_vi/ban_soan_do_533.js
# v534 (#380): thanh cong cu danh sach chung, so hang tang, tab Tien da ve (man that).
node vagabond/khung/kiem_thu/hanh_vi/cong_cu_ds_534.js
node vagabond/khung/kiem_thu/hanh_vi/cong_no_ncc.js
node vagabond/khung/kiem_thu/hanh_vi/cong_no_tra_truoc_erp_549.js
node vagabond/khung/kiem_thu/hanh_vi/cong_no_phi_doi_tac_673.js
node vagabond/khung/kiem_thu/hanh_vi/cong_no_tra_truoc_erp_ban_nhap_549.js
node vagabond/khung/kiem_thu/hanh_vi/gom_mua_ban_nhap_646.js
node vagabond/khung/kiem_thu/hanh_vi/but_toan_doi_tk_552.js
# v550: tru kho tung mon va tru bu (chip, chip loc, man Hoa don chua tru kho, khoi Kho).
node vagabond/khung/kiem_thu/hanh_vi/tru_kho_bu_550.js
# Trang /kiem-banh: chuoi go o Huy. Codex doi tren PR #218 mot ca chay that
# chuoi bam - go - cho phan hoi - kiem so, chu khong do chuoi. Dat o day chu
# khong de chay tay: mot ca kiem khong nam trong cong la mot ca kiem se quen.
node vagabond/khung/kiem_thu/hanh_vi/kiem_banh.js
# Chay lai o hai mui gio doi nhau (UTC+14 va UTC-11): bat ca kiem nao lay ngay
# theo UTC trong khi trang lay ngay dia phuong. Codex bat tren PR #223: bo ca
# tung xanh o may UTC nhung hong 7/7 khi may o mui gio da sang ngay khac.
TZ=Pacific/Kiritimati node vagabond/khung/kiem_thu/hanh_vi/kiem_banh.js
TZ=Pacific/Pago_Pago node vagabond/khung/kiem_thu/hanh_vi/kiem_banh.js
# v677 Codex #596: bảng BTP (/btp) ghi ba ô Web nhận theo từng ngày, ngày refill theo đợt.
node vagabond/khung/kiem_thu/hanh_vi/btp_web_677.js
# Man tao lenh san xuat (#206, PR #215).
node vagabond/khung/kiem_thu/hanh_vi/kiem_san_xuat_206.js
node vagabond/khung/kiem_thu/hanh_vi/chay_san_xuat.js
node vagabond/khung/kiem_thu/hanh_vi/mac_dinh_phieu_sx.js

# Man "Nhan hang" dieu chuyen noi bo. Truoc 06/09/2026 man nay tu chon lo o
# trinh duyet va giau mat lo qua han, bep bi bao thieu hang trong khi kho con.
node vagabond/khung/kiem_thu/hanh_vi/chay_nhan_hang.js

echo ""
echo "=============================================="
echo " DAT HET tang khung. Duoc phep deploy."
echo "=============================================="
echo ""
echo " CON MOT CONG NUA, MAY NAY KHONG CHAY DUOC:"
echo " Neu lan sua nay cham toi GL Entry hoac Stock Ledger Entry thi"
echo " BAT BUOC chay bo kiem thu TICH HOP tren bench thu (CI bench-tich-hop.yml):"
echo ""
echo "   gh workflow run bench-tich-hop.yml --ref <nhanh>"
echo "   (#793: cua.chay tu choi site chua co vagabond_bench_thu=1, khong chay tren site that)"
echo ""
echo " Cong muoi cong doan o day chi chay PHEP THUAN. Ngay 21/08/2026 no"
echo " tra ve 0 trong khi ca tiem khong nhap kho duoc, vi ERPNext tu choi"
echo " cai ma minh dinh vao dong so cai. Chi bo kiem tich hop hoi duoc cau"
echo " do. Doc AGENTS.md muc 6."

node vagabond/khung/kiem_thu/hanh_vi/van_don_237.js

node vagabond/khung/kiem_thu/hanh_vi/thanh_vien_245.cjs
# v554: man So tay va bo ve nut/bang dung chung voi tro ly (so tay that tu thu muc so_tay).
node vagabond/khung/kiem_thu/hanh_vi/so_tay_554.js
# v558: nut mo khoa / dong khoa mot to tren man Khoa so (17-cai-dat.js that).
node vagabond/khung/kiem_thu/hanh_vi/mo_khoa_558.cjs
# v560: tem HACCP khong can lo (05-san-xuat.js that).
node vagabond/khung/kiem_thu/hanh_vi/tem_khong_lo_560.js
# v561: goi y va nho tai khoan chenh lech kiem ke (06-nhap-kho-kiem-ke.js that).
node vagabond/khung/kiem_thu/hanh_vi/goi_y_tk_561.js
# v564: man Bo ao mot ma (24-phantom.js that).
node vagabond/khung/kiem_thu/hanh_vi/bo_ao_564.js
# #482: man Gia von tam tinh (53-gia-von-tam.js that, du lieu dung bang phep may chu).
node vagabond/khung/kiem_thu/hanh_vi/gia_von_tam_482.js
# v610: bang Do tien co chip tai khoan va man Doi soat chuyen khoan (09 va 56 that,
# du lieu dung bang doi_soat_ck.dung_bang_do_tien).
node vagabond/khung/kiem_thu/hanh_vi/doi_soat_ck_610.js
# v611: man Thong tin dat ban (57-dat-ban.js that): loc, tim, Xac nhan, Huy, Khach da den.
node vagabond/khung/kiem_thu/hanh_vi/dat_ban_611.js
# v630: trang khach Dat ban kieu moi (www/dat-ban.html + dat-ban.js that): dai ngay, so khach, gio da qua, than gui.
node vagabond/khung/kiem_thu/hanh_vi/dat_ban_630.js
node vagabond/khung/kiem_thu/hanh_vi/tuyen_dung_622.js
node vagabond/khung/kiem_thu/hanh_vi/tuyen_dung_625.js
node vagabond/khung/kiem_thu/hanh_vi/ung_tuyen_625.js
node vagabond/khung/kiem_thu/hanh_vi/bien_tap_cau_hoi_625.js
# v644: thẻ Bánh của trình biên tập và nút Đưa lên web trên app.
node vagabond/khung/kiem_thu/hanh_vi/bien_tap_banh_644.js
node vagabond/khung/kiem_thu/hanh_vi/dua_len_web_644.js
node vagabond/khung/kiem_thu/hanh_vi/tuyen_dung_vue_625.mjs
# v645: muc Uu dai ban Vue kieu Tuyen dung: the anh, trang chi tiet, chep ma, nut dat banh.
node vagabond/khung/kiem_thu/hanh_vi/uu_dai_vue_645.mjs
# v645 ban 2: cong tac uu dai don dau tien tren web trong man Khuyen mai (13-khuyen-mai.js that).
node vagabond/khung/kiem_thu/hanh_vi/km_don_dau_645.js
# v645 đợt 4: đền bù trên màn Khuyến mãi, mã của khách trên màn tính tiền.
node vagabond/khung/kiem_thu/hanh_vi/km_den_bu_645.js
# v630: chan trang web dat banh ban Vue (chan-trang.js that, mount bang Vue that): mang xa hoi, cua hang, muc gap tren dien thoai, mien phi giao, chinh sach.
node vagabond/khung/kiem_thu/hanh_vi/chan_trang_630.mjs
# v630: banh thiet ke rieng. Tab Vue (thiet-ke-rieng.js that, Vue that): danh sach, size, dat coc, QR, hoi trang thai.
node vagabond/khung/kiem_thu/hanh_vi/thiet_ke_rieng_630.mjs
# v630: man Don dat truoc (63-don-dat-truoc.js that): thu tien mat, QR, ghi so, giao banh, huy.
node vagabond/khung/kiem_thu/hanh_vi/don_dat_truoc_630.js
# v630: banh si. Trang /banh-si Vue (si/app.js, si/kho-si.js that, Vue that): dang ky khong hien gia, dang nhap Zalo, dat, dat lai, QR, cong no.
node vagabond/khung/kiem_thu/hanh_vi/banh_si_630.mjs
# v630: man Don si web va Khach si web (64-banh-si.js that): giao hang, kiem tien, ghi so, huy, duyet, gia rieng, bep khong thay tien.
node vagabond/khung/kiem_thu/hanh_vi/banh_si_app_630.js
# v614: phan he Khach hang (58-crm.js that): hoi dong y o quay, danh sach goi, chien dich, hieu qua.
node vagabond/khung/kiem_thu/hanh_vi/crm_614.js
node vagabond/khung/kiem_thu/hanh_vi/goi_xe_greensm_612.js
# v1340: ghi cuốc xe đặt ở app của hãng: đọc ảnh, ghép đơn, chia cước, hỏi lại khi mã trùng.
node vagabond/khung/kiem_thu/hanh_vi/ghi_cuoc_xe_1340.js
node vagabond/khung/kiem_thu/hanh_vi/cuoc_xe_ban_nhap_1340.js
# v617: man Danh sach khach hang (tong tren du nhom, chip hang, o tim) va thanh buoc 1-2-3-4 (van don, don ban).
node vagabond/khung/kiem_thu/hanh_vi/khach_ds_617.js
# v618: man Hoa don hom nay cua quay (10-bill-quay.js that): the flex ghi huong, bien ngay khac, Bo loc.
node vagabond/khung/kiem_thu/hanh_vi/ds_hoa_don_618.js
# v619: tin Zalo mo thang dung phieu dieu chuyen tren man Hang chuyen ve kho toi (?mo=).
node vagabond/khung/kiem_thu/hanh_vi/hang_ve_kho_619.js
# v619 (Codex 4402066952): link tin Zalo qua man dang nhap van toi dung man, dung phieu.
node vagabond/khung/kiem_thu/hanh_vi/dang_nhap_giu_dich_619.js
# v619: chuong thong bao tren trang chu (59-chuong.js that), so do, hai the, mo dung man.
node vagabond/khung/kiem_thu/hanh_vi/chuong_619.js
# v621: man Tin Zalo tu dong (58-crm.js that): the kich ban, cong tac, cai dat, gui thu, tin da gui.
node vagabond/khung/kiem_thu/hanh_vi/zalo_kb_621.js
node vagabond/khung/kiem_thu/hanh_vi/mau_zalo_964.js
# v662: man Bai dang mang xa hoi (75-bai-dang.js that): lich, soan, tu luu, duyet, dang tay.
node vagabond/khung/kiem_thu/hanh_vi/bai_dang_662.js
# v668: man Mon di kem (78-mon-di-kem.js that): xem theo mon goc, chon nhieu dong duyet mot lan, sua cau, cai dat, muc giu, ket qua.
node vagabond/khung/kiem_thu/hanh_vi/mon_di_kem_668.js
# v668: goi y mua them tren trang /banh (kho-banh.js, kho-goi-ban.js, goi-y-mua.js that).
node vagabond/khung/kiem_thu/hanh_vi/goi_y_mua_668.mjs
# v671: Dac biet tuan nay theo dot (kho-banh.js, dac-biet-tuan.js that) va o Tim ma cu cua man Danh muc san pham (17-cai-dat.js that).
node vagabond/khung/kiem_thu/hanh_vi/dac_biet_tuan_671.mjs
node vagabond/khung/kiem_thu/hanh_vi/tim_ma_web_671.js
# v621: ma qua chao mung tai quay (13-khuyen-mai.js that): gan nguoi nhan, khong ap cho khach khac.
node vagabond/khung/kiem_thu/hanh_vi/qua_quay_621.js
# v621: trang thanh vien moi va qua chao mung tai quay (www/thanh-vien.html + thanh-vien.js that).
node vagabond/khung/kiem_thu/hanh_vi/thanh_vien_621.js
node vagabond/khung/kiem_thu/hanh_vi/thanh_vien_647.js
# v647: In QR tai ban theo khu, to in branding dan A4, chip So ban theo khu (66 + 09 that, khuon SVG that).
node vagabond/khung/kiem_thu/hanh_vi/qr_ban_khu_647.js
# v623: voucher danh cho thanh vien: phieu chuong trinh (13-khuyen-mai.js that) va trang thanh vien tu cap vao Vi qua.
node vagabond/khung/kiem_thu/hanh_vi/voucher_tv_623.js
# v626: phan he Tai chinh (61-tai-chinh.js that): khoa quyen, tong quan, tien hien co, dong tien, lai lo, ti le, cai dat so du.
node vagabond/khung/kiem_thu/hanh_vi/tai_chinh_626.js
