/* The Vagabond Patisserie - App nghiep vu (mobile). Built for ERPNext v16 portal. */

(function () {
'use strict';

/* App nghiep vu chi song tren ten mien app.*. Ten mien erp.* danh RIENG
   cho ban desktop (Desk cua ERPNext) - anh Viet chot 10/08/2026. Ai lo mo
   app bang erp.* thi day sang dung ten mien, giu nguyen duong dan va tham
   so de khong mat viec dang lam. */
try {
  var vgbHost = (location.hostname || '').toLowerCase();
  if (vgbHost.indexOf('erp.') === 0) {
    var vgbP = location.pathname || '/';
    /* erp.* vao trang goc thi vao thang ban desktop; con ai da go duong
       dan /bep thi day sang dung ten mien app.*, giu nguyen viec dang lam. */
    location.replace(
      (vgbP === '/' || vgbP === '')
        ? '/app'
        : 'https://' + vgbHost.replace(/^erp\./, 'app.') + vgbP + location.search + location.hash
    );
    return;
  }
} catch (eDom) { }

/* ---------- 1. CSS ---------- */
var CSS = `
.navbar,.web-footer,footer,.footer-logo-extension,#navbar-collapse,.page-header,.breadcrumb-container{display:none!important}
html,body{background:#eef0f5!important;margin:0!important;padding:0!important}
body{-webkit-text-size-adjust:100%;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif;color:#16181d}
/* v636 (anh Việt 03/11/2026, màn Đơn đặt trước trên máy Mac): chữ trong NÚT
   (chip lọc, ô đếm) vẽ ra một font khác hẳn chữ thường, đậm vỡ nét. Nút là
   phần tử biểu mẫu, trình duyệt cho nó bộ chữ riêng; Frappe chỉ trả lại
   font-family mà không trả font-variation-settings ("opsz" 24 đặt trên body).
   Cho nút và ô nhập nhận TRỌN bộ chữ của trang. Lớp và inline style vẫn
   đặt cỡ, độ đậm riêng như cũ vì thắng bộ chọn thẻ. */
button,input,select,textarea{font-family:inherit;font-style:inherit;font-stretch:inherit;font-variation-settings:inherit;font-optical-sizing:inherit;font-feature-settings:inherit;-webkit-font-smoothing:inherit}
.page_content,.container,main,section,article,#page-index{padding:0!important;margin:0!important;max-width:none!important;width:auto!important}
#vgb *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
#vgb{position:fixed;inset:0;display:flex;flex-direction:column;background:#eef0f5;overflow:hidden;z-index:9}
/* Công nợ NCC: hai hàng trạng thái/ngày cuộn ngang, không đẩy nút xử lý
   xuống dưới màn đầu khi có đủ năm trạng thái. */
[data-dscongcu="cnt"]>div:nth-child(-n+2){flex-wrap:nowrap!important;overflow-x:auto;padding:2px;min-width:0}
[data-dscongcu="cnt"] [data-dscc]{flex:0 0 auto;min-height:44px}
[data-dscongcu="cnt"] input{font-size:15px!important}
.vh{flex:0 0 auto;background:#50DBF2;color:#05323C;padding:calc(env(safe-area-inset-top,0px) + 10px) 8px 12px;display:flex;align-items:center;gap:4px;box-shadow:0 2px 8px rgba(0,0,0,.12)}
.vh b{flex:1;font-size:17px;font-weight:600;text-align:center;line-height:1.25;padding:0 4px}
.vh .ic{width:40px;height:40px;flex:0 0 40px;display:flex;align-items:center;justify-content:center;font-size:22px;border-radius:12px;cursor:pointer;background:transparent;border:0;color:#05323C}
.vh .ic:active{background:rgba(5,50,60,.10)}
#vgbTai .uii{display:inline-block}
#vgbTai.quay .uii{animation:vgbquay .8s linear infinite}
#vgbTai.quay{opacity:.6}
@keyframes vgbquay{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){#vgbTai.quay .uii{animation:none}}
.lgw{flex:1;background:#50DBF2;display:flex;align-items:center;justify-content:center;padding:24px 20px;overflow-y:auto}
.lgb{width:100%;max-width:360px;text-align:center}
.lgt{font-size:29px;font-weight:700;color:#05323C;line-height:1.15}
.lgs{font-size:14px;color:#05323C;opacity:.72;margin:4px 0 22px;letter-spacing:4px;text-transform:uppercase}
.lgo{width:78%;max-width:280px;display:block;margin:0 auto 26px;mix-blend-mode:multiply}
.lgc{background:#fff;border-radius:18px;padding:18px 16px 16px;box-shadow:0 10px 30px rgba(5,50,60,.20);text-align:left}
.lgl{font-size:12px;color:#0B7C93;font-weight:600;margin:0 0 6px}
.lgi{width:100%;border:1.5px solid #dfe3ea;border-radius:12px;padding:13px 12px;font-size:16px;outline:0;margin:0 0 14px;background:#fff;color:#16181d}
.lgi:focus{border-color:#0FB5CE;background:#E4F9FD}
.lge{color:#c0392b;font-size:13px;min-height:17px;margin:0 0 8px;line-height:1.35}
.lgf{color:#05323C;opacity:.7;font-size:12.5px;margin-top:18px;line-height:1.5}
.lgfp{text-align:center;font-size:13.5px;color:#0B7C93;font-weight:600;padding:12px 8px 2px;cursor:pointer;user-select:none}
.lgfp:active{color:#05323C}
button.lgfp{display:block;width:100%;min-height:44px;background:none;border:0;font-family:inherit;line-height:normal;margin:0}
#lgQLai{min-height:44px}
label.lgl{display:block}
.dn-t{font-size:20px;font-weight:700;color:#05323C;margin:0 0 6px}
.dn-m{font-size:14px;color:#3c4a52;line-height:1.5;margin:0 0 16px}
.vb{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px 12px 24px}
.vf{flex:0 0 auto;padding:10px 12px calc(env(safe-area-inset-bottom,8px) + 14px);background:#fff;border-top:1px solid #e3e6ee;box-shadow:0 -2px 10px rgba(0,0,0,.05)}
.btn{display:block;width:100%;border:0;border-radius:14px;padding:16px;font-size:17px;font-weight:600;background:#50DBF2;color:#05323C;cursor:pointer}
.btn:active{background:#2FC9E6}
.btn[disabled]{background:#c3c8d4;color:#fff}
.btn.gh{background:#fff;color:#0B7C93;border:1.5px solid #7FE5F6}
.btn.dg{background:#e04b4b}
.btn.gr{background:#12a150}
.row2{display:flex;gap:10px}.row2>*{flex:1}
/* Trinh soan Huong dan che bien (v302). O nhap co NHAN nam tren, vi bep
   truong go tren dien thoai va placeholder bien mat ngay khi go chu dau
   tien, luc do khong con biet o do la o gi nua. */
.hd-form{padding:12px 14px}
.hd-o{display:block;margin-bottom:10px}
.hd-o>span{display:block;font-size:12px;color:#8a8f9c;margin-bottom:4px;font-weight:600}
.hd-o .tin{width:100%;text-align:left;font-size:15px;padding:0 12px}
.hd-o .nt{width:100%;font-size:15px}
.hd-dong{padding:12px 14px;margin-bottom:9px}
.hd-so{font-size:12.5px;font-weight:700;color:#0b6bcb;margin-bottom:9px;display:flex;justify-content:space-between;align-items:center}
.hd-luoi{display:flex;flex-wrap:wrap;gap:8px}
.hd-luoi.hd-cuon{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch}
.hd-luoi.hd-cuon .hd-chip{flex:0 0 auto}
.hd-nguon{cursor:pointer;border-radius:10px}
.hd-nguon.on{background:#e6f6f4;box-shadow:inset 0 0 0 2px #1c8a8a}
.hd-luoi .hd-chip{min-height:44px;display:inline-flex;flex-direction:column;justify-content:center;align-items:flex-start;line-height:1.2;padding:8px 14px;font-size:14px}
.hd-phu{display:block;font-size:12.5px;opacity:.75;font-weight:500;margin-top:2px}
.hd-chip.hd-do,.hd-chip.hd-do.on{background:#fdeaea;border-color:#f1b5b0;color:#8c1d16}
.hd-luoi .hd-chip.hd-do.on{background:#d93a2f;border-color:#d93a2f;color:#fff}
.hd-chip.hd-vang.on{background:#ffe08a;border-color:#f2c94c;color:#5c4400}
.hd-chip.hd-xam.on{background:#5a6070;border-color:#5a6070;color:#fff}
html.ui-b .hd-luoi .hd-chip.hd-vang.on{background:#ffe08a;border-color:#f2c94c;color:#5c4400}
html.ui-b .hd-luoi .hd-chip.hd-do.on{background:#d93a2f;border-color:#d93a2f;color:#fff}
.hd-giai{font-size:13px;color:#5a6070;margin:-2px 0 7px;line-height:1.45}
.hd-gon{border-bottom:1px solid #eceef2}
.hd-gon:last-child{border-bottom:0}
.hd-gon-dau{display:flex;align-items:center;gap:10px;min-height:48px;cursor:pointer;padding:4px 0}
.hd-gon-ten{flex:1 1 45%;font-size:14px;font-weight:600;color:#2b2f38;line-height:1.3}
.hd-gon-tom{flex:1 1 55%;text-align:right;font-size:14px;font-weight:600;color:#0b6bcb;line-height:1.3}
.hd-gon-tom.hd-chua{color:#8a5a00}
.hd-gon-tom.hd-trong{color:#8a8f9c;font-weight:500}
.hd-gon-mui{flex:0 0 auto;font-size:14px;color:#8a8f9c;width:16px;text-align:center}
.hd-gon-than{padding:2px 0 12px}
.hd-khac{margin-top:10px;width:100%;min-height:44px;font-size:15px;text-align:left!important;padding:0 12px!important;box-sizing:border-box}
.hd-canh{background:#fff4e5;color:#7a4a00;border-radius:10px;padding:10px 12px;font-size:13.5px;line-height:1.5;margin-bottom:12px}
.hd-cu{font-size:13px;color:#8a8f9c;line-height:1.5;margin:4px 6px 12px}
.hd-xoa{border:0;background:#fdeaea;color:#b3261e;border-radius:7px;width:28px;height:28px;font-size:15px;cursor:pointer;line-height:1}
.hd-bang{margin-bottom:0}
/* Nut mo Huong dan che bien tren the cong thuc. Doc them o 26-cong-thuc.js */
.ct-hd{border:0;background:#eef7ff;color:#0b6bcb;border-radius:8px;padding:6px 10px;font-size:12.5px;font-weight:600;cursor:pointer;white-space:nowrap;line-height:1}
.ct-hd.chua{background:#fff4e5;color:#8a5a00}
.ct-hd.lech{background:#fdeaea;color:#b3261e}
/* Nut huy mot phieu xuat NVL cua tiec (v303). Do vi no dao nguoc but
   toan da vao so cai, khong phai mot thao tac nhe. */
.tc-huy{border:0;background:#fdeaea;color:#b3261e;border-radius:7px;padding:5px 9px;font-size:12px;font-weight:600;cursor:pointer;margin-top:6px;line-height:1}
/* display:block la CO Y, dung xoa. Bootstrap cua Frappe dat
   .card{display:flex;flex-direction:column} tren TOAN BO trang. Hau qua:
   moi the inline nam truc tiep trong .card (<b>, <i>, <span>) bi trinh
   duyet BLOCKIFY thanh flex item, tuc chiem tron mot dong.

   Do la ly do that cua loi "chu dam bi xuong dong" anh Viet bao ngay
   24/08/2026. Bon quy tac .kq b / .nbs b / .nbc b / .vxr .t b deu KHONG
   dinh gi toi cac man do - di tim o day la di lac.

   Va vi sao khong sua bang ".card > b{display:inline}": khong an. Blockify
   doi gia tri TINH TOAN cua display tren flex item, ghi de moi thu minh
   khai. Phai chan tu goc, tuc dung de .card la flex container nua.

   An toan: ung dung chua bao gio dua vao .card la flex. 17 cho that su
   can flex hay grid deu khai bang inline style, ma inline style thang
   quy tac lop, nen chung khong he suy suyen. Xem them ham kmHangChip trong
   13-khuyen-mai.js: hai phien truoc da gap dung cai bay nay va tung
   nguoi tu boc mot lop div rieng de tranh. Nay chan mot lan cho tat ca. */
.card{display:block;background:#fff;border-radius:16px;margin-bottom:12px;overflow:hidden;box-shadow:0 1px 3px rgba(20,25,40,.07);flex-direction:row}
/* v617 (anh Việt 28/10/2026, ảnh màn Danh sách khách hàng): flex-direction:row
   ở trên cũng là CÓ Ý. Bootstrap còn để lại flex-direction:column, nên thẻ nào
   khai inline display:flex mà không ghi hướng (hàng tab Vận đơn, ô Đang xem và
   Chi tiêu của Danh sách khách hàng) bị xếp DỌC từng dòng một. Trả về mặc định
   của CSS là hàng ngang; thẻ cần cột đã tự khai flex-direction:column inline. */
.fld{display:flex;align-items:center;gap:12px;padding:14px 14px;border-bottom:1px solid #f0f2f6;cursor:pointer;background:#fff}
.fld:last-child{border-bottom:0}
.fld:active{background:#f6f8fc}
.fld .fi{width:38px;height:38px;flex:0 0 38px;border-radius:11px;background:#E4F9FD;display:flex;align-items:center;justify-content:center;font-size:19px}
.fld .ft{flex:1;min-width:0}
.fld .fl{font-size:12px;color:#8a8f9c;margin-bottom:3px}
.fld .fv{font-size:16px;font-weight:600;color:#16181d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fld .fv.ph{color:#b3b8c4;font-weight:400}
.fld .fc,.li .fc{color:#c3c8d4;font-size:20px;flex:0 0 auto}
.hub{display:flex;align-items:center;gap:13px;padding:16px 14px;border-bottom:1px solid #f0f2f6;cursor:pointer;background:#fff;text-decoration:none;color:inherit}
.hub:last-child{border-bottom:0}.hub:active{background:#f6f8fc}
.hub .hi,.li .hi{width:44px;height:44px;flex:0 0 44px;border-radius:13px;display:flex;align-items:center;justify-content:center;font-size:23px;background:#E4F9FD}
.hub .ht{flex:1;min-width:0}
.hub .h1{font-size:16px;font-weight:600;margin-bottom:2px}
.hub .h2{font-size:13px;color:#8a8f9c;line-height:1.35}
.hub.chon{background:#E4F9FD}
.hub.chon:active{background:#DBF6FB}
/* O nhap tien nam trong mot dong danh sach. .tin la o toan man cao 52px,
   rong 100% va can giua, nen khong phu hop cho hang .hub tren dien thoai. */
.otd{margin-top:8px;text-align:left}
.otd .lb{font-size:11.5px;color:#8a8f9c;font-weight:600;margin-bottom:4px;text-transform:uppercase;letter-spacing:.3px;display:block}
.otd .ow{display:flex;align-items:center;border:1.5px solid #dfe3ec;border-radius:12px;background:#fff;height:44px;overflow:hidden;transition:border-color .12s}
.otd .ow:focus-within{border-color:#0FB5CE;background:#F7FDFF}
.otd .ow input{flex:1 1 auto;min-width:0;width:100%;border:0;outline:0;background:transparent;height:100%;padding:0 8px 0 11px;font-family:inherit;font-size:17px;font-weight:700;color:#16181d;text-align:right;-webkit-appearance:none;appearance:none}
.otd .ow .dv{flex:0 0 auto;padding:0 11px 0 0;font-size:14px;font-weight:600;color:#8a8f9c}
.otd.lech .ow{border-color:#f59e0b;background:#fffbeb}
.otd .gy{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}
.otd .gy span{border:1px solid #dfe3ec;border-radius:8px;padding:5px 10px;font-size:12.5px;font-weight:600;color:#0B7C93;background:#fff;cursor:pointer;line-height:1;min-height:28px;display:flex;align-items:center}
.otd .gy span:active{background:#E4F9FD;border-color:#7FE5F6}
.bdg{background:#e04b4b;color:#fff;font-size:12px;font-weight:700;min-width:22px;height:22px;border-radius:11px;padding:0 7px;display:flex;align-items:center;justify-content:center}
.bdg.g{background:#12a150}
.chips{display:flex;gap:8px;overflow-x:auto;padding:2px 0 10px;-webkit-overflow-scrolling:touch}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;border:1px solid #dfe3ec;background:#fff;color:#4a5061;border-radius:999px;padding:9px 15px;font-size:14px;white-space:nowrap;cursor:pointer;font-weight:500;max-width:100%;box-sizing:border-box}
/* v700 (Codex #631 UI105): nhãn dài hơn cả hàng thì xuống dòng trong chip, không bị thẻ cha cắt. Chip vừa hàng giữ một dòng. */
.chip{white-space:normal;overflow-wrap:anywhere}
.chip:focus-visible{outline:2px solid #0B7C93;outline-offset:2px}
/* v952: chip lọc gom một hàng (locGon, phần 15). */
.lcg{width:100%;min-width:0}
.lcg-h{display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0;align-items:center}
.lcg-c{display:contents}
#vgb .posc.lcg-n,.sh .posc.lcg-n,html.ui-b .posc.lcg-n{flex:0 0 auto;display:inline-flex;align-items:center;gap:6px;min-height:44px;max-width:260px;padding:0 12px!important;border:1.5px solid #d7dce5;border-radius:999px;background:#fff;color:#374151;font-family:inherit;font-size:14px;font-weight:600;cursor:pointer;white-space:nowrap!important}
#vgb .posc.lcg-n.posc-on,.sh .posc.lcg-n.posc-on{background:#0d9488;border-color:#0d9488;color:#fff;font-weight:800}
.posc.lcg-x{flex:0 0 auto;display:inline-flex;align-items:center;gap:5px;min-height:44px;padding:0 12px!important;border:1.5px solid #f0b4a8!important;border-radius:999px;background:#fff!important;color:#b42318!important;font-family:inherit;font-size:14px;font-weight:700;cursor:pointer;white-space:nowrap!important}
/* v1163: dấu X xoá chữ trong mọi ô tìm (oTimPhai, oTimBam phần 15 nhận đúng các ô này). */
:root{--o-x:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23475467' stroke-width='2.4' stroke-linecap='round'%3E%3Cpath d='M6 6l12 12M18 6L6 18'/%3E%3C/svg%3E")}
input[type=search]::-webkit-search-cancel-button{-webkit-appearance:none;display:none}
input:is([data-otim],[type=search],[placeholder*="Tìm"],[placeholder*="tìm"],[placeholder^="Gõ tên"],[id$="Tim"])[placeholder]:not(:placeholder-shown):not([data-oso]):not([data-cdtim]):not(:disabled):not(:read-only){padding-right:44px!important;background-image:var(--o-kinh,none),var(--o-x)!important;background-repeat:no-repeat!important;background-position:14px center,right 13px center!important;background-size:20px 20px,18px 18px!important}
.lcg-t{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lcg-m{flex:none;transition:transform .15s}
.lcg-cap{flex:0 0 auto;display:inline-flex;align-items:stretch}
#vgb .lcg-cap .posc.lcg-n,.sh .lcg-cap .posc.lcg-n,html.ui-b .lcg-cap .posc.lcg-n{border-top-right-radius:0!important;border-bottom-right-radius:0!important;border-right:0!important;padding-right:8px!important}
.lcg-dx{flex:none;width:44px;min-height:44px;margin:0;padding:0;display:inline-flex;align-items:center;justify-content:center;border:1.5px solid #0d9488;border-left:1px solid rgba(255,255,255,.55);border-radius:0 999px 999px 0;background:#0d9488;color:#fff;cursor:pointer}
html.ui-b .lcg-dx{background:var(--ui-ink,#0d9488);border-color:var(--ui-ink,#0d9488);border-left-color:rgba(255,255,255,.35)}
#vgb .posc.lcg-l,html.ui-b .posc.lcg-l{flex:0 0 auto;display:inline-flex;align-items:center;gap:6px;min-height:44px;max-width:220px;padding:0 12px!important;border:1.5px dashed #98a2b3;border-radius:999px;background:#fff;color:#0b2a33;font-family:inherit;font-size:14px;font-weight:600;cursor:pointer;white-space:nowrap!important}
#vgb .posc.lcg-l.dang,html.ui-b .posc.lcg-l.dang{border-style:solid;border-color:#0d9488;color:#0f766e;font-weight:800}
.sh .lcg-l{display:none!important}
.loc-kieu{display:flex;flex-direction:row;gap:8px;padding:10px 14px 4px}
.loc-kieu button{flex:1;min-width:0;min-height:44px;margin:0;padding:6px 8px;border:1.5px solid #d7dce5;border-radius:12px;background:#fff;color:#374151;font:inherit;font-size:14px;font-weight:600;cursor:pointer}
.loc-kieu button[aria-pressed=true]{border-color:#0d9488;background:#e6f6f4;color:#0f766e;font-weight:800}
.loc-o{flex:none;width:24px;height:24px;border:1.5px solid #98a2b3;border-radius:7px;display:inline-flex;align-items:center;justify-content:center;background:#fff;color:#fff}
.shi.on .loc-o{background:#0d9488;border-color:#0d9488}
.loc-chan{display:flex;flex-direction:row;gap:9px;padding:10px 14px calc(env(safe-area-inset-bottom,0px) + 12px);border-top:1px solid #e3e6ea}
.loc-chan .btn{flex:1;margin:0;min-height:48px}
.loc-d{display:flex;flex-direction:row;align-items:stretch;border-bottom:1px solid #eef0f3}
.loc-ten{flex:1;min-width:0;min-height:56px;margin:0;padding:9px 16px;border:0;background:none;text-align:left;font:inherit;color:#1d2939;cursor:pointer}
.loc-ten b{display:block;font-size:15.5px}
.loc-ten span{display:block;font-size:13px;color:#667085;margin-top:2px;overflow-wrap:anywhere}
.loc-sua{flex:none;min-width:64px;min-height:44px;margin:0;padding:0 18px 0 8px;border:0;background:none;color:#0B7C93;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.loc-tick{display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;margin-top:8px;font-size:14.5px;line-height:1.4;color:#1d2939;cursor:pointer}
.loc-tick input{flex:none;width:22px;height:22px;margin:0}
.lcg-n[aria-expanded=true]{outline:2px solid #0B7C93;outline-offset:-2px}
.lcg-n[aria-expanded=true] .lcg-m{transform:rotate(180deg)}
.lcg-o{margin-top:9px;padding-top:11px;border-top:1px solid #e3e6ea}
.lcg-o[hidden]{display:none!important}
.lcg-o>div:not(.lcg-tu),.lcg-o .cuon-ngang,.lcg-o .chips{flex-wrap:wrap!important;overflow:visible!important}
.lcg-o .chips,.lcg-o .cuon-ngang{padding:0!important;margin:0!important}
.chip.on{background:#50DBF2;border-color:#50DBF2;color:#05323C}
.srch{display:flex;align-items:center;gap:9px;background:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px;box-shadow:0 1px 3px rgba(20,25,40,.07)}
.srch input{flex:1;border:0;outline:0;font-size:16px;background:transparent;min-width:0}
.lst{background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 1px 3px rgba(20,25,40,.07)}
.li{display:flex;align-items:center;gap:12px;padding:14px;border-bottom:1px solid #f0f2f6;cursor:pointer}
.li:last-child{border-bottom:0}.li:active{background:#f6f8fc}
.li .lt{flex:1;min-width:0}
.li .l1{font-size:15.5px;font-weight:600;margin-bottom:3px;line-height:1.3}
.li .l2{font-size:12.5px;color:#8a8f9c}
.ck{width:26px;height:26px;flex:0 0 26px;border-radius:8px;border:2px solid #cfd4e0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:15px;font-weight:700}
.ck.on{background:#50DBF2;border-color:#50DBF2;color:#05323C}
.emp{text-align:center;padding:56px 20px;color:#a0a6b4}
.emp .e1{font-size:52px;margin-bottom:12px;opacity:.5}
.emp .e2{font-size:14.5px}
.fab{position:absolute;right:16px;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);width:58px;height:58px;border-radius:29px;background:#50DBF2;color:#05323C;border:0;font-size:32px;line-height:1;box-shadow:0 6px 18px rgba(11,124,147,.45);cursor:pointer;display:flex;align-items:center;justify-content:center}
.sh{position:fixed;inset:0;background:rgba(15,18,28,.45);z-index:99;display:flex;flex-direction:column;justify-content:flex-end}
.shb{background:#fff;border-radius:20px 20px 0 0;max-height:88%;display:flex;flex-direction:column;overflow:hidden}
.shh{padding:14px 16px;border-bottom:1px solid #eef0f5;display:flex;flex-direction:row;align-items:center;gap:10px}
.shh b{flex:1;font-size:16.5px}
.shh .x{font-size:26px;color:#9aa0ae;cursor:pointer;line-height:1;padding:0 4px}
.shl{overflow-y:auto;-webkit-overflow-scrolling:touch;padding-bottom:calc(env(safe-area-inset-bottom,0px) + 8px)}
.shi{padding:15px 16px;border-bottom:1px solid #f4f6fa;font-size:16px;cursor:pointer;display:flex;flex-direction:row;align-items:center;gap:10px}
.colo .shic{flex:none!important;width:38px!important;min-width:38px;display:inline-flex;justify-content:center}
.shi:active{background:#f6f8fc}
.shi.on{color:#0B7C93;font-weight:600}
.ic1{background:#fff;border-radius:16px;margin-bottom:12px;box-shadow:0 1px 3px rgba(20,25,40,.07);overflow:hidden}
.ic1 .ih{display:flex;align-items:flex-start;gap:10px;padding:13px 12px 11px 14px}
.ic1 .n{width:24px;height:24px;flex:0 0 24px;border-radius:8px;background:#0B7C93;color:#fff;font-size:12.5px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:1px}
.ic1 .in{flex:1;min-width:0;font-size:15.5px;font-weight:600;line-height:1.35}
.ic1 .ig{font-size:12px;color:#8a8f9c;margin-top:3px}
.ic1 .im3{width:44px;height:44px;flex:0 0 44px;border-radius:11px;object-fit:cover;background:#E4F9FD}
.ic1 .im3p{display:flex;align-items:center;justify-content:center;font-size:19px;color:#0B7C93}
/* Anh mon dung duoc o moi khung, khong rieng trong the .ic1. Anh Viet
   29/08/2026: danh muc lenh san xuat va ke hoach san xuat phai co anh mon
   di kem ten mon cho de nhan dang. */
.imm{width:40px;height:40px;flex:0 0 40px;border-radius:10px;object-fit:cover;background:#E4F9FD}
.immp{display:flex;align-items:center;justify-content:center;font-size:18px;color:#0B7C93}
.ic1 .del{width:30px;height:30px;flex:0 0 30px;border-radius:50%;background:#fdecec;color:#e0342f;font-size:18px;font-weight:700;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;margin-top:-1px}
.ic1 .del:active{background:#f7cfcf}
.stk{display:flex;background:#f6f8fc;border-top:1px solid #eef1f7;border-bottom:1px solid #eef1f7}
.stk>div{flex:1 1 0;min-width:0;padding:8px;text-align:center;border-right:1px solid #e6eaf3}
.stk>div:last-child{border-right:0}
.stk .s1{font-size:10.5px;color:#8a8f9c;margin-bottom:2px}
.stk .s2{font-size:13.5px;font-weight:600;line-height:1.3;word-break:break-word}
.qw{display:flex;flex-direction:row;align-items:center;gap:10px;padding:12px 14px}
.qw .lb{font-size:12px;color:#8a8f9c;margin-bottom:6px}
.qr{display:flex;gap:9px;align-items:center}
.stp{display:flex;align-items:center;border:1.5px solid #dfe3ec;border-radius:12px;background:#fff;flex:1 1 auto;min-width:0}
.stp button{width:44px;height:50px;border:0;background:#f6f8fc;font-size:24px;line-height:1;color:#0B7C93;cursor:pointer;flex:0 0 44px;padding:0}
.stp button:first-child{border-radius:10px 0 0 10px}
.stp button:last-child{border-radius:0 10px 10px 0}
.stp button:active{background:#DBF6FB}
.stp input{flex:1 1 auto;width:100%;min-width:0;border:0;outline:0;text-align:center;font-size:21px;font-weight:700;height:50px;background:#fff;margin:0;-webkit-appearance:none;appearance:none}
.stp input::-webkit-outer-spin-button,.stp input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.uom{border:1.5px solid #dfe3ec;border-radius:12px;height:53px;padding:0 17px;font-size:15px;font-weight:600;background-color:#fff;background-image:linear-gradient(45deg,transparent 50%,#0B7C93 50%),linear-gradient(135deg,#0B7C93 50%,transparent 50%);background-position:calc(100% - 14px) 25px,calc(100% - 10px) 25px;background-size:4px 4px,4px 4px;background-repeat:no-repeat;flex:0 0 96px;width:96px;color:#16181d;text-align:center;text-align-last:center;-webkit-appearance:none;appearance:none}
.tw{padding:0 14px 12px}
.tw .lb{font-size:12px;color:#8a8f9c;margin-bottom:6px}
.tin{width:100%;border:1.5px solid #dfe3ec;border-radius:12px;height:52px;font-size:20px;font-weight:700;text-align:center;background:#fff;color:#16181d;outline:0;font-family:inherit}
.tin:focus{border-color:#0FB5CE}
/* v617: ô TÌM dùng lại lớp .tin (ô nhập số tiền: chữ 20px đậm căn giữa), nên
   chữ gợi ý to quá khổ và bị cắt (ảnh anh Việt 28/10/2026). Ô tìm thì chữ
   thường, căn trái, vừa một dòng. */
.tin[type=search],.tin.tim{font-size:15.5px;font-weight:500;text-align:left;padding:0 14px;height:46px}
.tin[type=search]::placeholder,.tin.tim::placeholder{color:#98a2b3;font-weight:400}
/* v617: hàng cuộn ngang (chip lọc, tab) không lộ thanh cuộn xám bên dưới. */
.cuon-ngang{display:flex;gap:7px;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;padding:2px 0}
.cuon-ngang::-webkit-scrollbar{display:none}
/* v819: chip trong hàng cuộn ngang của khuôn danh sách giữ một dòng, không co. */
.ds-cuon>*{flex:0 0 auto!important;white-space:nowrap!important;max-width:none!important}
/* v617: thanh tiến độ kiểu bước 1-2-3-4 dùng chung (hàm veBuoc ở 15-khuon-danh-sach.js). */
.buoc{display:flex;align-items:flex-start;margin:6px 0 4px}
.buoc .b{flex:1 1 0;display:flex;flex-direction:column;align-items:center;position:relative;min-width:0}
.buoc .b:before{content:'';position:absolute;top:15px;right:50%;width:100%;height:3px;background:#e4e7ec}
.buoc .b:first-child:before{display:none}
.buoc .b.lien:before{background:#12a150}
.buoc .so{width:32px;height:32px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:800;background:#fff;border:2px solid #d0d5dd;color:#98a2b3;position:relative;z-index:1}
.buoc .xong .so{background:#12a150;border-color:#12a150;color:#fff}
.buoc .dang .so{background:#0B7C93;border-color:#0B7C93;color:#fff;box-shadow:0 0 0 4px #d5f5fb}
.buoc .loi .so{background:#d92d20;border-color:#d92d20;color:#fff}
.buoc .t{font-size:13px;line-height:1.3;color:#667085;text-align:center;margin-top:6px;padding:0 2px;overflow-wrap:anywhere}
.buoc .dang .t{color:#0B7C93;font-weight:700}
.buoc .xong .t{color:#027a48}
.buoc .loi .t{color:#b42318;font-weight:700}
.buoc .n{font-size:13px;font-weight:800;color:#344054;margin-top:2px}
/* v1097: màn Đơn hàng. Máy tính chia hai cột, đơn đang xem đứng yên bên phải khi cuộn danh sách. */
.sdd-so{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.sdd-nut{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:8px}
.sdd-nut>button{padding:0 6px!important;white-space:normal!important;line-height:1.2}
.sdd-nut>button:last-child:nth-child(odd){grid-column:1/-1}
/* Dòng báo trễ thẳng lề và cách đều các thẻ. */
.sdd-tong{font-size:14px;color:#475467;line-height:1.5;margin-top:8px}
.sdd-tien{display:flex;flex-flow:row wrap;align-items:center;justify-content:space-between;gap:0 16px;min-height:44px;margin-bottom:-6px}
.sdd-sap{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:14px 16px 0;padding:4px;border-radius:14px;background:#e4e9ee}
html.ui-b .sdd-sap{margin:4px 0 0}
.sdd-sap>button{margin:0;min-width:0;min-height:44px;padding:4px 3px;border:0;border-radius:11px;background:none;color:#344054;font:inherit;font-size:14px;font-weight:700;line-height:1.25;cursor:pointer}
.sdd-sap>button.on{background:#fff;color:#0b2a33;box-shadow:0 1px 4px rgba(16,24,40,.18)}
.sdd-tre{box-sizing:border-box;width:calc(100% - 32px)!important;margin:12px 16px}
html.ui-b .sdd-tre{width:100%!important;margin:0 0 12px}
@media (max-width:1000px){#sddCt{display:none}}
@media (min-width:1001px){.sdd-so{grid-template-columns:repeat(6,minmax(0,1fr))}
.sdd-tong{display:flex;align-items:center;justify-content:space-between;gap:16px}
.sdd-tien{flex:none}
.sdd-sap{max-width:660px}
.sdd-hai{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:16px;margin:0 16px;align-items:start}
html.ui-b .sdd-hai{margin:0}
.sdd-hai #sddDs .card{margin-left:0!important;margin-right:0!important}
#sddCt{position:sticky;top:8px;margin-top:40px;max-height:calc(100vh - 210px);overflow:auto;background:#f8fafc;border-radius:22px;padding:16px;box-shadow:0 6px 20px rgba(20,40,60,.08)}
#sddCt:empty:before{content:'Bấm một đơn bên trái để xem giao hàng, món và tiền ở đây.';display:block;padding:40px 12px;text-align:center;font-size:14.5px;color:#475467}}
/* v617: chip có ảnh (thẻ hạng thành viên): ảnh và chữ cùng một trục, ảnh
   cao vừa chữ, không để chữ đậm to đè ảnh nhỏ. */
.chip-anh{display:inline-flex;align-items:center;gap:7px}
.chip-anh img{height:18px;width:29px;border-radius:3px;object-fit:cover;flex:none;background:#fff}
.tch{display:flex;gap:7px;overflow-x:auto;padding-top:9px}
.tch::-webkit-scrollbar{display:none}
.tch span{flex:0 0 auto;border:1px solid #dfe3ec;border-radius:9px;padding:8px 13px;font-size:14px;background:#fff;cursor:pointer;font-weight:600;color:#4a5061}
.tch span.on{background:#50DBF2;color:#05323C;border-color:#50DBF2}
.nt{width:100%;border:1.5px solid #dfe3ec;border-radius:12px;padding:12px;font-size:15px;font-family:inherit;outline:0;resize:none;background:#fff}
.nt:focus{border-color:#0FB5CE}
.sec{font-size:12.5px;font-weight:700;color:#8a8f9c;text-transform:uppercase;letter-spacing:.4px;margin:4px 2px 8px}
.kv{display:flex;justify-content:space-between;gap:14px;padding:12px 14px;border-bottom:1px solid #f2f4f8;font-size:15px}
.kv:last-child{border-bottom:0}
.kv b{font-weight:600;text-align:right;flex:1}
.kv span{color:#8a8f9c;flex:0 0 auto}
.tot{display:flex;justify-content:space-between;padding:15px 14px;background:#E4F9FD;font-size:17px;font-weight:700;color:#0B7C93}
.att{display:flex;gap:10px;flex-wrap:wrap;padding:12px 14px}
.att .ph,.att img{width:76px;height:76px;border-radius:12px;object-fit:cover}
.att .ph{border:2px dashed #cfd6e4;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#8a8f9c;font-size:11px;gap:2px;cursor:pointer;background:#fafbfe}
/* O tep dinh kem dung chung. Anh Viet 24/08/2026: *"moi thumbnail cua file
   dinh kem bat buoc phai co mot nut 'X' o goc"*. Truoc do co man phai cham
   vao chinh o anh moi go duoc, khong ai doan ra; co man khong go duoc gi ca
   nen dinh nham mot to la phai huy ca phieu lam lai. */
.otp{position:relative;display:inline-block;flex:0 0 auto}
.otp img,.otp .tt{display:block;border-radius:10px;object-fit:cover;border:1.5px solid #d1d5db;background:#f9fafb}
.otp .tt{display:flex;align-items:center;justify-content:center;color:#6b7280}
.otp .xo{position:absolute;top:-7px;right:-7px;width:22px;height:22px;border-radius:50%;background:#c0392b;color:#fff;border:2px solid #fff;font-size:13px;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.28);z-index:2;font-weight:700}
.otp .xo:active{background:#8f2a20}
.otp .nh{margin-top:3px;font-size:10.5px;color:#6b7280;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center}
.amt{font-size:19px;font-weight:700;color:#16181d}
.st{font-size:11.5px;font-weight:700;padding:4px 9px;border-radius:7px;display:inline-block}
.st.w{background:#fff4e0;color:#c07800}.st.b{background:#E4F9FD;color:#0B7C93}
.st.g{background:#e4f7ec;color:#0d8a45}.st.r{background:#fdeaea;color:#c93a3a}
.st.n{background:#eef0f3;color:#6b7280}
.tst{position:fixed;left:50%;transform:translateX(-50%);bottom:96px;background:#23262f;color:#fff;padding:13px 20px;border-radius:12px;font-size:14.5px;z-index:200;max-width:88%;text-align:center;box-shadow:0 6px 20px rgba(0,0,0,.3);white-space:pre-line}
.ld{position:fixed;inset:0;background:rgba(238,240,245,.75);z-index:150;display:flex;align-items:center;justify-content:center}
.ld i{width:38px;height:38px;border:3.5px solid #cdd5e6;border-top-color:#0FB5CE;border-radius:50%;animation:sp .8s linear infinite;display:block}
.ld .ldt{display:flex;flex-direction:column;align-items:center;gap:12px;width:min(320px,calc(100vw - 48px));box-sizing:border-box;padding:22px 20px;border-radius:18px;background:#fff;box-shadow:0 10px 30px rgba(20,30,60,.18);text-align:center;color:#20242e}
.ld .ldt b{font-size:17px;line-height:1.4}
.ld .ldt span{font-size:14px;line-height:1.5;color:#4b5563}
.ld .ldt progress{width:100%;height:8px;accent-color:#0f766e}
.li .im{width:46px;height:46px;flex:0 0 46px;border-radius:11px;object-fit:cover;background:#E4F9FD}

/* ---------- O tick tron cho cac man co chon nhieu dong ----------

   Anh Viet review giao dien 30/08/2026: nut tick cu "nhin rat tho, lech
   truc doc so voi hinh anh va text, dang lam vo layout cua the mon".
   Dung ca ba diem: no von la mot the .chip, tuc mot vien thuoc bo goc deo
   chu ☐, nen cao thap tuy kieu chu cua may va khong bao gio thang hang
   voi anh mon.

   Nay dung <input type=checkbox> THAT roi ghi de appearance. Input that
   thi vung bam dung chuan cua he dieu hanh, trinh doc man hinh doc duoc,
   va khong an theo co chu. flex:0 0 24px de ten mon dai may dong cung
   khong bop meo duoc no.

   Mau khi tich lay #0B7C93 chu KHONG lay #50DBF2 cua thanh tieu de: dau
   tick mau trang tren nen #50DBF2 gan nhu khong doc duoc. #0B7C93 la mau
   dam cua chinh bang mau app, dang dung cho o anh va bieu tuong. */
.tik{appearance:none;-webkit-appearance:none;-moz-appearance:none;
  width:24px;height:24px;flex:0 0 24px;margin:0;border-radius:50%;
  border:2px solid #cbd5e1;background-color:#fff;cursor:pointer;
  transition:background-color .18s ease,border-color .18s ease,transform .12s ease}
.tik:checked{background-color:#0B7C93;border-color:#0B7C93;
  background-image:url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23ffffff' stroke-width='3.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4.5 12.6l5.2 5.2L19.5 7.2'/%3E%3C/svg%3E");
  background-size:66%;background-position:center;background-repeat:no-repeat}
.tik:active{transform:scale(.92)}

/* O go so nam ngay trong bang bon cot cua man Ke hoach san xuat. */
.khsx-o{width:100%;height:30px;line-height:30px;text-align:center;font-size:14.5px;
  font-weight:600;padding:0 4px;border:1px solid #cfd6e4;border-radius:7px;
  background:#fff;color:#1b2030}
.khsx-o:focus{outline:none;border-color:#0B7C93;box-shadow:0 0 0 2px rgba(11,124,147,.14)}

/* Phan xo ra duoi mot the: nam NGOAI hang flex cua .li de hang do giu
   duoc luat cua he thong thiet ke, khong phai boc them mot lop flex tay
   roi tu dat lai align-items. */
.khsx-the{background:#fff;border-bottom:1px solid #f0f2f6}
.khsx-the .li{border-bottom:0}
.khsx-than{padding:0 14px 12px}

/* Chip NOI cua mot lenh san xuat: phieu YCSX nao, can ngay nao, giao ve
   dau. Anh Viet 30/08/2026: "nhin vao thi khong ro lenh nao voi lenh nao
   la dung cho phieu YCSX, ngay can banh".

   Khong dung .chip san co vi .chip la nut BAM DUOC, cao 38px, nam trong
   hang cuon ngang. Cai o day chi de DOC, nam duoi ten mon, nen nho hon va
   xuong dong duoc. Dat mau nhat de khong tranh mat voi ten mon. */
.noi{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}
.noi i{font-style:normal;font-size:11.5px;font-weight:600;line-height:1;
  padding:4px 8px;border-radius:999px;background:#eef2f7;color:#4a5061;
  border:1px solid #e2e8f0;max-width:100%;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.noi i.d{background:#fff4e0;color:#9a6200;border-color:#f4e0b8}
.noi i.q{background:#fdeaea;color:#b3261e;border-color:#f5c2c0}

/* The GOP nhieu lenh cung mot mon. Hang cha van la .li nguyen ban, phan
   xo ra nam ngoai hang do y nhu .khsx-the. */
.lgop{background:#fff;border-bottom:1px solid #f0f2f6}
.lgop .li{border-bottom:0}
.lgop .lcon{padding:0 14px 10px}
.lgop .lcon .li{border:1px solid #eef0f4;border-radius:12px;margin-bottom:8px;
  padding:11px 12px;background:#fbfcfe}
.lgop .lcon .li:last-child{margin-bottom:0}
.lsl{flex:0 0 auto;font-size:11.5px;font-weight:700;color:#0B7C93;
  background:#E4F9FD;border-radius:999px;padding:4px 9px;line-height:1}

/* Nut hoan thanh nam ngay tren hang danh sach: bep bam mot phat la ra o
   nhap so, khong phai mo phieu ra roi moi bam. Anh Viet 30/08/2026, mot
   ngay bep nhap 40-50 phieu. */
.lok{flex:0 0 auto;width:40px;height:40px;border-radius:12px;border:0;
  background:#e4f7ec;color:#0d8a45;font-size:19px;cursor:pointer;
  display:flex;align-items:center;justify-content:center}
.lok:active{transform:scale(.93)}
.lok[disabled]{background:#f2f4f7;color:#c3c8d1;cursor:default}
/* v649 the lenh san xuat: anh, noi dung, nut. So luong va trang thai xuong
   mot dong rieng duoi ten; ten toi da hai dong; ma lenh mot dong. */
.li.lm{align-items:flex-start}
.li.lm .lok{align-self:center;width:44px;height:44px}
.li.lm .l1{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:break-word}
.li.lm .l2{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.li.lm .lso{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin-top:6px}
.li.lm .lsq{font-size:14.5px;font-weight:700;color:#16181d;white-space:nowrap}
.li.lm .noi i{max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* Chip goi y so lan truoc, nam ngay duoi o nhap so luc hoan tat. Bam mot
   cai la con so vao o. Anh Viet 31/08/2026: "bep hay lam chan me".

   Cao 30px, thap hon .chip that (38px), vi day khong phai bo loc man hinh
   ma la mot goi y phu; de cao bang nhau thi no tranh mat voi hai o nhap. */
.goiy{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}
.goiy i{font-style:normal;font-size:12.5px;font-weight:600;line-height:1;
  padding:8px 11px;border-radius:999px;background:#E4F9FD;color:#0B7C93;
  border:1px solid #7FE5F6;cursor:pointer}
.goiy i:active{transform:scale(.96)}
.li .imp{display:flex;align-items:center;justify-content:center;font-size:20px;color:#0B7C93}
.sbtn{flex:0 0 auto;width:38px;height:38px;border-radius:11px;border:0;background:#E4F9FD;color:#0B7C93;font-size:19px;cursor:pointer;display:flex;align-items:center;justify-content:center}
.scan{position:fixed;inset:0;background:#000;z-index:300;display:flex;flex-direction:column}
.scan video{flex:1;width:100%;height:100%;object-fit:cover}
.scw{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:78%;max-width:330px;height:150px;border:3px solid #50DBF2;border-radius:16px;box-shadow:0 0 0 2000px rgba(0,0,0,.45)}
.sct{position:absolute;left:0;right:0;top:calc(50% + 96px);text-align:center;color:#fff;font-size:15px;text-shadow:0 1px 3px #000}
.scx{position:absolute;left:16px;right:16px;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);height:52px;border:0;border-radius:14px;background:#fff;color:#16181d;font-size:16px;font-weight:600;z-index:2}
.scl{position:absolute;left:16px;right:16px;bottom:calc(env(safe-area-inset-bottom,0px) + 84px);text-align:center;color:#fff;font-size:15px;font-weight:600;line-height:1.35;text-shadow:0 1px 3px #000;z-index:2}
.selw{background:#E4F9FD;border:1px solid #7FE5F6;border-radius:13px;padding:10px 12px;margin-bottom:12px}
.selh{font-size:12px;font-weight:700;color:#0B7C93;letter-spacing:.6px;text-transform:uppercase;margin-bottom:8px}
.sell{display:flex;flex-wrap:wrap;gap:6px}
.selc{background:#fff;border:1px solid #7FE5F6;border-radius:999px;padding:6px 9px 6px 11px;font-size:13px;color:#05323C;display:flex;align-items:center;gap:7px;max-width:100%}
.selc span{color:#0B7C93;font-size:17px;font-weight:700;line-height:1}
.kbar{display:flex;gap:8px;padding:10px 14px 2px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.kbar::-webkit-scrollbar{display:none}
.kpg{padding:12px 14px 14px}
.kpt{font-size:12.5px;color:#0B7C93;font-weight:700;margin-bottom:7px}
.kpb{height:9px;border-radius:5px;background:#E4F9FD;overflow:hidden}
.kpb i{display:block;height:100%;background:#0FB5CE;border-radius:5px;transition:width .25s}
.kc{display:flex;align-items:center;gap:12px;padding:13px 14px;border-bottom:1px solid #f0f2f6;background:#fff;cursor:pointer}
.kc:last-child{border-bottom:0}
.kc:active{background:#f6f8fc}
.ktk{width:36px;height:36px;flex:0 0 36px;border-radius:11px;border:2px solid #cfd6e4;color:transparent;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:700;background:#fff}
.kc.on .ktk{background:#12a150;border-color:#12a150;color:#fff}
.kc.on .kn{text-decoration:line-through;color:#9aa0ad}
.kb{flex:1;min-width:0}
.kn{font-size:15.5px;font-weight:600;line-height:1.3}
.kd{font-size:12.5px;color:#8a8f9c;margin-top:4px;line-height:1.5}
.kq{text-align:right;flex:0 0 auto;min-width:52px}
.kq b{font-size:22px;font-weight:800;color:#05323C;display:block;line-height:1}
.kq small{font-size:11.5px;color:#8a8f9c}
.kwn{margin:10px 14px 0;background:#fff4e0;border:1px solid #f0d4a0;border-radius:12px;padding:11px 13px;font-size:13px;color:#8a5a00;line-height:1.45}
.rcvh{background:#E4F9FD;border:1px solid #7FE5F6;border-radius:13px;padding:11px 13px;margin-bottom:12px;font-size:13px;color:#0B7C93;line-height:1.5}
/* So nhan banh dau ngay (v289). Mot dong mot mon: hinh, ten, day o so
   (ton dau + tung dot), va cot tong dang co ben phai. */
.nbs{display:flex;gap:9px;margin:0 14px 12px}
.nbs>div{flex:1;background:#f6f8fc;border:1.5px solid #dfe3ec;border-radius:13px;padding:11px 8px;text-align:center}
.nbs b{display:block;font-size:21px;font-weight:800;color:#05323C;line-height:1.1}
.nbs i{display:block;font-style:normal;font-size:11.5px;color:#8a8f9c;margin-top:3px}
.nbw{margin:0 14px 12px;background:#fff4e0;border:1px solid #f0d4a0;border-radius:12px;padding:11px 13px;font-size:12.5px;color:#8a5a00;line-height:1.5}
.nbw.ok{background:#E4F9FD;border-color:#7FE5F6;color:#0B7C93}
.nbb{margin:0 14px}
.nbr{display:flex;gap:11px;align-items:flex-start;background:#fff;border:1.5px solid #eceff5;border-radius:14px;padding:11px 12px;margin-bottom:9px}
.nbr img{width:42px;height:42px;object-fit:cover;border-radius:10px;flex:none;border:1px solid #e5e7eb}
.nbi{width:42px;height:42px;flex:none;border-radius:10px;background:#f6f8fc;display:flex;align-items:center;justify-content:center;font-size:20px}
.nbo{display:flex;align-items:center;width:106px;height:46px;border:1.5px solid #dfe3ec;border-radius:12px;background:#fff;padding:0 8px 0 4px}
.nbo:focus-within{border-color:#0FB5CE;outline:3px solid rgba(15,181,206,.28);outline-offset:0}
.nbt{flex:1;min-width:0}
.nbt .n1{font-size:14.5px;font-weight:600;color:#05323C;line-height:1.35}
.nbt .n2{font-size:11.5px;color:#a0a6b4;margin-top:2px}
.nbl{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.nbd{display:inline-flex;flex-direction:column;align-items:center;background:#f6f8fc;border:1.5px solid #dfe3ec;border-radius:10px;padding:5px 9px;cursor:pointer;min-width:52px}
.nbd.t{background:#E4F9FD;border-color:#7FE5F6}
.nbd i{font-style:normal;font-size:10.5px;color:#8a8f9c;line-height:1}
.nbd b{font-size:16px;font-weight:800;color:#05323C;line-height:1.25;margin-top:2px}
.nbd.t b{color:#0B7C93}
.nbg{display:inline-flex;align-items:center;font-size:11.5px;color:#a0a6b4;background:#fafbfd;border:1px dashed #dfe3ec;border-radius:10px;padding:0 9px;cursor:pointer}
.nbc{flex:0 0 auto;text-align:right;min-width:56px;position:relative}
.nbc b{display:block;font-size:22px;font-weight:800;color:#05323C;line-height:1}
.nbc i{display:block;font-style:normal;font-size:10.5px;color:#8a8f9c;margin-top:3px}
.nbx{display:inline-block;margin-top:7px;font-size:13px;color:#c3c8d4;cursor:pointer;padding:2px 6px}
.uml{flex:0 0 78px;height:50px;border:1.5px solid #dfe3ec;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600;color:#4a5061;background:#f6f8fc;text-align:center;line-height:1.15;padding:0 4px;word-break:break-word}
.kku{margin-bottom:11px}
.kkuf{font-size:11.5px;color:#8a8f9c;margin-top:4px;padding-left:2px}
.kkuh{font-size:12.5px;color:#0B7C93;background:#E4F9FD;border:1px solid #7FE5F6;border-radius:12px;padding:10px 12px;margin-bottom:13px;line-height:1.5}
.kkut{display:flex;align-items:center;justify-content:space-between;background:#f6f8fc;border:1.5px solid #dfe3ec;border-radius:12px;padding:11px 13px;font-size:14px;font-weight:600;color:#4a5061;margin-top:2px}
.kkut b{font-size:20px;font-weight:800;color:#05323C;margin-left:auto;margin-right:6px}
.kkpk{color:#0B7C93;font-weight:600;cursor:pointer;line-height:1.45}
.kkpk b{color:#05323C;font-weight:800}
.rok{width:32px;height:32px;flex:0 0 32px;border-radius:50%;border:2px solid #cfd6e4;color:transparent;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:700;background:#fff;cursor:pointer;margin-top:-1px}
.ic1.ok .rok{background:#12a150;border-color:#12a150;color:#fff}
/* v694: vòng Đã đếm có nhãn chữ, vùng chạm 44 điểm (vòng 32 điểm nằm trong). */
.rokw{flex:0 0 auto;min-width:56px;min-height:44px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer;margin-top:-4px}
.rokw .rok{margin-top:0}
.rokl{font-size:13px;line-height:1.1;color:#5a6070;white-space:nowrap}
.ic1.ok .rokl{color:#12a150;font-weight:600}
.ic1.ok{box-shadow:0 0 0 2px #12a150}
/* Nút thêm/bỏ món trên màn tạo lệnh sản xuất (#206): bấm nhiều lần trên
   điện thoại nên phải đủ 44 điểm (AGENTS.md mục 13); .rok gốc 32 điểm là
   dấu tick chỉ để nhìn. Chữ luôn hiện, không trong suốt như .rok gốc. */
.rok.rk44{width:44px;height:44px;flex:0 0 44px;font-size:24px;color:#0B7C93;border-color:#b9c3d6}
.ic1.zero .in{color:#9aa0ad;text-decoration:line-through}
.lbw{color:#c07800}.hw{padding:0 14px 12px}.hl{font-size:12px;color:#8a8f9c;margin-bottom:6px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;line-height:1.35}.hbd{font-size:11px;font-weight:700;color:#0B7C93;background:#E4F9FD;border-radius:6px;padding:2px 7px;white-space:nowrap}.hin{display:flex;align-items:center;justify-content:space-between;width:100%;max-width:100%;min-width:0;-webkit-appearance:none;appearance:none;border:1.5px solid #dfe3ec;border-radius:12px;height:48px;padding:0 12px;font-size:16px;font-weight:600;text-align:left;background:#fff;color:#16181d;outline:0;font-family:inherit}.hin::-webkit-date-and-time-value{text-align:left;margin:0;padding:0;min-width:0;flex:1 1 auto}.hin::-webkit-calendar-picker-indicator{opacity:.85;margin:0;padding:0;flex:0 0 auto;cursor:pointer;width:22px;height:22px}input.hin[type="date"]{cursor:pointer;height:48px;min-height:48px;box-sizing:border-box}input.hin[type="date"]:hover{border-color:#0FB5CE}.hin.ed{border-color:#0FB5CE;background:#f4fdff}.hn{font-size:11px;color:#9aa0ad;margin-top:5px;line-height:1.4}.hn.ed{color:#0B7C93;font-weight:600}
.mno{display:inline-block;background:#fff4e0;color:#c07800;font-size:11px;font-weight:700;padding:3px 8px;border-radius:8px}
.mtem{border:1px solid #dfe3ea;border-radius:12px;padding:12px 12px 10px;background:#fff;margin:2px 0 6px}
.mtem .t1{font-size:16px;font-weight:800;color:#05323C;line-height:1.25;margin-bottom:6px}
.mtem .t2{font-size:12px;color:#4a5261;line-height:1.6}
.mtem .bq{display:inline-block;border:1.5px solid #05323C;border-radius:6px;font-size:11px;font-weight:800;color:#05323C;padding:2px 8px;margin-top:7px}
.mtem .bcd{margin-top:9px;text-align:center;font-size:13px;font-weight:700;letter-spacing:2px;color:#05323C;border-top:1px dashed #dfe3ea;padding-top:8px}
@keyframes sp{to{transform:rotate(360deg)}}
.kkl{margin:8px 0 2px;border-radius:10px;padding:8px 11px;font-size:12.5px;font-weight:700;line-height:1.4}
.kkl.up{background:#e4f7ec;color:#0d8a45}
.kkl.dn{background:#fdeaea;color:#c93a3a}
.kkl.eq{background:#eef0f3;color:#6b7280}
.kkq{font-size:12px;color:#8a8f9c;padding:2px 2px 10px;line-height:1.45;text-align:center}
.kkq b{color:#05323C}
.kkcx{display:block;width:100%;background:0;border:0;font-size:12.5px;color:#c93a3a;font-weight:700;padding:10px 0 2px;cursor:pointer}
.kkbig{display:block;width:100%;border:0;border-radius:14px;padding:15px;font-size:17px;font-weight:800;background:#05323C;color:#fff;margin:0 0 12px;cursor:pointer}
.kkbig:active{background:#0B7C93}
`;
var st = document.createElement('style'); st.id = 'vgbcss'; st.textContent = CSS; document.head.appendChild(st);
function keepCss() { if (st.parentNode !== document.head || document.head.lastElementChild !== st) document.head.appendChild(st); }
window.addEventListener('load', keepCss); setTimeout(keepCss, 800); setTimeout(keepCss, 2500);
var mt = document.querySelector('meta[name=viewport]');
if (!mt) { mt = document.createElement('meta'); mt.name = 'viewport'; document.head.appendChild(mt); }
mt.content = 'width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover,user-scalable=no';

/* ---------- 2. Helpers ---------- */
var COMPANY = 'CÔNG TY TNHH PATISSERIE VAGABOND';
var root = document.getElementById('vgb');
if (!root) { root = document.createElement('div'); root.id = 'vgb'; document.body.appendChild(root); }

function h(s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
var VN = { 'Draft': 'Nháp', 'Pending': 'Chờ xử lý', 'Partially Ordered': 'Xử lý một phần', 'Partially Received': 'Giao một phần', 'Ordered': 'Đã đặt', 'Received': 'Đã nhận', 'Cancelled': 'Đã huỷ', 'Stopped': 'Đã dừng', 'Issued': 'Đã xuất', 'Transferred': 'Đã chuyển', 'Manufactured': 'Đã sản xuất' };
function vnSt(x) { return VN[x] || x || ''; }
function money(n) { return (Math.round(n || 0)).toLocaleString('vi-VN'); }
function num(n) { var v = Math.round((n || 0) * 1000) / 1000; return v.toLocaleString('vi-VN'); }

/* ---------- So can dong, viet sao cho bep khong doc nham ----------

   num() dung dau phay lam dau thap phan theo loi Viet Nam, nen 242.486
   gram hien ra thanh "242,486". Ngay 29/08/2026 bep doc con so do thanh
   242 nghin gram, tuc 242 ky ca phe nuoc, va bao la may tinh sai. So thi
   dung, chi cach viet la bay.

   Nen o day KHONG bao gio de dau thap phan cho don vi can dong:
     duoi 1000    lam tron so nguyen   -> "242 g"
     tu 1000 tro len  doi sang kg/lit  -> "9,34 kg"
   Don vi dem duoc (Mon, Cai, Chiec) khong doi gi, van dung num().

   DUNG go lai ham nay thanh num(): khong con dau thap phan thi ca so
   "9.336" moi doc duoc dut khoat la chin nghin ba tram, chu khong con
   lan sang chin phay ba. */
/* Khung anh mon. Mon chua co anh thi ve o banh cho khoi lech hang. */
function anhMon(url) {
  return url ? '<img class="imm" src="' + h(url) + '" loading="lazy" alt="">'
    : '<div class="imm immp">🍰</div>';
}

/* v1047: ảnh món trong bảng chọn chỉ hiện 36 điểm mà app tải ảnh gốc (25/12/2026: 282 ảnh,
   86 MB). Máy chủ làm sẵn bản nhỏ (vagabond/anh_nho.py), bảng dưới đây là {ảnh gốc: ảnh nhỏ}.
   Chưa có bản nhỏ thì trả ảnh gốc, không đoán đường dẫn. */
var ANH_NHO = {}, ANH_NHO_LUC = 0, ANH_NHO_CHO = null;
function anhNho(url) {
  return Object.prototype.hasOwnProperty.call(ANH_NHO, url) ? ANH_NHO[url] : (url || '');
}
/* Thẻ ảnh 36 điểm cho dòng chọn. Bản nhỏ bị dọn khi món đổi ảnh trong lúc máy còn nhớ bảng cũ thì
   ảnh tự quay về bản gốc (Codex #1022). */
function anhNhoThe(url) {
  var nho = anhNho(url);
  return '<img src="' + h(nho) + '"' + (nho !== url ? ' data-goc="' + h(url) + '" onerror="this.onerror=null;this.src=this.getAttribute(\'data-goc\')"' : '') +
    ' style="width:36px;height:36px;object-fit:cover;border-radius:8px;flex:none;border:1px solid #e5e7eb" loading="lazy">';
}
function anhNhoTai() {
  if (ANH_NHO_CHO) return ANH_NHO_CHO;
  if (ANH_NHO_LUC && Date.now() - ANH_NHO_LUC < 1800000) return Promise.resolve();
  ANH_NHO_CHO = api('vagabond.anh_nho.ds', {}).then(function (m) { ANH_NHO = m || {}; }, function () { })
    .then(function () { ANH_NHO_LUC = Date.now(); ANH_NHO_CHO = null; });
  return ANH_NHO_CHO;
}

function kl(v, dvt) {
  var d = String(dvt || '').trim().toLowerCase();
  var doi = { 'gram': 'kg', 'g': 'kg', 'gam': 'kg', 'gr': 'kg', 'kilogram': null,
    'ml': 'lít', 'millilitre': 'lít', 'milliliter': 'lít', 'mililit': 'lít' };
  var n = Number(v) || 0;
  if (!(d in doi) || !doi[d]) return num(n) + (dvt ? ' ' + dvt : '');
  if (Math.abs(n) >= 1000) {
    return (Math.round(n / 10) / 100).toLocaleString('vi-VN') + ' ' + doi[d];
  }
  return Math.round(n).toLocaleString('vi-VN') + ' ' + (doi[d] === 'lít' ? 'ml' : 'g');
}

/* ---------- Ô nhập tiền: dấu chấm hàng nghìn khi đang gõ ----------

Anh Việt 20/08/2026: *"khi user gõ số phải tự động có dấu phân cách hàng
nghìn (dấu chấm). Không chỉ làm ở màn này, hãy viết một hàm format dùng
chung để áp dụng cho mọi ô input số tiền trên App."*

Ba điều phải cẩn thận, và điều thứ ba là chỗ nguy nhất:

MỘT. Ô có dấu chấm thì KHÔNG dùng được type="number" nữa: trình duyệt coi
"2.000.000" là chuỗi không hợp lệ và trả về value rỗng. Nên ô tiền chuyển
sang type="text" cộng inputmode="numeric" - bàn phím số vẫn bật lên trên
điện thoại, mà giá trị thì đọc được.

HAI. Không đụng tới ô SỐ LƯỢNG, ô mm căn tem, ô phần trăm. Những ô đó có số
lẻ và có số âm, chấm vào là hỏng. Vì vậy hàm này chỉ áp cho ô nào TỰ KHAI
lớp `tien`, chứ không quét tất cả input số trên trang.

BA. Mọi chỗ ĐỌC ô tiền phải đọc qua `soTien()`. Đọc thẳng bằng Number() thì
"2.000.000" ra NaN, và một ô tiền ra NaN thì phiếu lưu xuống số 0 mà không
báo gì cả. Bộ kiểm có một ca soi đúng chuyện này. */

function soTien(v) {
  /* Nhận cả phần tử DOM lẫn chuỗi. Bỏ mọi thứ không phải chữ số, kể cả
     dấu chấm mình vừa chèn vào, dấu cách, và chữ "đ" người ta gõ thêm. */
  if (v && v.nodeType === 1) v = v.value;
  var s = String(v == null ? '' : v).replace(/[^0-9-]/g, '');
  if (s === '' || s === '-') return 0;
  return Number(s) || 0;
}

function tienChuoi(v) {
  var n = soTien(v);
  return n ? n.toLocaleString('vi-VN') : '';
}

/* Đặt lại giá trị đã chấm, GIỮ NGUYÊN vị trí con trỏ.

   Không giữ con trỏ thì mỗi lần gõ một chữ số con trỏ nhảy về cuối, và
   người ta không sửa được chữ số ở giữa. Cách giữ: đếm xem bên trái con trỏ
   có bao nhiêu CHỮ SỐ, rồi sau khi chấm lại thì đặt con trỏ sau đúng chừng
   ấy chữ số. Đếm chữ số chứ không đếm ký tự, vì số dấu chấm đã đổi. */
function tienGo(el) {
  if (!el) return;
  var cu = el.value || '';
  var vt = el.selectionStart == null ? cu.length : el.selectionStart;
  var soTruoc = (cu.slice(0, vt).match(/[0-9]/g) || []).length;
  var moi = tienChuoi(cu);
  if (moi === cu) return;
  el.value = moi;
  if (el.selectionStart == null) return;
  var dem = 0, i = 0;
  for (; i < moi.length && dem < soTruoc; i++) {
    if (moi[i] >= '0' && moi[i] <= '9') dem++;
  }
  try { el.setSelectionRange(i, i); } catch (e) { }
}

/* Ô SỐ LƯỢNG (anh Việt 23/12/2026: ô ghi "24000" cạnh chữ "48.000" là khó đọc, dễ gõ dư
   một số 0). Khác ô tiền ở chỗ có số lẻ: dấu chấm ngăn hàng nghìn, dấu phẩy là số lẻ, y như
   `num()`. Khai `data-sl="1"` (nhận số lẻ) hoặc `data-sl="nguyen"`; máy tự chấm khi gõ.
   Vẽ giá trị bằng `slChuoi()`, đọc lại bằng `slDoc()`. */
function slDoc(v) {
  var s = String(v == null ? '' : v).replace(/\s/g, '');
  if (s === '') return null;
  if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.');
  else if (/^[1-9]\d{0,2}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
  return /^(\d+\.?\d*|\.\d+)$/.test(s) ? Number(s) : NaN;
}
function slCham(s) {
  var p = s.split(',');
  p[0] = p[0].replace(/^0+(?=\d)/, '').replace(/\B(?=(\d{3})+$)/g, '.');
  return p.length > 1 ? p[0] + ',' + p.slice(1).join('') : p[0];
}
function slChuoi(n) {
  if (n == null || n === '' || isNaN(n)) return '';
  return slCham(String(Math.round(Number(n) * 1000) / 1000).replace('.', ','));
}
function slGo(el, kieu) {
  var cu = String(el.value || ''), truoc = el.__vung ? el.__vung[2] : el.__sl == null ? String(el.defaultValue || '') : el.__sl;
  var vt = el.selectionStart == null ? cu.length : el.selectionStart, nguyen = el.getAttribute('data-sl') === 'nguyen';
  var dan = /Paste|Drop|Replacement/.test(kieu || '');
  /* Có chữ lạ thì để nguyên cho màn báo viền đỏ, không lặng lẽ bỏ chữ. */
  if (/[^\d.,\s]/.test(cu)) { el.__sl = cu; return; }
  var s = cu, them = cu.length - truoc.length, x = osoTach(truoc, cu, el.__vung, vt);
  el.__vung = null;
  if (nguyen) s = s.replace(/[^\d]/g, '');
  /* Bàn phím điện thoại tiếng Anh chỉ có dấu chấm: chấm vừa GÕ là số lẻ, vì dấu ngăn hàng
     nghìn luôn do máy chèn. Dán cả cụm thì đoán theo cách viết. */
  else if (!dan && them === 1 && s.charAt(vt - 1) === '.') s = (s.slice(0, vt - 1).replace(/\./g, '') + ',' + s.slice(vt).replace(/\./g, ''));
  /* Bộ gõ vừa soạn xong, hoặc thêm cả cụm vào số đã chấm: "1.234" thêm "56" là 123.456, không phải 1,23456. */
  else if (x[3] && (/Composition/.test(kieu || '') || ((dan || them > 1) && /\d/.test(x[0] + x[2])))) s = x[0].replace(/\./g, '') + (dan ? osoCum(x[1], nguyen) : x[1].replace('.', ',')) + x[2].replace(/\./g, '');
  else if ((dan || them > 1) && s.indexOf(',') < 0 && !isNaN(slDoc(s))) s = String(slDoc(s) == null ? '' : slDoc(s)).replace('.', ',');
  else s = s.replace(/[.\s]/g, '');
  var dau = s.indexOf(',');
  if (dau >= 0) s = s.slice(0, dau + 1) + s.slice(dau + 1).replace(/,/g, '');
  var moi = slCham(s), dem = (cu.slice(0, vt).match(/[\d,]/g) || []).length - /^0*(?=\d)|^/.exec(s)[0].length;
  if (!nguyen && !dan && them === 1 && cu.charAt(vt - 1) === '.') dem++;
  el.__sl = moi;
  if (moi === cu) return;
  var cuoi = vt >= cu.length;
  el.value = moi;
  if (el.selectionStart == null) return;
  var i = 0;
  if (cuoi) i = moi.length;
  else for (var d = 0; i < moi.length && d < dem; i++) if (moi.charAt(i) !== '.') d++;
  try { el.setSelectionRange(i, i); } catch (e) { }
}

/* MỌI Ô SỐ CÓ DẤU NGĂN CÁCH, LÀM Ở LÕI (v1087, anh Việt 27/12/2026: "ghi vào lõi phần mềm đi để số thì
   luôn luôn phải có dấu ngăn cách ở mọi ô điền").

   Khai `data-oso="1"` (có số lẻ, có thể có số âm) hoặc `data-oso="tien"` (tiền, số đếm, chỉ số nguyên).
   Cả hai nhận số âm (mốc chốt số dư thấu chi); ô không nhận số âm thì khai thêm `min="0"`.
   Người dùng THẤY "26.500", "7,5"; mã của màn đọc và gán `o.value` vẫn là số thường "26500", "7.5".
   Nhờ vậy không màn nào phải tự chấm hay tự gỡ dấu, và Number(o.value) không bao giờ ra NaN hay sai nghìn lần.

   Ô type="number" lọt vào trang từ bất kỳ đâu cũng tự thành ô này. Ô là dãy chữ số chứ không phải con số
   (điện thoại, mã xác nhận, số tài khoản, mã số thuế, năm, toạ độ) khai `data-khong-ngan="lý do"`.
   Ca thu_o_so_1085 chặn ô số mới chưa khai. */
var OSO_GOC = typeof HTMLInputElement === 'undefined' ? null : Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
var OSO_NHOM = /^-?[1-9]\d{0,2}(\.\d{3})+$/;
/* Số do MÃ đưa vào (máy chủ trả, màn gán) thành số thường. Chấm là số lẻ, trừ ô tiền đã chấm sẵn "26.500". */
function osoTuMa(v, kieu) {
  var s = String(v == null ? '' : v).trim();
  if (kieu === 'tien') s = s.replace(/[^\d.,-]/g, '');
  if (s === '' || s === '-') return '';
  if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.');
  else if ((kieu === 'tien' && OSO_NHOM.test(s)) || /\..*\./.test(s)) s = s.replace(/\./g, '');
  if (!/^-?(\d+\.?\d*|\.\d+)$/.test(s)) {
    if (!isFinite(Number(s))) return '';
    s = Number(s).toLocaleString('en-US', { useGrouping: false, maximumFractionDigits: 12 });
  }
  if (kieu === 'tien' && s.indexOf('.') >= 0) s = String(Math.round(Number(s)));
  return s.replace(/^(-?)\./, '$10.').replace(/\.0*$/, '');
}
function osoHien(s) {
  var am = s.charAt(0) === '-' ? '-' : '';
  return am + slCham(s.slice(am.length).replace('.', ','));
}
/* Chữ đang hiện trong ô thành số thường. */
function osoTuHien(s) {
  s = String(s || '').replace(/[.\s]/g, '').replace(',', '.').replace(/^(-?)\./, '$10.').replace(/\.$/, '');
  return s === '-' ? '' : s;
}
/* Cả cụm dán vào: đoán theo cách viết. Dấu đứng sau cùng là dấu số lẻ, trừ khi nó ngăn đúng từng ba số. */
function osoTuDan(s, kieu) {
  s = s.replace(/[^\d.,-]/g, '');
  var c = s.lastIndexOf('.'), p = s.lastIndexOf(',');
  if (c >= 0 && p >= 0) s = c > p ? s.replace(/,/g, '') : s.replace(/\./g, '').replace(',', '.');
  else if (OSO_NHOM.test(s) || /\..*\./.test(s)) s = s.replace(/\./g, '');
  else if (/,.*,/.test(s) || (kieu === 'tien' && /^-?[1-9]\d{0,2},\d{3}$/.test(s))) s = s.replace(/,/g, '');
  else s = s.replace(',', '.');
  s = s.charAt(0) === '-' ? '-' + s.slice(1).replace(/-/g, '') : s.replace(/-/g, '');
  return osoTuMa(s, kieu);
}
/* Lần gõ này thêm chữ gì, ở đâu: [bên trái, chữ mới, bên phải]. Dấu chấm ở hai bên là do MÁY chèn, dấu chấm
   trong chữ mới là do người gõ. Biết vùng chọn ngay trước khi gõ thì lấy đúng theo đó, không thì so hai chuỗi. */
function osoTach(truoc, cu, vung, vt) {
  if (vung) {
    var t = truoc.slice(0, vung[0]), p = truoc.slice(vung[1]);
    if (cu.length >= t.length + p.length && cu.slice(0, t.length) === t && cu.slice(cu.length - p.length) === p)
      return [t, cu.slice(t.length, cu.length - p.length), p, true];
  }
  var i = 0, j = 0, het = Math.min(truoc.length, cu.length);
  /* Con trỏ đứng ngay sau chữ vừa gõ: so phần bên phải con trỏ trước, vì "1|12" thêm 1 thì hai chuỗi không nói được thêm ở đâu. */
  while (j < Math.min(het, cu.length - vt) && truoc.charAt(truoc.length - 1 - j) === cu.charAt(cu.length - 1 - j)) j++;
  while (i < het - j && truoc.charAt(i) === cu.charAt(i)) i++;
  return [cu.slice(0, i), cu.slice(i, cu.length - j), cu.slice(cu.length - j), false];
}
/* Cụm chèn vào GIỮA số có sẵn: chỉ bỏ dấu ngăn nghìn, GIỮ mọi chữ số kể cả số 0 đứng đầu ("00", "05"). Cụm này
   không phải một con số riêng nên không được đổi ra số rồi ghép lại. Dấu còn lại sau cùng là số lẻ. */
function osoCum(s, nguyen) {
  /* Dấu trừ dán vào đầu ô vẫn là dấu trừ (mốc số dư âm); đứng giữa số thì nơi gọi tự bỏ. */
  if (/^\s*-/.test(s)) return '-' + osoCum(s.replace('-', ''), nguyen);
  s = s.replace(/[^\d.,]/g, '');
  var c = s.lastIndexOf('.'), p = s.lastIndexOf(','), v = Math.max(c, p);
  if (v < 0) return s;
  if (c < 0 || p < 0) {
    var dau = s.charAt(v);
    if (s.indexOf(dau) !== v || (dau === '.' || nguyen) && /^[1-9]\d{0,2}[.,]\d{3}$/.test(s)) return s.replace(/[.,]/g, '');
  }
  return s.slice(0, v).replace(/[.,]/g, '') + (nguyen ? '' : ',' + s.slice(v + 1));
}
/* Chữ thô trong ô thành chữ hiện đã chấm, chỉ tính, không ghi vào ô: {hien, dem: số chữ số trước con trỏ}. */
function osoTinh(el, cu, kieuNhap, soan) {
  var o = el.__oso, kieu = o.kieu, vt = el.selectionStart == null ? cu.length : el.selectionStart;
  var x = osoTach(o.hien, cu, el.__vung, vt), chen = x[1], dan = !soan && /Paste|Drop|Replacement/.test(kieuNhap || '');
  /* Thay cả ô, hoặc thêm cả cụm mà không rõ thêm vào đâu: đoán cả cụm. */
  if (/Replacement/.test(kieuNhap || '') || (!soan && (dan || cu.length > o.hien.length + 1) && (!x[3] || !/\d/.test(x[0] + x[2])))) {
    var ca = osoHien(osoTuDan(cu, kieu));
    return { hien: o.duong ? ca.replace('-', '') : ca, dem: Infinity };
  }
  if (!soan && (dan || chen.length > 1)) chen = osoCum(chen, kieu === 'tien');
  /* Bàn phím chỉ có dấu chấm: chấm vừa GÕ là số lẻ. */
  else chen = chen.replace(/\./g, ',');
  var trai = x[0].replace(/\./g, ''), phai = x[2].replace(/\./g, ''), s = trai + chen + phai;
  if (kieu === 'tien') s = s.replace(/,/g, '');
  var am = !o.duong && /^\s*-/.test(s) ? '-' : '';
  s = s.replace(/[^\d,]/g, '');
  var phay = s.indexOf(',');
  if (phay >= 0) s = s.slice(0, phay + 1) + s.slice(phay + 1).replace(/,/g, '');
  /* Con trỏ đứng ngay sau chữ vừa thêm; xoá hay sửa kiểu khác thì theo chỗ trình duyệt đặt. */
  var truocTro = chen ? trai + chen : cu.slice(0, vt).replace(/\./g, '');
  /* Số 0 thừa ở đầu bị bỏ thì con trỏ lùi lại đúng chừng ấy chỗ. */
  var dem = (truocTro.match(kieu === 'tien' ? /\d/g : /[\d,]/g) || []).length - /^0*(?=\d)|^/.exec(s)[0].length;
  return { hien: am + slCham(s), dem: vt >= cu.length ? Infinity : Math.max(0, dem) + (am && vt > 0 ? 1 : 0) };
}
function osoGo(el, kieuNhap) {
  var cu = OSO_GOC.get.call(el);
  if (cu === el.__oso.hien) { el.__vung = null; return; }
  var k = osoTinh(el, cu, kieuNhap, /Composition/.test(kieuNhap || '')), moi = k.hien;
  el.__oso.hien = moi; el.__vung = null;
  if (moi === cu) return;
  OSO_GOC.set.call(el, moi);
  var i = moi.length;
  if (k.dem < Infinity) for (var d = i = 0; i < moi.length && d < k.dem; i++) if (moi.charAt(i) !== '.') d++;
  try { if (document.activeElement === el) el.setSelectionRange(i, i); } catch (e) { }
}
function osoGan(el) {
  if (el.__oso || !OSO_GOC || !el.getAttribute || el.getAttribute('data-khong-ngan') != null) return;
  var kieu = el.getAttribute('data-oso');
  if (kieu == null) { if (el.type !== 'number') return; kieu = '1'; }
  var san = OSO_GOC.get.call(el), toiThieu = el.getAttribute('min');
  el.__oso = { kieu: kieu, hien: '', duong: toiThieu != null && toiThieu !== '' && +toiThieu >= 0 };
  if (el.type !== 'text' && el.type !== 'tel') el.type = 'text';
  if (!el.getAttribute('inputmode')) el.setAttribute('inputmode', kieu === 'tien' ? 'numeric' : 'decimal');
  if (!el.getAttribute('autocomplete')) el.setAttribute('autocomplete', 'off');
  /* Bộ gõ đang soạn dở thì chữ trong ô là chữ thô chưa chấm lại, phải tính rồi mới đọc. */
  function osoDoc() {
    var chu = OSO_GOC.get.call(el);
    return osoTuHien(el === OSO_SOAN && chu !== el.__oso.hien ? osoTinh(el, chu, '', true).hien : chu);
  }
  Object.defineProperty(el, 'value', {
    configurable: true, enumerable: true,
    get: osoDoc,
    set: function (v) {
      var s = osoTuMa(v, kieu), nay = osoDoc();
      /* Màn gán lại đúng số đang gõ thì để yên, không thì "7," đang gõ dở mất dấu phẩy. */
      if (s !== '' && nay !== '' && Number(s) === Number(nay)) return;
      OSO_GOC.set.call(el, el.__oso.hien = osoHien(s));
    }
  });
  OSO_GOC.set.call(el, el.__oso.hien = osoHien(osoTuMa(san, kieu)));
}
function osoQuet(goc) {
  if (!goc || goc.nodeType !== 1 || !goc.querySelectorAll) return;
  if (goc.tagName === 'INPUT') return osoGan(goc);
  var ds = goc.querySelectorAll('input[data-oso],input[type="number"]');
  for (var i = 0; i < ds.length; i++) osoGan(ds[i]);
}
/* Chạy ngay sau khi màn vẽ xong, trước khi trình duyệt kịp hiện: không ai thấy số chưa chấm. */
if (OSO_GOC && typeof MutationObserver !== 'undefined') {
  osoQuet(document.documentElement);
  new MutationObserver(function (ds) {
    ds.forEach(function (d) { for (var i = 0; i < d.addedNodes.length; i++) osoQuet(d.addedNodes[i]); });
  }).observe(document.documentElement, { childList: true, subtree: true });
}

/* BỘ GÕ TIẾNG VIỆT ĐANG SOẠN THÌ KHÔNG AI ĐƯỢC GHI VÀO Ô (v1111, anh Việt 27/12/2026: gõ hai số ở ô giảm
   giá mà nhảy ra cả dãy).

   Bộ gõ giữ cả cụm vừa gõ và chèn lại cả cụm ở mỗi phím. Ghi `value` giữa chừng (để chấm hàng nghìn) là cắt
   ngang cụm đó: cụm cũ nằm lại trong ô, bộ gõ chèn thêm cụm nữa, "198108" thành "2.198.108.198.108".
   Vì vậy trong lúc soạn, sự kiện input của ô số dừng ở đây, chưa lõi nào, màn nào chấm lại. Soạn xong (hoặc
   rời ô) máy phát đúng MỘT sự kiện input cho mọi nơi nghe như thường. Màn đọc `o.value` lúc nào cũng đúng số. */
var OSO_SOAN = null;
function osoLaOSo(t) {
  if (!t || t.tagName !== 'INPUT' || !t.getAttribute) return false;
  if (t.__oso) return true;
  if (t.getAttribute('data-khong-ngan') != null) return false;
  return (t.classList && t.classList.contains('tien')) || t.getAttribute('data-tien') === '1' || !!t.getAttribute('data-sl') ||
    /^(numeric|decimal)$/.test(t.getAttribute('inputmode') || '');
}
/* Vùng chọn và chữ trong ô ngay trước khi gõ (màn có thể vừa gán số mới vào ô). */
function osoNhoVung(t) { t.__vung = t.selectionStart == null ? null : [t.selectionStart, t.selectionEnd, String(t.value)]; }
function osoSoanXong(t) {
  if (!t || t !== OSO_SOAN) return;
  OSO_SOAN = null;
  t.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertCompositionText' }));
}
document.addEventListener('beforeinput', function (e) {
  if (e.target !== OSO_SOAN && osoLaOSo(e.target)) osoNhoVung(e.target);
}, true);
document.addEventListener('compositionstart', function (e) {
  if (!osoLaOSo(e.target)) return;
  OSO_SOAN = e.target; osoNhoVung(e.target);
}, true);
document.addEventListener('compositionend', function (e) { osoSoanXong(e.target); }, true);
document.addEventListener('blur', function (e) { osoSoanXong(e.target); }, true);

/* Một lần gắn cho cả app. Bắt ở tầng document nên màn nào vẽ ra sau cũng
   được hưởng, không phải nhớ gắn lại sau mỗi lần vẽ lại. */
document.addEventListener('input', function (e) {
  var t = e.target;
  if (!t || !t.getAttribute) return;
  if (t === OSO_SOAN) {
    if (e.isComposing || /Composition/.test(e.inputType || '')) {
      e.stopImmediatePropagation();
      /* Màn có vẽ lại vì việc khác thì vẫn giữ ô này (vgbVeGiuO). */
      if (typeof VGB_GO !== 'undefined') VGB_GO = { o: t };
      return;
    }
    OSO_SOAN = null;
  }
  /* Nhận CẢ HAI cách khai. `class="tien"` là cách mới. `data-tien="1"` là
     cách màn Báo giá đã tự làm từ trước; gom vào đây để cả app chỉ còn một
     hành vi duy nhất, thay vì mỗi màn một kiểu chấm. */
  if ((t.classList && t.classList.contains('tien')) || t.getAttribute('data-tien') === '1') {
    tienGo(t);
  }
  /* Ô số ở Tặng quà, Xuất kho dùng data-sl làm số thứ tự dòng: đã là ô osoGan thì không chấm hai lần. */
  if (t.__oso) osoGo(t, e.inputType);
  else if (t.getAttribute('data-sl')) slGo(t, e.inputType);
}, true);
function today() { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
/* KHACH TREN MOT DON: MOT CHO DOC, MOI MAN DUNG CHUNG.

   Anh Viet 01/09/2026: *"don ma xem lai thi khong thay duoc thong tin khach
   hang hien thi tren don o moi man luon"*. Du lieu von co san tu lau, nhung
   moi man tu doc mot kieu nen man nao quen doc la man do trang.

   May chu da tach san ten va so vao `ten_tren_don` va `sdt_tren_don` (xem
   `ban_hang.gan_khach_vao_dong`), nen o day uu tien doc hai o do. Chi khi
   dong khong co hai o ay - vi du don doc thang bang frappe.client.get -
   moi tach tu ghi chu.

   KHUON GHI CHU that: "<nguon> #<ma don> - <ten khach>[ - <sdt>][ - Quay <ma>]"
   Dung `split(' - ')[1]` tho nhu truoc la sai hai duong: bill quay co duoi
   "Quay TCV" se bi hien thanh so dien thoai, va don khong co ten thi lay
   nham manh khac. Ham nay bo duoi Quay ra va nhan so bang chinh chu so. */
function khachTrenDon(d) {
  d = d || {};
  var ten = String(d.ten_tren_don || '').trim();
  var sdt = String(d.sdt_tren_don || '').trim();
  if (!ten && !sdt) {
    var tho = String(d.remarks || '').trim();
    if (tho.indexOf(' - ') >= 0) {
      var phan = tho.split(' - ').slice(1);
      for (var i = 0; i < phan.length; i++) {
        var x = String(phan[i] || '').trim();
        if (!x) continue;
        var thap = x.toLowerCase();
        if (thap.indexOf('quầy') === 0 || thap.indexOf('quay') === 0) continue;
        var so = x.replace(/[^0-9]/g, '');
        if (so && so.length >= 9 && so.length >= x.length - 2) { if (!sdt) sdt = so; }
        else if (!ten) ten = x;
      }
    }
    if (!ten) ten = String(d.customer_name || '').trim();
  }
  var ma = String(d.ma_khach || d.vgb_khach_no || '').trim();
  if (!ma) {
    var c = String(d.customer || '').trim();
    if (c && c.indexOf('Khách lẻ') !== 0 && c !== 'Khách bán lẻ') ma = c;
  }
  return { ten: ten, sdt: sdt, ma: ma };
}
/* Mot dong chu goi de dan len dau man xem lai don. Rong thi tra chuoi rong,
   de man hinh biet ma khong ve o trong. */
function khachMotDong(d) {
  var k = khachTrenDon(d);
  if (!k.ten && !k.sdt) return '';
  return h(k.ten || 'Khách lẻ') + (k.sdt ? ' · ' + h(k.sdt) : '');
}
function addDays(iso, n) { var d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
/* Input ngay cua trinh duyet hien theo locale may (iOS ra 01 Aug 2026).
   Phu mot lop chu dd/mm/yyyy cua minh len tren, van bam mo lich duoc. */
function dSkin(sc) {
  var ins = (sc || document).querySelectorAll('input[type="date"]');
  for (var i = 0; i < ins.length; i++) (function (inp) {
    if (inp.getAttribute('data-dsk')) return;
    inp.setAttribute('data-dsk', '1');
    var w = document.createElement('div');
    w.className = inp.className;
    w.style.cssText = inp.getAttribute('style') || '';
    w.style.position = 'relative';
    w.style.display = 'flex';
    w.style.alignItems = 'center';
    inp.parentNode.insertBefore(w, inp);
    w.appendChild(inp);
    inp.className = '';
    inp.setAttribute('style', 'position:absolute;left:0;top:0;width:100%;height:100%;opacity:0;margin:0;padding:0;border:0;background:none;cursor:pointer');
    w.style.cursor = 'pointer';
    var ov = document.createElement('span');
    ov.style.cssText = 'pointer-events:none;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis';
    w.appendChild(ov);
    var ic = document.createElement('span');
    ic.textContent = '📅';
    ic.style.cssText = 'pointer-events:none;margin-left:6px;font-size:13px;opacity:.7';
    w.appendChild(ic);
    var ve = function () { ov.textContent = inp.value ? dmy(inp.value) : 'dd/mm/yyyy'; };
    ve();
    inp.addEventListener('input', ve);
    inp.addEventListener('change', ve);
    /* Tren may tinh: o ngay that bi phu opacity 0 nen nut mo lich cua trinh
       duyet (::-webkit-calendar-picker-indicator) an theo, bam vao chi focus
       chu khong mo lich duoc. Bam dau cung mo lich, giong nhu tren dien thoai. */
    w.addEventListener('click', function () {
      if (inp.disabled || inp.readOnly) return;
      try { inp.focus(); } catch (e1) { }
      try { if (inp.showPicker) inp.showPicker(); } catch (e2) { }
    });
  })(ins[i]);
}
function dmy(iso) { if (!iso) return ''; var p = String(iso).slice(0, 10).split('-'); return p[2] + '/' + p[1] + '/' + p[0]; }
function hm(t) { var m = String(t == null ? '' : t).match(/^(\d{1,2}):(\d{2})/); return m ? ('0' + m[1]).slice(-2) + ':' + m[2] : ''; }
function shortWh(w) { return String(w || '').replace(/ - TVD?$/, ''); }

/* ---------- O tep dinh kem dung chung cho MOI man ----------

   Anh Viet 24/08/2026: *"moi thumbnail cua file dinh kem bat buoc phai co
   mot nut 'X' o goc. Khi user click vao, he thong se go bo file do khoi
   phieu (ho tro cho truong hop dinh kem nham)"*.

   Vi sao gom vao mot cho: truoc do moi man tu ve lay mot kieu. Man Hoan
   ung phai cham vao chinh o anh moi go duoc, khong ai doan ra. Man Phieu
   hoan tien va man ban the hien khong go duoc gi ca, dinh nham mot to la
   phai huy ca phieu lam lai. Man Chi tu TK cong ty thi chi hien ten tep
   dang chu, nhin khong biet la to nao.

   o = {
     url    duong dan anh, de trong thi ve o giay
     ten    ten tep, hien duoi o neu nhan = 1
     anh    1 la anh, 0 la tep khac (pdf, doc)
     co     canh o vuong tinh bang px, mac dinh 76
     cho    1 = chua co byte anh, ve o cho
     mo     chuoi thuoc tinh gan vao o de bat su kien bam xem
     go     chuoi thuoc tinh gan vao nut X. DE TRONG THI KHONG CO NUT X,
            dung cho phieu da chot - chi xem chu khong sua duoc.
     nhan   1 = hien ten tep duoi o
     lop    ten lop CSS them vao o, cho man nao can tu tim lai o de nap anh
   }

   Ham chi sinh chuoi HTML, khong tu gan su kien: moi man co cach ve lai
   rieng, ep chung mot co che bat su kien se pha cach lam cua man khac. */
function oTep(o) {
  o = o || {};
  var co = o.co || 76;
  var vien = 'width:' + co + 'px;height:' + co + 'px';
  var ruot;
  if (o.cho) {
    ruot = '<span class="tt" style="' + vien + ';font-size:' + Math.round(co / 4) + 'px">⏳</span>';
  } else if (o.anh && o.url) {
    ruot = '<img src="' + h(o.url) + '" style="' + vien + '">';
  } else {
    ruot = '<span class="tt" style="' + vien + ';font-size:' + Math.round(co / 3.4) + 'px">📄</span>';
  }
  return '<span class="otp' + (o.lop ? ' ' + h(o.lop) : '') + '" style="max-width:' + co + 'px"' +
    (o.mo ? ' ' + o.mo : '') + ' title="' + h(o.ten || '') + '">' +
    ruot +
    (o.go ? '<span class="xo" ' + o.go + ' title="Gỡ tệp này">✕</span>' : '') +
    (o.nhan && o.ten ? '<span class="nh">' + h(o.ten) + '</span>' : '') +
    '</span>';
}

var loadEl = null;
function busy(on) {
  if (on) { if (!loadEl) { loadEl = document.createElement('div'); loadEl.className = 'ld'; loadEl.innerHTML = '<i></i>'; document.body.appendChild(loadEl); } }
  else if (loadEl) { loadEl.remove(); loadEl = null; }
}
/* v1244: việc dài gồm nhiều lượt gọi máy chủ thì nói rõ đang tới đâu, không chỉ quay vòng.
   xong: số lượt ĐÃ xong. Tắt bằng busy(false) như mọi lần. */
function busyTienDo(chu, xong, tong, phu) {
  busy(true);
  loadEl.innerHTML = '<div class="ldt" role="status" aria-live="polite"><i></i><b>' + h(chu) + '</b>' +
    '<progress max="' + tong + '" value="' + xong + '"></progress>' + (phu ? '<span>' + h(phu) + '</span>' : '') + '</div>';
}
function toast(msg, ms) {
  var t = document.createElement('div'); t.className = 'tst'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(function () { t.remove(); }, ms || 2600);
}
var CSRFT = '';
function csrfTok() {
  if (CSRFT) return CSRFT;
  try { if (window.frappe && frappe.csrf_token) return frappe.csrf_token; } catch (e) { }
  return '';
}
var csrfJob = null;
function refreshCsrf() {
  if (csrfJob) return csrfJob;
  csrfJob = (async function () {
    try {
      var r = await fetch(location.pathname + '?nc=' + (new Date()).getTime(), { credentials: 'same-origin', cache: 'no-store', headers: { 'Accept': 'text/html' } });
      var t = await r.text();
      var m = t.match(/csrf_token[^a-zA-Z0-9]{1,8}["']([a-zA-Z0-9]{16,})["']/);
      if (m && m[1]) {
        CSRFT = m[1];
        try { if (window.frappe) frappe.csrf_token = CSRFT; } catch (e) { }
        return 1;
      }
    } catch (e) { }
    return 0;
  })();
  csrfJob.then(function () { setTimeout(function () { csrfJob = null; }, 1500); }, function () { csrfJob = null; });
  return csrfJob;
}
var goneOnce = 0;
function sessionGone() {
  if (goneOnce) return;
  goneOnce = 1;
  setTimeout(function () { try { busy(0); reset(scrLogin); } catch (e) { } }, 60);
}
function srvErr(status, body) {
  var msg = '', exc = '';
  try {
    var j = JSON.parse(body);
    exc = j.exc_type || '';
    if (j._server_messages) { try { msg = JSON.parse(JSON.parse(j._server_messages)[0]).message || ''; } catch (x) { } }
    if (!msg) msg = j.message || j._error_message || '';
  } catch (x) { }
  msg = (msg + '').replace(/<[^>]*>/g, '');
  if (!msg) {
    msg = status === 401 ? 'Phiên đăng nhập đã hết hạn'
      : status === 403 ? 'Không đủ quyền thao tác'
      : status === 417 ? 'Dữ liệu chưa hợp lệ'
      : status === 502 || status === 503 || status === 504 ? 'Máy chủ đang bận, thử lại sau'
      : 'Lỗi máy chủ (mã ' + status + ')';
  }
  var e = new Error(msg.slice(0, 200));
  e.status = status; e.exc_type = exc;
  return e;
}
/* Hạn giờ cho MỌI lời gọi máy chủ (anh Việt báo 18/08/2026).

   Triệu chứng: bấm Đồng bộ Pancake thì màn đứng im ở khung chờ, mãi mãi.
   Đọc bản ghi thì thấy máy chủ chạy xong cả ba lần anh bấm, mà màn vẫn nằm
   ở khung chờ. Nguyên nhân: fetch KHÔNG có hạn giờ mặc định, nên một lần
   mạng chập giữa chừng là lời hứa treo vĩnh viễn, không thành công cũng
   không thất bại - và mọi màn hình chờ nó đều kẹt theo, không có đường ra.

   60 giây: đủ dài cho việc nặng thật như xuất hoá đơn hàng loạt, đủ ngắn
   để người dùng không ngồi nhìn đồng hồ cát không biết chuyện gì. */
var API_HAN_GIO = 60000;

/* Số lời gọi máy chủ đã phát, để nút Tải lại (01) biết màn có hỏi lại máy chủ không. */
var VGB_SO_GOI = 0;
async function rawCall(method, args) {
  VGB_SO_GOI++;
  var ctl = window.AbortController ? new AbortController() : null;
  var hen = ctl ? setTimeout(function () { try { ctl.abort(); } catch (e) { } }, API_HAN_GIO) : null;
  var r, txt;
  try {
    r = await fetch('/api/method/' + method, {
      method: 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-Frappe-CSRF-Token': csrfTok() },
      body: JSON.stringify(args || {}),
      signal: ctl ? ctl.signal : undefined
    });
    /* Đọc thân trả lời cũng nằm trong hạn giờ: máy chủ trả đầu mà nghẽn
       giữa thân thì vẫn là treo. */
    txt = await r.text();
  } catch (ne) {
    if (ctl && ctl.signal.aborted) {
      throw new Error('Máy chủ chưa trả lời sau ' + Math.round(API_HAN_GIO / 1000) +
        ' giây. Kiểm tra mạng rồi bấm lại; vẫn vậy thì báo bộ phận kỹ thuật kiểm tra máy chủ.');
    }
    throw new Error('Mất kết nối mạng, kiểm tra rồi thử lại');
  } finally {
    if (hen) clearTimeout(hen);
  }
  if (!r.ok) throw srvErr(r.status, txt);
  var j = {};
  try { j = JSON.parse(txt); } catch (x) { }
  return j.message;
}
/* v574: phiên mất giữa chừng thì Frappe KHÔNG trả 401 (Loan Anh báo 05/10/2026).

   Ca thật: Loan Anh đang ở màn Công nợ, đính ảnh UNC thì hiện "UNC.jpg: You
   are not permitted to access this resource. Login to accessFunction
   vagabond.tep_dinh_kem.nap_tam is not whitelisted". Hàm đó có quyền gọi đủ.
   Đọc nhật ký đăng nhập: tài khoản chỉ cho 2 phiên cùng lúc, hôm đó đăng nhập
   3 lần (14:49, 15:59, 16:04), lần thứ ba đẩy văng phiên cũ của máy đang mở
   màn Công nợ. Lời gọi kế tiếp chạy dưới danh nghĩa khách, và Frappe trả 403
   PermissionError "chưa whitelist" chứ không phải 401, nên app tưởng là thiếu
   quyền và đưa nguyên câu tiếng Anh khó hiểu ra màn.

   Câu báo đổi theo ngôn ngữ site nên không dò chữ. Gặp 403 PermissionError
   thì hỏi máy chủ "tôi là ai": còn đăng nhập thì đúng là thiếu quyền, giữ lỗi
   cũ; đã thành khách thì đưa về màn đăng nhập với câu dễ hiểu. */
var PHIEN_MAT_CAU = 'Phiên đăng nhập đã hết (thường do tài khoản vừa đăng nhập ở máy khác). Vui lòng đăng nhập lại rồi làm lại bước vừa rồi.';
/* Codex #441: lời hỏi "tôi là ai" cũng phải có hạn giờ. Mạng treo giữa
   chừng mà không hạn thì màn đứng im mãi, đúng cái lỗi rawCall đã chữa. Hết
   giờ thì coi như chưa biết, giữ nguyên lỗi cũ (cùng đường với mất mạng). */
var PHIEN_HOI_HAN = 10000;
function phienHetGio(ms) {
  return new Promise(function (_ok, hong) { setTimeout(function () { hong(new Error('het gio')); }, ms); });
}
async function phienDaMat() {
  var ctl = window.AbortController ? new AbortController() : null;
  var han = phienHetGio(PHIEN_HOI_HAN);
  han.catch(function () { try { if (ctl) ctl.abort(); } catch (x) { } });
  try {
    var r = await Promise.race([fetch('/api/method/frappe.auth.get_logged_user', {
      method: 'GET', credentials: 'same-origin', cache: 'no-store', headers: { 'Accept': 'application/json' },
      signal: ctl ? ctl.signal : undefined
    }), han]);
    if (r.status === 401 || r.status === 403) return true;
    if (!r.ok) return false;
    var j = {};
    try { j = JSON.parse(await Promise.race([r.text(), han])); } catch (x) { return false; }
    return !j.message || j.message === 'Guest';
  } catch (e) { return false; }
}
var VGB_DANG_GOI = 0; /* số lượt hỏi máy chủ đang chờ trả lời (nút Bỏ lọc, phần 15) */
async function api(method, args) {
  VGB_DANG_GOI++;
  try { return await apiGoi(method, args); } finally { VGB_DANG_GOI--; }
}
async function apiGoi(method, args) {
  try { return await rawCall(method, args); }
  catch (e) {
    if (e && e.exc_type === 'CSRFTokenError') {
      if (await refreshCsrf()) return await rawCall(method, args);
      sessionGone();
      throw new Error('Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại');
    }
    if (e && (e.status === 401 || (e.exc_type || '').indexOf('AuthenticationError') >= 0)) sessionGone();
    if (e && e.status === 403 && (e.exc_type || '').indexOf('PermissionError') >= 0 && await phienDaMat()) {
      sessionGone();
      var m = new Error(PHIEN_MAT_CAU);
      m.status = 401; m.exc_type = 'AuthenticationError';
      throw m;
    }
    throw e;
  }
}
function getList(dt, o) { o = o || {}; o.doctype = dt; if (o.limit_page_length === undefined || o.limit_page_length === null) o.limit_page_length = 100; return api('frappe.client.get_list', o); }
/* v583 (anh Viet 07/10/2026): o tim hoi may chu thi di qua DAY, khong tu
   viet or_filters like '%cum chu%' nua. May chu tach tung tu, bo dau, bo dau
   cau, coi đ nhu d (vagabond/tim_kiem.py), van soat quyen doc nhu getList.
   cot: cac cot de tim (mac dinh: ma va o tieu de cua doctype). */
function timList(dt, q, cot, o) {
  o = o || {};
  return api('vagabond.tim_kiem.tim', {
    doctype: dt, tu_khoa: q || '', cot: JSON.stringify(cot || []),
    fields: JSON.stringify(o.fields || ['name']), filters: JSON.stringify(o.filters || {}),
    gioi_han: o.limit_page_length || 100, order_by: o.order_by || ''
  });
}

/* Bo dau tieng Viet, bo moi ky tu khong phai chu hoac so. Dung cho MOI o
   tim trong app: go "banh nuong" ra "Bánh nướng", go thua mot dau cach hay
   dau phay cung khong hut mat ket qua.
   Anh Viet 15/08/2026 bat duoc: go "moonlapis" khong ra "HỘP MOONLAPIS,
   năm 2026" chi vi o tim con thua mot dau cach o cuoi. */
function vgbChuan(s) {
  return String(s == null ? '' : s).toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}
/* Tim theo TU: moi tu go ra deu phai co mat, khong can dung thu tu.

   v583 (anh Viet 07/10/2026): DAY LA PHEP DUY NHAT cho moi o tim loc tren
   may khach, cung luat voi vagabond/tim_kiem.py o may chu:
   - bo dau, đ thanh d, bo dau cau: "chocolatine mini" ra "Bánh Chocolatine,
     Mini size", "duong" ra "Đường đen";
   - tu ngan (mot hai ky tu) phai dung dau mot tieng, khong thi "banh o" ra
     ca "Croissant";
   - tu dai khop o bat ky dau, ca ban dinh lien: "chocolatinemini" van ra.
   `kho` la chuoi hoac mang chuoi (ten, ma, ma vach...).
   v1092: trong mảng có mã hàng thì tính luôn hãng của mã đó (vgbKhop.hang, nạp một lần từ máy
   chủ), để gõ "Navico" ra món dù hãng nằm ở ô riêng. Màn gọi phải đưa MÃ thành một phần tử riêng. */
function vgbKhop(kho, tim) {
  var t = vgbChuan(tim);
  if (!t) return true;
  if (Object.prototype.toString.call(kho) === '[object Array]') {
    var hang = vgbKhop.hang || {};
    kho = kho.filter(function (x) { return x !== null && x !== undefined; }).map(function (x) {
      return Object.prototype.hasOwnProperty.call(hang, x) ? x + ' ' + hang[x] : x;
    }).join(' ');
  }
  var k = vgbChuan(kho), k2 = k.replace(/ /g, '');
  var tu = t.split(' ');
  var motTu = tu.length === 1;
  for (var i = 0; i < tu.length; i++) {
    var w = tu[i];
    if (w.length < 3) {
      /* Go mot tu ngan (dang go do): dau mot tieng la du. Go nhieu tu: tu ngan
         co chu cai phai la NGUYEN mot tieng ("water bt" khong ra moi ma
         ACC-BTN), tu ngan toan so van khop dau tieng ("12" ra "12cm"). */
      var duoi = (motTu || /^[0-9]+$/.test(w)) ? '' : '(?![a-z0-9])';
      if (!new RegExp('(^|[^a-z0-9])' + w + duoi).test(k)) return false;
    } else if (k.indexOf(w) < 0 && k2.indexOf(w) < 0) return false;
  }
  return true;
}

/* Nạp hãng của từng mã cho vgbKhop. Chạy ngầm sau khi đăng nhập; mạng chập thì thử lại vài lần,
   trong lúc chờ các ô tìm vẫn tìm theo tên và mã. */
async function vgbNapHang(lan) {
  try { vgbKhop.hang = (await api('vagabond.tim_kiem.hang_theo_ma', {})) || {}; }
  catch (e) { if ((lan || 0) < 3) setTimeout(function () { vgbNapHang((lan || 0) + 1); }, 20000); }
}

/* ---- o tim kiem dung chung (co nut quet ma vach) ---- */
function srchBox(id, ph, val, withScan) {
  return '<div class="srch"><span>&#128269;</span>' +
    '<input id="' + id + '" placeholder="' + h(ph) + '" value="' + h(val || '') + '">' +
    (withScan ? '<button class="sbtn" id="' + id + 'scan" title="Quét mã vạch">&#128247;</button>' : '') +
    '</div>';
}

/* ---- nap thu vien ZXing khi trinh duyet khong co BarcodeDetector ---- */
var zxReady = null;
function loadZX() {
  if (zxReady) return zxReady;
  zxReady = new Promise(function (res, rej) {
    if (window.ZXing) return res(window.ZXing);
    var sc = document.createElement('script');
    sc.src = 'https://cdn.jsdelivr.net/npm/@zxing/library@0.21.3/umd/index.min.js';
    sc.onload = function () { res(window.ZXing); };
    sc.onerror = function () { rej(new Error('Không tải được thư viện quét mã')); };
    document.head.appendChild(sc);
  });
  return zxReady;
}

/* ---- mo camera quet ma vach, tra ve chuoi ma hoac null ---- */
function scanBarcode(onHit) {
  return new Promise(function (resolve) {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      toast('Thiết bị không hỗ trợ camera'); return resolve(null);
    }
    var ov = document.createElement('div'); ov.className = 'scan';
    ov.innerHTML = '<video playsinline muted autoplay></video><div class="scw"></div>' +
      '<div class="sct">Đưa mã vạch vào khung</div>' +
      (onHit ? '<div class="scl"></div>' : '') +
      '<button class="scx">' + (onHit ? 'Xong' : 'Đóng') + '</button>';
    document.body.appendChild(ov);
    var vd = ov.querySelector('video'), stream = null, stop = 0, zxr = null;
    function done(code) {
      if (stop) return; stop = 1;
      try { if (zxr && zxr.reset) zxr.reset(); } catch (e) { }
      try { if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) { }
      ov.remove(); resolve(code || null);
    }
    var hLast = '', hAt = 0, hBusy = 0;
    function hit(code) {
      if (stop || !code) return;
      if (!onHit) return done(code);
      if (hBusy) return;
      var now = (new Date()).getTime();
      if (code === hLast && now - hAt < 2500) return;
      hLast = code; hAt = now; hBusy = 1;
      var gd = setTimeout(function () { hBusy = 0; }, 9000);
      var lb = ov.querySelector('.scl');
      Promise.resolve(onHit(code)).then(function (msg) {
        if (lb) lb.textContent = msg || code;
        try { if (navigator.vibrate) navigator.vibrate(60); } catch (e) { }
      }).catch(function (e) {
        if (lb) lb.textContent = 'Lỗi: ' + String(e && e.message || e);
      }).then(function () { clearTimeout(gd); hBusy = 0; });
    }
    ov.querySelector('.scx').onclick = function () { done(null); };
    navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 } }, audio: false })
      .then(function (st) {
        stream = st; vd.srcObject = st; vd.play();
        if (window.BarcodeDetector) {
          var det = new window.BarcodeDetector({ formats: ['ean_13', 'ean_8', 'code_128', 'code_39', 'upc_a', 'upc_e', 'itf', 'qr_code', 'codabar'] });
          var loop = function () {
            if (stop) return;
            det.detect(vd).then(function (r) {
              if (r && r.length && r[0].rawValue) { hit(String(r[0].rawValue).trim()); if (stop) return; }
              setTimeout(loop, 220);
            }).catch(function () { setTimeout(loop, 350); });
          };
          setTimeout(loop, 500);
        } else {
          loadZX().then(function (ZX) {
            zxr = new ZX.BrowserMultiFormatReader();
            zxr.decodeFromStream(stream, vd, function (r) {
              if (r && !stop) hit(String(r.getText()).trim());
            });
          }).catch(function (e) { toast(String(e.message || e)); done(null); });
        }
      })
      .catch(function () { toast('Không mở được camera - kiểm tra quyền truy cập'); done(null); });
  });
}

/* ---- tra ma vach ra ma hang hoa ---- */

/* Tra một mã vạch ra mã hàng, và PHÂN BIỆT hai chuyện khác nhau:
     - hỏi được máy chủ, không có món nào mang mã đó  -> { ma: null, loi: null }
     - không hỏi được (mất mạng, hết quyền, máy chủ lỗi) -> { ma: null, loi: <lỗi> }
   Codex nêu trên PR #220 (06/09/2026): hàm cũ nuốt mọi lỗi rồi trả null, nên
   màn quét báo "Không tìm thấy hàng hoá" cả khi mạng rớt, và nhân viên đi
   tìm một mã không hề thiếu. Gom về MỘT nguồn ở đây, các màn chỉ đọc kết
   quả (điều 18). Tra hai bước: bảng mã vạch trước, rồi chính mã hàng. Bước
   nào tìm ra là xong; không ra mà có bước nào hỏng thì câu trả lời là "chưa
   tra được", không phải "không có". */
async function traHangTheoMaVach(code) {
  code = String(code == null ? '' : code).trim();
  if (!code) return { ma: null, loi: null };
  var loi = null;
  try {
    var bc = await getList('Item Barcode', { parent: 'Item', fields: ['parent', 'barcode'], filters: { barcode: code, parenttype: 'Item' }, limit_page_length: 5 });
    if (bc && bc.length) return { ma: bc[0].parent, loi: null };
  } catch (e) { loi = e || new Error('Không hỏi được máy chủ'); }
  try {
    var it = await getList('Item', { fields: ['name'], filters: { name: code, disabled: 0 }, limit_page_length: 1 });
    if (it && it.length) return { ma: it[0].name, loi: null };
  } catch (e2) { loi = loi || e2 || new Error('Không hỏi được máy chủ'); }
  return { ma: null, loi: loi };
}

/* Cửa cũ, giữ nguyên hành vi cho các màn đang gọi: chỉ trả về mã hoặc null,
   không phân biệt lỗi. Màn nào cần nói rõ với người quét thì gọi
   `traHangTheoMaVach`. Không đổi các màn cũ trong lần này để giữ phạm vi. */
async function itemByBarcode(code) {
  if (!code) return null;
  return (await traHangTheoMaVach(code)).ma;
}

/* bottom sheet picker */
function sheet(title, items, cur, onPick, searchable) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var hd = '<div class="shh"><b>' + h(title) + '</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>';
  /* v838: searchable === 'tim' là ô tìm không có nút quét mã vạch (danh sách người, không phải hàng hoá). */
  if (searchable) hd += '<div style="padding:10px 14px 4px;display:flex;gap:8px"><input class="nt" placeholder="Tìm nhanh..." style="height:46px;padding:0 12px;flex:1">' +
    (searchable === 'tim' ? '' : '<button class="nt" id="shQuet" title="Quét mã vạch" style="height:46px;width:54px;flex:none;font-size:20px;cursor:pointer">&#128247;</button>') + '</div>';
  box.innerHTML = hd + '<div class="shl" role="listbox" aria-label="' + h(title) + '"></div>';
  var lst = box.querySelector('.shl');
  /* Bảng vừa có biểu tượng vừa có logo thì chữ vẫn thẳng một cột. */
  if (items.some(function (it) { return it.img; })) lst.classList.add('colo');
  function draw(q) {
    q = (q || '').toLowerCase();
    var f = items.filter(function (it) { return vgbKhop([it.label, it.tim, it.value], q); }); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    lst.innerHTML = f.length ? f.map(function (it, i) {
      /* v691 (Codex #614 P2): dong chon bam duoc bang ban phim. tabindex va data-phim de hopPhim bam ho
         Enter, Space; mui ten len xuong o lst.onkeydown. Click giu nguyen. */
      return '<div class="shi' + (it.value === cur ? ' on' : '') + '" role="option" tabindex="0" data-phim="1" aria-selected="' + (it.value === cur) + '" data-i="' + items.indexOf(it) + '">' +
        (it.img ? anhNhoThe(it.img) : (it.icon ? '<span class="shic">' + it.icon + '</span>' : '')) + '<span style="flex:1;min-width:0">' + h(it.label) + (it.phu ? '<div style="color:#5a6070;font-size:13px;margin-top:2px">' + h(it.phu) + '</div>' : '') + '</span>' +
        (it.value === cur ? '<span>&#10003;</span>' : '') + '</div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy</div></div>';
  }
  draw('');
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('input');
  if (inp) inp.oninput = function () { draw(inp.value); };
  var shQ = box.querySelector('#shQuet');
  if (shQ) shQ.onclick = async function () {
    var code = null;
    try { code = await scanBarcode(); } catch (e) { code = null; }
    if (code && inp) { inp.value = code; draw(code); }
  };
  function close() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) close(); };
  box.querySelector('.x').onclick = close;
  lst.onclick = function (e) {
    var r = e.target.closest('.shi'); if (!r) return;
    close(); onPick(items[+r.dataset.i]);
  };
  lst.onkeydown = function (e) {
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
    var ds = Array.prototype.slice.call(lst.querySelectorAll('.shi'));
    if (!ds.length) return;
    var i = ds.indexOf(document.activeElement);
    i = e.key === 'ArrowDown' ? Math.min(ds.length - 1, i + 1) : Math.max(0, i < 0 ? 0 : i - 1);
    e.preventDefault(); ds[i].focus();
  };
  /* v708 (Codex #631 UI104): mở hộp bằng bàn phím thì tiêu điểm vẫn nằm ở ô mở hộp, BÊN NGOÀI hộp, nên phím
     mũi tên không đi được (chỉ Tab đi được). Hộp không có ô tìm: đưa tiêu điểm vào dòng đang chọn (hoặc dòng
     đầu). Hộp có ô tìm: không tự đặt tiêu điểm (điện thoại sẽ bật bàn phím ảo), mũi tên xuống trong ô tìm
     đi vào danh sách. Đặt tiêu điểm bằng mã không hiện viền khi người dùng chạm tay. */
  if (inp) {
    inp.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowDown') return;
      var d = lst.querySelector('.shi');
      if (d) { e.preventDefault(); d.focus(); }
    });
  } else {
    var dau = lst.querySelector('.shi.on') || lst.querySelector('.shi');
    if (dau) { try { dau.focus({ preventScroll: false }); } catch (e) { dau.focus(); } }
  }
  return close;
}
function confirmSheet(title, msg, okLabel, danger) {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:8px">' + h(title) + '</div>' +
      '<div style="font-size:15px;color:var(--ui-text-2,#5a6070);line-height:1.5;margin-bottom:var(--ui-kh-16,18px);white-space:pre-line">' + h(msg) + '</div>' +
      '<button class="btn ' + (danger ? 'dg' : '') + '" data-y>' + h(okLabel || 'Đồng ý') + '</button>' +
      '<button class="btn gh" data-n style="margin-top:var(--ui-kh-8,9px)">Huỷ</button></div>';
    document.body.appendChild(ov);
    ov.onclick = function (e) {
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); res(false); }
      if (e.target.hasAttribute('data-y')) { ov.remove(); res(true); }
    };
  });
}
/* v694 (giám đốc chốt 26/11/2026): hỏi lại có danh sách. Nút CHÍNH (trên, nổi) là
   quay lại; chỉ bấm đúng nút phụ ghi rõ việc mới trả true. Chạm ra ngoài là quay lại.
   o: {tieuDe, loi, ds: [{ten, phu}], nutQuayLai, nutTiepTuc}. */
function chonSheet(o) {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:8px">' + h(o.tieuDe) + '</div>' +
      '<div style="font-size:15px;color:var(--ui-text-2,#5a6070);line-height:1.5;margin-bottom:10px;white-space:pre-line">' + h(o.loi) + '</div>' +
      '<div class="chs-ds" style="max-height:40vh;overflow-y:auto;border:1px solid #e4e7ec;border-radius:10px;margin-bottom:var(--ui-kh-16,18px)">' +
      (o.ds || []).map(function (x) {
        return '<div class="chs-d" style="display:flex;gap:10px;justify-content:space-between;align-items:center;min-height:44px;padding:8px 12px;border-bottom:1px solid #f0f2f5;font-size:15px">' +
          '<span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(x.ten) + '</span>' +
          '<b style="flex:0 0 auto;white-space:nowrap">' + h(x.phu) + '</b></div>';
      }).join('') + '</div>' +
      '<button class="btn" data-n>' + h(o.nutQuayLai || 'Quay lại') + '</button>' +
      '<button class="btn gh" data-y style="margin-top:var(--ui-kh-8,9px);white-space:normal;line-height:1.35;min-height:44px">' + h(o.nutTiepTuc) + '</button></div>';
    document.body.appendChild(ov);
    ov.onclick = function (e) {
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); res(false); }
      if (e.target.hasAttribute('data-y')) { ov.remove(); res(true); }
    };
  });
}
/* kieu: bỏ trống là ô chữ nhiều dòng (lý do, ghi chú); 'so' là ô số một dòng; 'ma' là mã xác nhận, dãy chữ số.
   san: số điền sẵn, chỉ dùng với 'so'. Hỏi số thì phải khai kieu: anh Việt chê hộp hỏi số tem "cứ như nhập
   văn bản" (28/12/2026). Ca thu_hoi_so_1136 chặn. Trả chuỗi đã gõ, null khi Huỷ. */
function promptSheet(title, placeholder, kieu, san) {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    var oNhap = !kieu ? '<textarea class="nt" rows="3" placeholder="' + h(placeholder || '') + '">' + h(san == null ? '' : san) + '</textarea>' :
      '<input class="nt" type="text" inputmode="numeric" ' + (kieu === 'ma' ? 'data-khong-ngan="mã xác nhận" autocomplete="one-time-code"' : 'data-oso="tien" min="0" value="' + h(san == null ? '' : san) + '"') +
      ' aria-label="' + h(title) + '" placeholder="' + (kieu === 'ma' ? 'Mã 6 số' : '0') + '" style="height:56px;text-align:center;font-size:24px;font-weight:700;padding:0 12px">';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:12px">' + h(title) + '</div>' +
      (kieu && placeholder ? '<div style="font-size:14px;color:#4b5563;line-height:1.5;margin:-6px 0 12px">' + h(placeholder) + '</div>' : '') + oNhap +
      '<button class="btn" data-y style="margin-top:12px">Xác nhận</button>' +
      '<button class="btn gh" data-n style="margin-top:var(--ui-kh-8,9px)">Huỷ</button></div>';
    document.body.appendChild(ov);
    var ta = ov.querySelector('.nt'); setTimeout(function () { ta.focus(); if (kieu) ta.select(); }, 120);
    function xong() { var v = ta.value.trim(); ov.remove(); res(v); }
    if (kieu) ta.onkeydown = function (e) { if (e.key === 'Enter') { e.preventDefault(); xong(); } };
    ov.onclick = function (e) {
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); res(null); }
      if (e.target.hasAttribute('data-y')) xong();
    };
  });
}


/* ==================== PWA: biểu tượng màn hình chính và thông báo đẩy ====

Anh Việt 20/08/2026: *"Khi user dùng tính năng 'Add to Homescreen', hiện tại
đang mất logo thương hiệu"* và *"Khi có một phiếu mới chuyển sang trạng thái
chờ duyệt của đúng User đó, hệ thống phải bắn notification làm rung điện
thoại"*.

Trang /bep không nằm trong git (nó là một Page trên site), nên không chèn
được thẻ <link rel="manifest"> vào HTML gốc. Thay vào đó chèn từ đây bằng
JavaScript - hiệu lực y hệt, mà mã nguồn vẫn nằm trong git. */

var PWA_MAU = '#50DBF2';   /* nen that cua tep logo 2025, trung .vh cua app */
/* Mau vo app (vung dong ho, thanh trinh duyet) khi bat giao dien moi: TRUNG
   mau dau trang ui-b (--ui-header-tint) va giao_dien.MAU_VO_APP. Dat o day,
   khong o phan 81, vi pwaGan chay luc nap phan 00 (xem BAY THU TU NAP o 81). */
var PWA_MAU_UIB = '#EAF4F3';

/* Dat meta theme-color theo giao dien DANG HIEN (Codex UI01). May chu da chen
   meta mau ui-b khi bat; lech phien ban thi uiBNap go lop ui-b va goi lai ham
   nay de vo app ve mau cu. */
function pwaDatMau() {
  var laUiB = false;
  try { laUiB = document.documentElement.classList.contains('ui-b'); } catch (e) { }
  try {
    var mau = laUiB ? PWA_MAU_UIB : PWA_MAU;
    var m = document.querySelector('meta[name="theme-color"]');
    if (!m) {
      m = document.createElement('meta');
      m.name = 'theme-color';
      document.head.appendChild(m);
    }
    if (m.content !== mau) m.content = mau;
  } catch (e) { }
}
/* Số ở góc biểu tượng app ngoài màn hình (anh Việt 31/12/2026: "giống như là các app chat").
   Cùng con số với chuông. iPhone từ 16.4 (đã thêm app ra màn hình chính, đã cho thông báo) và máy
   tính Chrome, Edge có lệnh này; Android không có, máy tự hiện dấu khi còn thông báo chưa mở. */
function pwaSoGoc(n) {
  try {
    if (!navigator.setAppBadge) return;
    var p = n > 0 ? navigator.setAppBadge(n) : navigator.clearAppBadge();
    if (p && p.catch) p.catch(function () { });
  } catch (e) { }
}
var PWA_DA_GAN = 0;         /* de bo kiem thu doc duoc rang ham DA CHAY */

function pwaGan() {
  PWA_DA_GAN = 1;
  try {
    if (!document.querySelector('link[rel="manifest"]')) {
      var l = document.createElement('link');
      l.rel = 'manifest';
      l.href = '/manifest.json';
      document.head.appendChild(l);
    }
    /* Màu thanh trạng thái trên điện thoại, cho khớp thanh tiêu đề app. */
    pwaDatMau();
    /* iOS không đọc manifest cho biểu tượng, nó đọc apple-touch-icon, và nó
       muốn đúng 180x180. Thiếu thẻ này là iPhone tự chụp màn hình trang làm
       biểu tượng, và đó chính là cái "mất logo" anh Việt thấy.

       iOS cũng KHÔNG đọc lại thẻ này sau khi đã thêm ra màn hình chính. Ai
       đã thêm nhầm biểu tượng trắng thì phải xoá đi rồi thêm lại. */
    if (!document.querySelector('link[rel="apple-touch-icon"]')) {
      var a = document.createElement('link');
      a.rel = 'apple-touch-icon';
      a.setAttribute('sizes', '180x180');
      a.href = '/assets/vagabond/pwa/icon-180.png';
      document.head.appendChild(a);
    }
    /* Safari cũ đọc hai thẻ này để mở app không có thanh địa chỉ. */
    if (!document.querySelector('meta[name="apple-mobile-web-app-capable"]')) {
      var c = document.createElement('meta');
      c.name = 'apple-mobile-web-app-capable';
      c.content = 'yes';
      document.head.appendChild(c);
      var t = document.createElement('meta');
      t.name = 'apple-mobile-web-app-title';
      t.content = 'ERP The Vagabond';
      document.head.appendChild(t);
    }
    if (navigator.serviceWorker) {
      navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(function () { });
      navigator.serviceWorker.addEventListener('message', function (e) {
        if (e.data && e.data.vgb_mo) try { vgbMoTuThongBao(e.data.vgb_mo); } catch (er) { }
      });
    }
  } catch (e) { }
}

/* GỌI NGAY LÚC NẠP TỆP, khong doi __boot.

   Vi sao: ban v242 co du ham pwaGan nhung KHONG CHO NAO GOI no, nen khong
   the manifest nao duoc chen, va anh Viet bao "Logo van chua hien khi them
   vao man hinh chinh". Bo kiem thu luc do chi soi rang trong than ham co
   chu manifest, nen no xanh trong khi tinh nang chet.

   Dat o day chu khong trong __boot vi hai le. Mot, iOS doc the
   apple-touch-icon ngay luc nguoi ta bam Chia se roi Them vao man hinh
   chinh, viec do co the xay ra truoc khi dang nhap xong. Hai, __boot co
   nhanh thoat som (reset(scrLogin)) nen dat trong do la mat luon o man
   dang nhap. */
if (typeof document !== 'undefined' && document.head) pwaGan();

/* HOP THOAI DUNG CHUNG: ban phim, ten nut dong, focus (Codex UI05).

   Moi lop phu .sh (bang truot sheet, hopKhung, confirmSheet, promptSheet va
   cac hop rieng cua tung man) di qua MOT cho nay, khong sua 83 ham hop thoai:
   - lop phu la role=dialog co ten lay tu tieu de;
   - nut dong (.x, chu x) co role=button, ten "Đóng", bam duoc bang Enter/Space;
   - focus vao khung hop khi mo (KHONG vao o nhap: tren dien thoai la bat ban
     phim ao), tra ve nut da mo khi dong;
   - Escape chi dong LOP TREN CUNG, va KHONG dong hop dang co o nhap da sua
     (khong lam mat chu nguoi dung vua go);
   - Tab di vong trong hop tren cung.
   Khong doi hinh: chi them thuoc tinh va xu ly phim. */
var HOP_MO = [];
/* Phan tu vua bam (chuot, cham): nhieu nut mo hop la the span khong nhan focus, nen
   document.activeElement van la body. Lay phan tu do lam "nut da mo" de tra focus. */
var HOP_BAM = null;
function hopTren() {
  var ds = document.querySelectorAll('.sh');
  for (var i = ds.length - 1; i >= 0; i--) if (ds[i].isConnected && ds[i].style.display !== 'none') return ds[i];
  return null;
}
function hopDanhDau(ov) {
  if (!ov || ov.nodeType !== 1 || ov.getAttribute('data-hop')) return;
  ov.setAttribute('data-hop', '1');
  try {
    ov.setAttribute('role', 'dialog');
    ov.setAttribute('aria-modal', 'true');
    var td = ov.querySelector('.shh b, .shb > div > b, .shb > div:first-child');
    var ten = td ? (td.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 80) : '';
    if (ten) ov.setAttribute('aria-label', ten);
    hopTenNutDong(ov);
    /* Hop co the da tu dat focus vao o tim cua no truoc khi toi day: khi do focus dang O TRONG
       hop, khong phai nut da mo. Lay phan tu vua bam hay vua nhan phim ben ngoai hop. */
    var mo = document.activeElement;
    if (!mo || mo === document.body || ov.contains(mo)) {
      mo = (HOP_BAM && HOP_BAM.isConnected && !ov.contains(HOP_BAM)) ?
        (HOP_BAM.closest('button, a, [role=button], [data-go], [tabindex]') || HOP_BAM) : null;
    }
    HOP_MO.push({ ov: ov, mo: (mo && mo !== document.body) ? mo : null });
    var box = ov.querySelector('.shb') || ov;
    if (!ov.contains(document.activeElement)) {
      if (!box.hasAttribute('tabindex')) box.setAttribute('tabindex', '-1');
      try { box.focus({ preventScroll: true }); } catch (e) { }
    }
  } catch (e) { }
}
/* Nut dong ve bang div chu x: cho no ten va vai tro nut. */
function hopTenNutDong(goc) {
  var ds = goc.querySelectorAll('.x, .shh .x');
  for (var i = 0; i < ds.length; i++) {
    var x = ds[i];
    /* data-phim: phan tu do bo nay gan vai tro nut, nen bo nay lo phim Enter, Space cho no. */
    if (x.tagName !== 'BUTTON' && !x.getAttribute('role')) { x.setAttribute('role', 'button'); x.setAttribute('data-phim', '1'); }
    if (x.tagName !== 'BUTTON' && !x.hasAttribute('tabindex')) x.setAttribute('tabindex', '0');
    if (!x.getAttribute('aria-label')) x.setAttribute('aria-label', 'Đóng');
  }
}
function hopDaDong(ov) {
  for (var i = HOP_MO.length - 1; i >= 0; i--) {
    if (HOP_MO[i].ov !== ov) continue;
    var mo = HOP_MO[i].mo;
    HOP_MO.splice(i, 1);
    /* v700 (Codex #631 UI104): chọn xong, màn thường VẼ LẠI form (ô Dịp ở Tặng quà, ô chọn kho...), nút đã
       mở hộp bị thay bằng nút mới cùng id. Trả tiêu điểm về nút mới, xem vgbGiuTieuDiem. */
    vgbGiuTieuDiem(mo);
    return;
  }
}
/* v704 (Codex #631 UI104, UI107): sau một thao tác làm màn VẼ LẠI (chọn trong hộp, bấm chip lọc bằng
   Enter hay Space), phần tử cũ bị thay bằng phần tử mới cùng khoá, tiêu điểm rơi về body. Trả tiêu điểm về
   phần tử mới; thử lại sau 60 và 300 ms cho màn vẽ lại muộn (đợi máy chủ). Chỉ trả khi tiêu điểm đang lạc
   (body hoặc phần tử đã rời trang), không giành tiêu điểm người dùng hay một hộp vừa mở đã đặt. */
/* v707 (#631 UI107 lượt 02/12): màn vẽ lại sau khi hỏi máy chủ (Đối soát chuyển khoản, Xuất bán sỉ) có thể
   mất hơn một giây, nên thử thêm tới 3 giây; người dùng bấm phím hay chạm chỗ khác thì thôi (vgbGiuTieuDiem.lan). */
function vgbGiuTieuDiem(cu) {
  if (!cu) return;
  var lan = vgbGiuTieuDiem.lan || 0;
  var thu = function () {
    if ((vgbGiuTieuDiem.lan || 0) !== lan) return;
    var dangO = document.activeElement;
    if (dangO && dangO !== document.body && dangO.isConnected) return;
    var d = hopNutThay(cu);
    if (!d) return;
    /* v952: chip vừa chọn nằm trong ô đã thu lại thì tiêu điểm về chip gọn của bộ lọc đó. */
    var oThu = d.closest ? d.closest('[data-lcgo]') : null;
    if (oThu && oThu.hasAttribute('hidden')) d = oThu.parentNode.querySelector('[data-lcgn="' + oThu.getAttribute('data-lcgo') + '"]') || d;
    /* v707: nút vừa bấm mở một hộp thì để tiêu điểm cho hộp, không kéo về nút nằm dưới hộp. */
    var ov = typeof hopTren === 'function' ? hopTren() : null;
    if (ov && !ov.contains(d)) return;
    try {
      /* Lần thử đầu chạy NGAY sau khi màn vẽ lại, trước bộ theo dõi DOM: chip mới chưa có tabindex. Gắn vai nút
         trước (tabindex 0), không thì dòng dưới đặt -1 và chip rời khỏi thứ tự Tab (bắt bằng Chromium, v704). */
      vgbChipPhim(d);
      if (!d.hasAttribute('tabindex') && !/^(BUTTON|A|INPUT|SELECT|TEXTAREA)$/.test(d.tagName)) d.setAttribute('tabindex', '-1');
      d.focus({ preventScroll: true });
    } catch (e) { }
  };
  thu(); [60, 300, 700, 1500, 3000].forEach(function (ms) { setTimeout(thu, ms); });
}
/* Phần tử cũ nếu còn trên trang; không thì phần tử mới cùng id; không thì cùng ĐỦ bộ khoá data-* (chip
   Lệnh sản xuất data-f="bep" data-v="..." có nhiều chip chung data-f, chỉ khớp một khoá là trỏ nhầm chip
   đầu nhóm); cuối cùng mới tới khoá data-* đầu tiên như bản v700. */
function hopNutThay(mo) {
  if (!mo) return null;
  if (mo.isConnected) return mo;
  if (mo.id) { var x = document.getElementById(mo.id); if (x) return x; }
  var tt = mo.attributes || [], khoa = [];
  for (var i = 0; i < tt.length; i++) {
    var n = tt[i].name;
    if (n.indexOf('data-') !== 0 || /^data-(phim|hop|chipchon)$/.test(n)) continue;
    khoa.push('[' + n + '="' + String(tt[i].value).replace(/["\\]/g, '\\$&') + '"]');
  }
  if (!khoa.length) return null;
  /* v707 (#631 UI107): cùng bộ khoá có thể xuất hiện hai lần (ô số ở thẻ tóm tắt và chip lọc cùng một khoá).
     Ưu tiên phần tử cùng thẻ và cùng lớp đầu với phần tử cũ (lớp sau đổi theo chọn: posc thành posc posc-on),
     không thì lấy cái đầu. */
  var lopDau = function (x) { return String(x.className || '').split(/\s+/)[0]; };
  try {
    var dsDu = document.querySelectorAll(khoa.join(''));
    for (var c = 0; c < dsDu.length; c++) if (dsDu[c].tagName === mo.tagName && lopDau(dsDu[c]) === lopDau(mo)) return dsDu[c];
    if (dsDu.length) return dsDu[0];
  } catch (e) { }
  for (var k = 0; k < khoa.length; k++) {
    try { var y = document.querySelector(khoa[k]); if (y) return y; } catch (e) { }
  }
  return null;
}
/* Hop co o nhap nguoi dung DA SUA thi Escape khong dong. */
function hopDangSua(ov) {
  var o = ov.querySelectorAll('input, textarea');
  for (var i = 0; i < o.length; i++) {
    var t = o[i].type;
    if (t === 'checkbox' || t === 'radio' || t === 'search' || t === 'hidden') continue;
    if (o[i].id === 'hcTim' || o[i].classList.contains('tim')) continue;
    if (o[i].value !== o[i].defaultValue) return true;
  }
  return false;
}
function hopDong(ov) {
  var x = ov.querySelector('.x, [data-hcx], [data-n]');
  if (x) { x.click(); return; }
  /* Khong co nut dong: bam ra ngoai khung, dung duong dong cua chinh hop. */
  try { ov.dispatchEvent(new MouseEvent('click', { bubbles: true })); } catch (e) { }
}
function hopPhim(e) {
  vgbGiuTieuDiem.lan = (vgbGiuTieuDiem.lan || 0) + 1;
  var ov = hopTren();
  if (e.key === 'Escape' || e.key === 'Esc') {
    if (ov) {
      if (hopDangSua(ov)) return;
      e.preventDefault(); e.stopPropagation();
      hopDong(ov);
      return;
    }
    var tl = document.getElementById('tlKhung');
    if (tl && tl.style.display !== 'none' && tl.style.display !== '' && typeof tlDong === 'function') { e.preventDefault(); tlDong(); }
    return;
  }
  var dich = e.target;
  /* Codex #604: chi bam ho phan tu mang data-phim (khong co xu ly phim rieng). Phan tu co
     onkeydown rieng (vi du tieu de dai o dau trang ui-b) tu lo, bam ho la doi trang thai hai lan. */
  if ((e.key === 'Enter' || e.key === ' ') && dich && dich.hasAttribute && dich.hasAttribute('data-phim') && dich.tagName !== 'BUTTON') {
    e.preventDefault(); dich.click();
    /* v704 (Codex #631 UI107): chip lọc vẽ lại cả màn, tiêu điểm về body. Giữ ở chip mới cùng khoá. */
    vgbGiuTieuDiem(dich);
    return;
  }
  /* v707 (#631 UI107, lượt 02/12): chip lọc dạng thẻ BUTTON (Đối soát chuyển khoản, Xuất bán sỉ, Tính tiền...)
     trình duyệt tự bấm khi Enter hay Space, màn vẽ lại và tiêu điểm cũng rơi về body. Không bấm hộ (bấm hai lần),
     chỉ trả tiêu điểm về nút mới cùng khoá. Chỉ áp cho nút bật tắt (có aria-pressed) hay nút .chip, .posc. */
  if ((e.key === 'Enter' || e.key === ' ') && dich && dich.tagName === 'BUTTON' &&
    (dich.hasAttribute('aria-pressed') || (dich.classList && (dich.classList.contains('chip') || dich.classList.contains('posc'))))) {
    vgbGiuTieuDiem(dich);
    return;
  }
  if (e.key === 'Tab' && ov) {
    var f = Array.prototype.filter.call(ov.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'), function (n) {
      return !n.disabled && n.offsetParent !== null;
    });
    if (!f.length) return;
    var dau = f[0], cuoi = f[f.length - 1];
    if (!ov.contains(document.activeElement)) { e.preventDefault(); dau.focus(); }
    else if (e.shiftKey && document.activeElement === dau) { e.preventDefault(); cuoi.focus(); }
    else if (!e.shiftKey && document.activeElement === cuoi) { e.preventDefault(); dau.focus(); }
  }
}
/* v700 (Codex #631 UI103): chip lọc dựng bằng div (Lệnh sản xuất data-t, data-f, Phiếu yêu cầu...)
   bấm chuột được nhưng Tab bỏ qua, Enter không lọc. Mọi .chip không phải thẻ button mà có khoá data-*,
   id hay onclick (chip để bấm) được gắn vai nút, tabindex, data-phim (bộ phím chung bấm hộ Enter, Space)
   và aria-pressed theo lớp on. Chip chỉ để đọc (không khoá) giữ nguyên. Chạy ở cả hai giao diện. */
function vgbChipPhim(goc) {
  if (!goc || goc.nodeType !== 1) return;
  var ds = goc.matches && goc.matches('.chip') ? [goc] : [];
  if (goc.querySelectorAll) ds = ds.concat(Array.prototype.slice.call(goc.querySelectorAll('.chip')));
  for (var i = 0; i < ds.length; i++) {
    var c = ds[i];
    if (c.tagName === 'BUTTON' || (c.closest && c.closest('button'))) continue;
    var bam = !!(c.id || c.onclick || c.getAttribute('onclick'));
    for (var j = 0; !bam && j < c.attributes.length; j++) {
      var n = c.attributes[j].name;
      if (n.indexOf('data-') === 0 && n !== 'data-phim') bam = true;
    }
    if (!bam) continue;
    if (!c.hasAttribute('role')) c.setAttribute('role', 'button');
    if (!c.hasAttribute('tabindex')) c.setAttribute('tabindex', '0');
    c.setAttribute('data-phim', '1');
    c.setAttribute('aria-pressed', c.classList.contains('on') ? 'true' : 'false');
  }
}
function hopGan() {
  if (typeof MutationObserver === 'undefined' || !document.body || hopGan.da) return;
  hopGan.da = 1;
  new MutationObserver(function (ds) {
    /* v912 (nhân viên 18/12 "thêm món 15-20 giây"): trước đây gọi hopTenNutDong(hộp) cho TỪNG nút thêm
       vào trong hộp, mỗi lần quét cả hộp: bảng Chọn món vẽ lại 800 dòng là 800 lần quét 800 dòng. Nay gom
       các hộp có nút mới, quét mỗi hộp một lần sau vòng lặp. */
    var hopMoi = [];
    for (var i = 0; i < ds.length; i++) {
      var them = ds[i].addedNodes, bot = ds[i].removedNodes, j;
      for (j = 0; j < them.length; j++) {
        var n = them[j];
        if (n.nodeType !== 1) continue;
        vgbChipPhim(n);
        if (n.classList.contains('sh')) hopDanhDau(n);
        else if (n.querySelectorAll) {
          var t = n.querySelectorAll('.sh');
          for (var k = 0; k < t.length; k++) hopDanhDau(t[k]);
          var ov = n.closest && n.closest('.sh');
          if (ov && hopMoi.indexOf(ov) < 0) hopMoi.push(ov);
        }
      }
      for (j = 0; j < bot.length; j++) if (bot[j].nodeType === 1 && bot[j].getAttribute && bot[j].getAttribute('data-hop')) hopDaDong(bot[j]);
    }
    for (var h2 = 0; h2 < hopMoi.length; h2++) hopTenNutDong(hopMoi[h2]);
  }).observe(document.body, { childList: true, subtree: true });
  document.addEventListener('keydown', hopPhim, true);
  document.addEventListener('pointerdown', function (e) { vgbGiuTieuDiem.lan = (vgbGiuTieuDiem.lan || 0) + 1; HOP_BAM = e.target && e.target.nodeType === 1 ? e.target : null; }, true);
  document.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target && e.target.nodeType === 1) HOP_BAM = e.target;
  }, true);
}
try {
  if (typeof document !== 'undefined') {
    if (document.body) hopGan();
    else if (document.addEventListener) document.addEventListener('DOMContentLoaded', hopGan);
  }
} catch (e) { }

/* Xin quyền thông báo. CỐ Ý không gọi ngay lúc mở app.

   Trình duyệt chỉ cho hỏi MỘT lần: người dùng bấm Chặn là chặn vĩnh viễn,
   muốn mở lại phải vào phần cài đặt của trình duyệt tìm từng mục. Nên chỉ
   hỏi khi người ta đã cài app ra màn hình chính, tức là đã tỏ ý muốn dùng
   lâu dài, đúng như anh Việt dặn. */
function pwaDaCaiRaManHinh() {
  try {
    return window.matchMedia('(display-mode: standalone)').matches ||
      window.navigator.standalone === true;
  } catch (e) { return false; }
}

async function pwaXinQuyenThongBao(batBuocHoi) {
  try {
    if (!('Notification' in window) || !navigator.serviceWorker) return 'khong_ho_tro';
    if (Notification.permission === 'granted') return await pwaDangKyDay();
    if (Notification.permission === 'denied') return 'da_chan';
    if (!batBuocHoi && !pwaDaCaiRaManHinh()) return 'chua_cai';
    var q = await Notification.requestPermission();
    if (q !== 'granted') return 'tu_choi';
    return await pwaDangKyDay();
  } catch (e) { return 'loi'; }
}

/* ===== v1008: hộp hỏi quyền trên điện thoại (anh Việt 24/12/2026) =====
   Trước đây app tự gọi hộp hỏi thông báo sau 1,5 giây, không qua lượt bấm nào nên iPhone bỏ qua, và máy chưa
   thêm app ra màn hình chính thì im lặng luôn. Nay trang chủ mở một hộp nói rõ còn thiếu quyền nào; bấm
   Cho phép thì điện thoại hỏi lần lượt. Wifi không cần quyền của điện thoại.
   v1059 (anh Việt 25/12/2026 "nhắc liên tục cho đến khi phải bật thông báo"): lần nào mở app cũng nhắc, đang mở thì
   cách nhau 15 phút, ở mọi màn; máy tính cũng được nhắc nhưng chỉ về thông báo. Từ v1231 điện thoại chưa bật thì khoá app
   (qdPhaiKhoa bên dưới), máy tính vẫn chỉ nhắc.
   v1101 (anh Việt 27/12/2026 "hiển thị liên tục cho đến khi nào các bạn đồng ý mỗi khi vào app"): hộp này nhắc thêm
   các mục đồng ý chấm công đang tắt. Trước đó ai tắt mục ghi vị trí thì chính hộp này cũng thôi hỏi vị trí, nên
   người cần nhắc nhất lại không bao giờ được nhắc. Quay lại app sau một phút cũng tính là một lần vào app. */
var QD_GIAN = 15 * 60000, QD_LAN = 0, QD_VANG = 60000;
/* Ngoài trang chủ thì đợi người dùng ngừng tay nửa phút mới nhắc: hộp bật lên giữa lúc đang bấm Ghi nhận thanh toán,
   In bill là bấm trượt (ca kiểm Hồ sơ thanh toán trên ERPNext thật bắt được). */
var QD_NGHI = 30000, QD_CHAM = Date.now();

/* Mục đồng ý chấm công: khoá trùng O_DONG_Y của cham_cong.py. */
var QD_DY = {
  vi_tri: ['📍', 'Ghi vị trí và mạng Wifi lúc chấm công', 'Để biết bạn chấm ở tiệm. Chỉ đúng lúc bấm, không theo dõi liên tục.'],
  thiet_bi: ['📱', 'Đăng ký điện thoại chấm công', 'Để không ai chấm thay bạn. Đổi điện thoại thì quản lý duyệt.'],
  anh: ['📷', 'Chụp ảnh khuôn mặt lúc chấm công', 'Để xác nhận đúng người chấm. Chỉ quản lý, Kế toán phụ trách lương và giám đốc xem được.']
};
/* THUẦN: còn thiếu gì, mục đồng ý chấm công đứng trước rồi tới quyền của máy. m: { dy, dien_thoai, ios, da_cai, co_day,
   tb, vt, hoi_vt }. Trả [{ k, tt }], tt: can (bấm nút là được), chan (đã chặn, phải vào Cài đặt), lam (phải tự làm một bước). */
function qdThieu(m) {
  return (m.dy || []).filter(function (k) { return QD_DY[k]; }).map(function (k) { return { k: 'dy_' + k, tt: 'can' }; }).concat(qdThieuQuyen(m));
}
function qdThieuQuyen(m) {
  if (!m.dien_thoai) return !m.co_day || !m.tb || m.tb === 'granted' ? [] : [{ k: 'tb', tt: m.tb === 'denied' ? 'chan' : 'can' }];
  if (m.ios && !m.da_cai) return [{ k: 'cai', tt: 'lam' }];
  var ra = [];
  if (!m.co_day) ra.push({ k: 'doi_trinh_duyet', tt: 'lam' });
  else if (m.tb === 'denied') ra.push({ k: 'tb', tt: 'chan' });
  else if (m.tb !== 'granted') ra.push({ k: 'tb', tt: 'can' });
  if (m.hoi_vt && m.vt === 'denied') ra.push({ k: 'vt', tt: 'chan' });
  else if (m.hoi_vt && m.vt === 'prompt') ra.push({ k: 'vt', tt: 'can' });
  return ra;
}
/* THUẦN: tên và câu chữ của một dòng. */
function qdLaDongY(x) { return x.k.indexOf('dy_') === 0; }
function qdChu(x, ios) {
  if (qdLaDongY(x)) return QD_DY[x.k.slice(3)].slice(1);
  if (x.k === 'cai') return ['Thêm app ra màn hình chính', 'iPhone chỉ cho bật thông báo khi mở app từ màn hình chính. Mở trang này bằng Safari, bấm nút Chia sẻ, chọn Thêm vào MH chính, rồi mở app từ biểu tượng mới.'];
  if (x.k === 'doi_trinh_duyet') return ['Thông báo', ios ? 'iPhone này chưa nhận được thông báo của app. Vào Cài đặt, Cài đặt chung, Cập nhật phần mềm rồi mở lại app.' : 'Trình duyệt này không nhận được thông báo. Mở app bằng Chrome.'];
  var tb = x.k === 'tb';
  if (x.tt === 'can') return tb ? ['Thông báo', 'Hết ca nhắc bạn Ra ca để khỏi mất công. Báo lịch mới, ca nhường, việc chờ bạn.'] : ['Vị trí', 'Chỉ dùng đúng lúc bấm chấm công, không theo dõi liên tục.'];
  if (tb) return ['Thông báo đang bị chặn', ios ? 'Mở Cài đặt của iPhone, chọn Thông báo, chọn app The Vagabond, bật Cho phép thông báo.' : 'Trong Chrome, bấm biểu tượng bên trái địa chỉ trang, chọn Quyền, bật Thông báo. App đã cài: giữ biểu tượng app, chọn Thông tin ứng dụng, Thông báo.'];
  return ['Vị trí đang bị chặn', ios ? 'Mở Cài đặt của iPhone, chọn Quyền riêng tư & Bảo mật, Dịch vụ định vị, Trang web Safari, chọn Khi dùng ứng dụng.' : 'Trong Chrome, bấm biểu tượng bên trái địa chỉ trang, chọn Quyền, bật Vị trí.'];
}
function qdLuu(k, v) { try { if (v == null) return localStorage.getItem(k) || ''; localStorage.setItem(k, v); } catch (e) { } return ''; }
function qdLaDienThoai() { return Math.min(screen.width, screen.height) <= 500 && /iPhone|Android/i.test(navigator.userAgent || ''); }
/* t: kết quả thong_bao.tinh_hinh, không có thì chỉ đọc quyền của máy. */
async function qdDocMay(t) {
  var ua = navigator.userAgent || '', hoiVt = t && t.hoi_vi_tri, ban = ua.match(/iPhone OS (\d+)_(\d+)/);
  var m = { dy: (t && t.dong_y_tat) || [], dien_thoai: qdLaDienThoai(), ios: /iPhone/i.test(ua), da_cai: pwaDaCaiRaManHinh(),
    co_day: 'Notification' in window && 'PushManager' in window && !!navigator.serviceWorker, tb: 'Notification' in window ? Notification.permission : '', vt: '', hoi_vt: +hoiVt ? 1 : 0,
    ios_cu: ban && (+ban[1] < 16 || (+ban[1] === 16 && +ban[2] < 4)) ? 1 : 0, bat_khoa: t && +t.khoa_app ? 1 : 0, co_iphone: t && +t.may_iphone ? 1 : 0 };
  try { m.vt = (await navigator.permissions.query({ name: 'geolocation' })).state; } catch (e) { }
  /* iPhone hỏi vị trí lại theo từng lần mở app nên vẫn báo prompt sau khi đã cho phép: nhớ lần đã cho. */
  if (m.vt === 'prompt' && qdLuu('vgb_qd_vt')) m.vt = 'granted';
  return m;
}
function qdXinViTri() {
  return new Promise(function (ok) {
    var xong = 0;
    function tra(v) { if (!xong) { xong = 1; if (v) qdLuu('vgb_qd_vt', '1'); ok(v); } }
    /* Mã 1 là từ chối. Mã khác là đã cho phép nhưng chưa bắt được vị trí. */
    try { navigator.geolocation.getCurrentPosition(function () { tra(1); }, function (e) { tra(e && e.code !== 1 ? 1 : 0); }, { timeout: 8000, maximumAge: 600000 }); }
    catch (e) { tra(0); }
  });
}
function qdVe(m, thieu, k) {
  var dy = thieu.filter(qdLaDongY), quyen = thieu.length > dy.length;
  var dan = dy.length ? 'Bạn chưa đồng ý đủ nên chưa Vào ca, Ra ca được.' : m.dien_thoai ? 'App cần các quyền này để báo việc và chấm công đúng.' : 'Bật để không lỡ việc cần xử lý.';
  var than = '<div style="font-size:14px;color:var(--ui-text-2,#475467);line-height:1.5;margin-bottom:4px">' + dan + ' Hộp này còn hiện lại mỗi lần vào app tới khi ' + (dy.length ? 'đồng ý và bật đủ' : 'bật xong') + '.</div>' +
    thieu.map(function (x) {
      var c = qdChu(x, m.ios), ic = qdLaDongY(x) ? QD_DY[x.k.slice(3)][0] : x.k === 'vt' ? '📍' : x.k === 'cai' ? '📱' : '🔔';
      return '<div data-qd="' + x.k + '" style="display:flex;flex-direction:row;gap:12px;align-items:flex-start;padding:12px 0;border-top:1px solid #f2f4f7"><span aria-hidden="true" style="font-size:22px;width:28px;text-align:center;flex:none">' + ic + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;color:' + (x.tt === 'chan' ? 'var(--ui-loi,#b42318)' : 'var(--ui-ink,#101828)') + '">' + h(c[0]) + '</div>' +
        '<div style="font-size:14px;color:var(--ui-text-2,#475467);line-height:1.5;margin-top:2px">' + h(c[1]) + '</div></div></div>';
    }).join('') + (dy.length ? '<button type="button" class="btn gh" data-qddoc="1" style="margin:4px 0 0;min-height:44px">Đọc đủ nội dung đồng ý</button>' : '');
  var can = thieu.some(function (x) { return x.tt === 'can'; }), canQuyen = thieu.some(function (x) { return x.tt === 'can' && !qdLaDongY(x); });
  if (k) k.dong();
  k = hopKhung(dy.length ? 'Đồng ý để chấm công' + (quyen ? ' và bật quyền' : '') : m.dien_thoai ? 'Bật quyền cho điện thoại này' : 'Bật thông báo cho máy tính này', than, '<button type="button" class="btn gh" data-qdsau="1" style="flex:1;margin:0;min-height:48px">' + (can ? 'Để sau' : 'Đã hiểu') + '</button>' +
    (can ? '<button type="button" class="btn" data-qdcho="1" style="flex:2;margin:0;min-height:48px">' + (dy.length ? (canQuyen ? 'Đồng ý và cho phép' : 'Đồng ý') : 'Cho phép') + '</button>' : ''));
  var dang = 0;
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x') || e.target.closest('[data-qdsau]')) { k.dong(); return; }
    if (e.target.closest('[data-qddoc]')) { k.dong(); go(scrCc); return; }
    if (!e.target.closest('[data-qdcho]') || dang) return;
    dang = 1;
    var kq = '';
    /* Thông báo phải hỏi TRƯỚC, ngay trong lượt bấm; vị trí không cần lượt bấm nên hỏi sau. */
    if (thieu.some(function (x) { return x.k === 'tb' && x.tt === 'can'; })) kq = await pwaXinQuyenThongBao(1);
    var t2 = { hoi_vi_tri: m.hoi_vt, dong_y_tat: [] };
    if (dy.length) {
      try { t2 = await api('vagabond.cham_cong.dong_y_them', { muc: JSON.stringify(m.dy) }); }
      catch (er) { toast(errMsg(er), 5000); dang = 0; return; }
      /* Màn Chấm công đang mở sau hộp còn giữ lựa chọn cũ: tải lại để lượt chấm kế tiếp ghi đủ. */
      if (document.querySelector('[data-ccdythe]')) go(scrCc, true);
    }
    /* Vừa đồng ý ghi vị trí thì tới lượt điện thoại hỏi quyền vị trí. */
    var m2 = await qdDocMay(t2);
    if (qdThieu(m2).some(function (x) { return x.k === 'vt' && x.tt === 'can'; })) { await qdXinViTri(); m2 = await qdDocMay(t2); }
    var con = qdThieu(m2);
    if (con.length) { qdVe(m2, con, k); return; }
    k.dong();
    if (kq === 'loi' || kq === 'chua_khai_khoa') toast('Đã cho phép nhưng máy này chưa đăng ký được thông báo. Mở lại app để thử lại.', 5000);
    else toast(dy.length ? 'Đã lưu đồng ý' + (quyen ? ' và bật đủ quyền' : '') + '. Giờ Vào ca, Ra ca được.' : m.dien_thoai ? 'Đã bật đủ quyền cho điện thoại này.' : 'Đã bật thông báo cho máy tính này.', 3000);
  };
  return k;
}
function qdBan() { return document.getElementById('qdKhoa') || document.querySelector('.sh') || document.querySelector('[data-ccdyok]') || qdDangGo() || (!tcConO(TC_LUOT) && Date.now() - QD_CHAM < QD_NGHI); }
async function qdNhac() {
  /* Đang gõ, đang bấm việc, đang đọc lời đồng ý hay đang mở hộp khác thì không chen, nhịp sau nhắc. */
  var ban = qdBan;
  if ((QD_LAN && Date.now() - QD_LAN < QD_GIAN) || ban()) return;
  /* Mục đồng ý chỉ máy chủ biết nên lần vào app nào cũng hỏi; hỏi hỏng thì đợi nhịp sau, không gọi dồn. */
  var truoc = QD_LAN, t; QD_LAN = Date.now();
  t = await api('vagabond.thong_bao.tinh_hinh', {});
  var m = await qdDocMay(t), thieu = qdThieu(m);
  if (thieu.length && ban()) { QD_LAN = truoc; return; }
  if (!thieu.length) return;
  qdVe(m, thieu);
}
/* v1057: ngay sau lượt Vào ca, máy chưa nhận được thông báo thì mời bật, 3 ngày một lần: hết ca app mới nhắc Ra ca được. */
async function qdMoiSauVao() {
  /* Chung một nhịp với qdNhac (v1059): vừa nhắc rồi thì thôi, mời xong thì nhịp nhắc tính lại từ đây. */
  if (QD_LAN && Date.now() - QD_LAN < QD_GIAN) return;
  if (Date.now() - (+qdLuu('vgb_qd_vao') || 0) < 3 * 86400000) return;
  var m = await qdDocMay(null), thieu = qdThieu(m);
  if (!thieu.length || document.querySelector('.sh') || !document.querySelector('[data-cccham]')) return;
  qdLuu('vgb_qd_vao', String(Date.now()));
  QD_LAN = Date.now();
  qdVe(m, thieu);
}
function qdDangGo() { var a = document.activeElement; return !!(a && /^(INPUT|TEXTAREA|SELECT)$/i.test(a.tagName || '')); }
/* Gắn một lần sau đăng nhập: nhắc lúc mở app, lúc quay lại app, và mỗi 20 giây dò xem đã tới nhịp nhắc chưa. */
function qdGan() {
  if (qdGan.roi) return;
  qdGan.roi = 1;
  qdKhoaDo().catch(function () { });
  qdHenNhac();
  document.addEventListener('visibilitychange', function () { qdRaVao(document.hidden, Date.now()); if (!document.hidden) { qdKhoaDo().catch(function () { }); qdHenNhac(); } });
  ['pointerdown', 'keydown', 'wheel', 'touchmove'].forEach(function (s) { document.addEventListener(s, function () { QD_CHAM = Date.now(); }, { capture: true, passive: true }); });
  setInterval(function () { if (!document.hidden) qdHenNhac(); }, 20000);
}
/* Điện thoại giữ app chạy ngầm, mở lại không nạp lại trang: rời app quá một phút rồi quay lại là một lần vào app mới.
   Máy tính chuyển tab liên tục nên giữ nhịp 15 phút. */
function qdRaVao(an, luc) {
  if (an) { qdRaVao.ra = luc; return; }
  if (qdRaVao.ra && luc - qdRaVao.ra >= QD_VANG && qdLaDienThoai()) QD_LAN = DY_LAN = 0;
  qdRaVao.ra = 0;
}
function qdHenNhac() {
  clearTimeout(qdHenNhac.hen);
  qdHenNhac.hen = setTimeout(function () { qdNhac().catch(function () { }).then(dyNhac).catch(function () { }); }, 1200);
}

/* ===== v1231: khoá app khi điện thoại chưa bật thông báo (anh Việt 30/12/2026: "Không bật thông báo không cho dùng app",
   chọn "Khoá hết, chừa Vào ca, Ra ca") =====
   Màn con của qdVe: cùng phép đọc quyền, cùng câu chỉ đường, chỉ khác là không có Để sau.
   - Chỉ điện thoại của người có hồ sơ nhân viên. Máy tính, máy quầy vẫn chỉ nhắc để không dừng bán hàng.
   - Chỉ khoá khi người dùng TỰ BẬT ĐƯỢC. iPhone quá cũ, trình duyệt không có thông báo, máy chủ chưa khai khoá hay đọc hỏng
     thì không khoá: khoá người không có cách nào mở là chặn họ làm việc.
   - iPhone đã bật ở app ghim rồi mà mở link từ Zalo bằng Safari thì không khoá: Safari không bao giờ bật được thông báo.
   - Chấm công và các màn mở ra từ Chấm công luôn dùng được. */
var QD_KHOA = null, QD_KHOA_T = null;
/* THUẦN: máy này có phải khoá không. m: kết quả qdDocMay. */
function qdPhaiKhoa(m) {
  if (!m.bat_khoa || !m.dien_thoai) return false;
  if (m.ios && !m.da_cai) return !m.ios_cu && !m.co_iphone;
  return !!m.co_day && m.tb !== 'granted';
}
/* THUẦN: các bước phải làm: [{ t, p }]. ua: để biết đang ở Safari, Chrome hay trong app khác. */
function qdBuoc(m, ua) {
  if (!m.ios) return m.tb === 'denied' ? [
    { t: 'Mở phần quyền của app', p: 'Mở bằng Chrome: bấm biểu tượng bên trái địa chỉ trang, chọn Quyền. Mở từ biểu tượng app: giữ biểu tượng, chọn Thông tin ứng dụng.' },
    { t: 'Bật Thông báo', p: '' }, { t: 'Quay lại đây, bấm Kiểm tra lại', p: '' }] :
    [{ t: 'Bấm Bật thông báo ở dưới', p: '' }, { t: 'Điện thoại hỏi thì chọn Cho phép', p: '' }];
  if (m.da_cai) return m.tb === 'denied' ? [
    { t: 'Mở Cài đặt của iPhone', p: '' }, { t: 'Chọn Thông báo, chọn app The Vagabond', p: '' },
    { t: 'Bật Cho phép thông báo', p: '' }, { t: 'Quay lại đây, bấm Kiểm tra lại', p: '' }] :
    [{ t: 'Bấm Bật thông báo ở dưới', p: '' }, { t: 'iPhone hỏi thì chọn Cho phép', p: '' }];
  var safari = /Version\/[\d.]+.*Safari/.test(ua || ''), chrome = /CriOS/.test(ua || '');
  return (safari || chrome ? [] : [{ t: 'Mở trang này bằng Safari', p: 'Bấm dấu ba chấm, chọn Mở bằng Safari.' }]).concat([
    { t: 'Bấm nút Chia sẻ', p: 'Hình ô vuông có mũi tên lên. ' + (chrome ? 'Nằm cạnh địa chỉ trang.' : 'Không thấy thì bấm dấu ba chấm trước.') },
    { t: 'Chọn Thêm vào MH chính', p: 'Kéo danh sách xuống nếu chưa thấy, rồi bấm Thêm.' },
    { t: 'Mở app từ biểu tượng mới', p: 'Đã thêm từ trước thì làm luôn bước này, rồi bấm Bật thông báo.' }]);
}
/* Đọc máy chủ rồi quyết định khoá hay mở. Gọi lúc vào app và mỗi lần quay lại app. */
async function qdKhoaDo(giuCu) {
  if (!qdLaDienThoai()) return;
  if (!giuCu || !QD_KHOA_T) { try { QD_KHOA_T = await api('vagabond.thong_bao.tinh_hinh', { tb: typeof ccMaTb === 'function' ? ccMaTb() : '' }); } catch (e) { QD_KHOA_T = null; } }
  var m = await qdDocMay(QD_KHOA_T);
  QD_KHOA = qdPhaiKhoa(m) ? m : null;
  qdKhoaVe();
}
/* Màn được dùng khi đang khoá: Chấm công, mọi màn mở ra từ đó, và màn đăng nhập. */
function qdDuocDung() { return S.stack.indexOf(scrCc) >= 0 || S.stack.indexOf(scrLogin) >= 0; }
/* Hộp, nút nổi gắn thẳng vào body nên không nằm trong #vgb, và hộp còn cao hơn lớp khoá: hộp "Xác nhận nhập kho?" mở từ
   trước khi khoá vẫn bấm được (Codex #1258). Khoá thì ẩn và chặn hết; chỉ mở lại khi đã bật thông báo, không mở khi sang
   Chấm công, nên phần đang làm dở vẫn còn. Chừa câu báo, vòng chờ và hộp do chính màn khoá mở (data-qdkduoc). */
var QD_THEO = null;
function qdKhoaLop(mo) {
  Array.prototype.forEach.call(document.body.children || [], function (n) {
    if (mo) {
      if (n.vgbQdAn == null) return;
      n.removeAttribute('inert'); n.style.visibility = n.vgbQdAn; n.vgbQdAn = null;
      return;
    }
    if (n.vgbQdAn != null || /^(vgb|qdKhoa)$/.test(n.id || '') || /^(SCRIPT|STYLE|LINK)$/i.test(n.tagName) || /(^| )(tst|ld)( |$)/.test(String(n.className || '')) || n.hasAttribute('data-qdkduoc')) return;
    n.vgbQdAn = n.style.visibility || ''; n.style.visibility = 'hidden'; n.setAttribute('inert', '');
  });
  /* Việc đang chạy dở có thể mở thêm hộp sau khi đã khoá. */
  if (mo || QD_THEO || typeof MutationObserver === 'undefined') return;
  QD_THEO = new MutationObserver(function () { if (QD_KHOA && !qdDuocDung()) qdKhoaLop(); });
  QD_THEO.observe(document.body, { childList: true });
}
/* Dựng hoặc gỡ lớp khoá theo màn đang đứng. render() gọi mỗi lần đổi màn nên không đường nào đi vòng được. */
function qdKhoaVe() {
  var cu = document.getElementById('qdKhoa'), nen = document.getElementById('vgb');
  if (!QD_KHOA) qdKhoaLop(1);
  if (!QD_KHOA || qdDuocDung()) {
    if (cu) cu.remove();
    if (nen && nen.removeAttribute) nen.removeAttribute('inert');
    return;
  }
  var m = QD_KHOA, buoc = qdBuoc(m, navigator.userAgent), bamDuoc = m.da_cai || !m.ios ? m.tb !== 'denied' : false;
  /* Vẽ lại vào đúng lớp đang có: render() chạy liên tục, thay cả lớp thì chớp màn và mất chỗ đang cuộn. */
  var o = cu || document.createElement('div');
  o.id = 'qdKhoa'; o.tabIndex = -1;
  o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-labelledby', 'qdKhoaTd');
  o.style.cssText = 'position:fixed;inset:0;z-index:98;outline:none;background:var(--ui-bg,#f6f7f9);overflow-y:auto;-webkit-overflow-scrolling:touch';
  var nut = 'width:100%;margin:0;min-height:52px;font-size:16px';
  var trong = '<div style="box-sizing:border-box;max-width:460px;min-height:100%;margin:0 auto;display:flex;flex-direction:column;gap:16px;padding:calc(env(safe-area-inset-top,0px) + 32px) 20px calc(env(safe-area-inset-bottom,0px) + 20px)">' +
    '<div style="display:flex;flex-direction:column;gap:8px"><span aria-hidden="true" style="font-size:40px;line-height:1">🔔</span>' +
    '<div id="qdKhoaTd" style="font-size:24px;font-weight:800;line-height:1.25;color:var(--ui-ink,#101828)">Bật thông báo để dùng app</div>' +
    '<div style="font-size:15px;line-height:1.5;color:var(--ui-text-2,#475467)">App báo lịch làm, nhắc Ra ca và việc đang chờ bạn. Bật một lần, xong là vào được ngay.</div></div>' +
    '<ol style="list-style:none;margin:0;padding:4px 16px;background:#fff;border-radius:16px;box-shadow:0 1px 3px rgba(16,24,40,.08)">' + buoc.map(function (b, i) {
      return '<li data-qdbuoc="' + (i + 1) + '" style="display:flex;flex-direction:row;gap:12px;align-items:flex-start;padding:14px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + '">' +
        '<span aria-hidden="true" style="flex:none;width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-size:15px;font-weight:800">' + (i + 1) + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;line-height:28px;color:var(--ui-ink,#101828)">' + h(b.t) + '</div>' +
        (b.p ? '<div style="font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467)">' + h(b.p) + '</div>' : '') + '</div></li>';
    }).join('') + '</ol>' +
    '<div style="display:flex;flex-direction:column;gap:10px">' +
    (bamDuoc ? '<button type="button" class="btn" data-qdkbat="1" style="' + nut + '">Bật thông báo</button>' : m.ios && !m.da_cai ? '' : '<button type="button" class="btn" data-qdkxem="1" style="' + nut + '">Kiểm tra lại</button>') +
    '<button type="button" class="btn gh" data-qdkcc="1" style="' + nut + '">Vào ca, Ra ca</button></div>' +
    '<button type="button" data-qdkra="1" style="align-self:center;margin-top:auto;border:0;background:none;min-height:44px;padding:0 16px;font-size:14px;color:var(--ui-text-2,#475467);text-decoration:underline">Đăng xuất</button></div>';
  o.onclick = qdKhoaBam;
  if (o.vgbTrong !== trong) { o.vgbTrong = trong; o.innerHTML = trong; }
  if (!cu) { document.body.appendChild(o); if (o.focus) o.focus({ preventScroll: true }); }
  if (nen && nen.setAttribute) nen.setAttribute('inert', '');
  qdKhoaLop();
}
var qdKhoaDang = 0;
async function qdKhoaBam(e) {
  if (e.target.closest('[data-qdkcc]')) { go(scrCc); return; }
  if (e.target.closest('[data-qdkra]')) {
    acDangXuat();
    var hop = document.querySelectorAll('.sh'), cuoi = hop[hop.length - 1];
    if (cuoi && cuoi.vgbQdAn == null) cuoi.setAttribute('data-qdkduoc', '1');
    return;
  }
  var bat = e.target.closest('[data-qdkbat]');
  if (!bat && !e.target.closest('[data-qdkxem]')) return;
  if (qdKhoaDang) return;
  qdKhoaDang = 1;
  try {
    /* Hỏi quyền phải là lệnh đầu tiên trong lượt bấm, không thì iPhone bỏ qua. */
    var kq = bat ? await pwaXinQuyenThongBao(1) : '';
    await qdKhoaDo(1);
    if (!QD_KHOA) {
      if (!bat) kq = await pwaXinQuyenThongBao(1);
      toast(kq === 'xong' ? 'Đã bật thông báo.' : 'Đã cho phép nhưng máy này chưa đăng ký được thông báo. Mở lại app để thử lại.', 4000);
    } else toast(QD_KHOA.tb === 'denied' ? 'Thông báo đang bị chặn. Làm theo các bước trên màn.' : 'Chưa bật được. Bấm lại rồi chọn Cho phép.', 4000);
  } finally { qdKhoaDang = 0; }
}

async function pwaDangKyDay() {
  try {
    var kh = await api('vagabond.thong_bao.khoa_cong_khai', {});
    if (!kh || !kh.khoa) return 'chua_khai_khoa';
    var reg = await navigator.serviceWorker.ready;
    var dk = await reg.pushManager.getSubscription();
    if (!dk) {
      dk = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: pwaB64(kh.khoa)
      });
    }
    await api('vagabond.thong_bao.dang_ky', { goi: JSON.stringify(dk) });
    return 'xong';
  } catch (e) { return 'loi'; }
}

/* Khoá VAPID gửi xuống dạng base64url, trình duyệt đòi Uint8Array. */
function pwaB64(s) {
  var d = (s + '='.repeat((4 - s.length % 4) % 4)).replace(/-/g, '+').replace(/_/g, '/');
  var raw = atob(d), ra = new Uint8Array(raw.length);
  for (var i = 0; i < raw.length; i++) ra[i] = raw.charCodeAt(i);
  return ra;
}
