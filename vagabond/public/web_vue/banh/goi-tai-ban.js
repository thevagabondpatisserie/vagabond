/* Phần giao diện gọi món tại bàn (v638, v639 vòng 2 theo mẫu anh Việt duyệt
   05/11/2026) của tab Tại quầy. Hai thành phần:

   - GoiTaiBan: phần NẰM TRONG DÒNG của tab (các đơn đã gọi kèm trạng thái,
     nút Gọi thêm), đặt ngay dưới nhãn bàn để khách thấy trước danh sách món.
   - GoiTaiBanNoi: phần NỔI (thanh giỏ dưới cùng, bảng chọn một món, giỏ,
     bảng chuông gọi nhân viên). Phải đặt NGOÀI <main>: main có z-index riêng
     nên bảng nằm trong main bị dải tab (sticky) và nút nổi đè lên (ảnh anh
     Việt chụp 05/11/2026).

   Mọi số đọc từ kho-goi-ban.js; không v-html. */
import {t} from '../kho/chu.js';
import {computed, ref, watch} from '../lib/vue.esm-browser.prod.js';
import * as T from '../kho/thuan.js';
import {AnhMon} from './thanh-phan.js';
import {giaDong, LY_DO_GOI, LY_DO_CAN_NGUOI, CACH_TRA, TT_KHONG_TINH, moTaCombo, appCk} from './kho-goi-ban.js';
import {BieuTuong, ICON_LY_DO} from './bieu-tuong.js';
import {PAYS} from './du-lieu.js';
import {GoiYMua} from './goi-y-mua.js';


/* Khối "đã gọi" là khối CHỈ ĐỂ ĐỌC, không được lấn chỗ khối để bấm (AGENTS.md
   2b.17, Codex PR #542 vòng 1): thu về MỘT dòng đếm số đơn kèm trạng thái đơn
   mới nhất, bấm mới mở chi tiết; nút Gọi thêm món đứng cùng dòng, trong màn
   đầu. Đơn bị từ chối hoặc hết hạn thì tự mở chi tiết vì khách phải xử lý.
   Dòng món của một đơn: hai món đầu rồi "và N nữa", không nối cả danh sách. */
export const MON_HIEN_TOI_DA = 2;

export const MAU_GOI_BAN = `
<section class="wrap gb-don" id="gbDon" v-if="hien">
  <div class="gb-tom">
    <button type="button" class="gb-tom-chu" id="gbDonXem" :aria-expanded="hienChiTiet ? 'true' : 'false'" @click="bat()">
      <b>{{ t('goi_ban_da_goi_n','Đã gọi {n} đơn', {n: G.don.length}) }}</b>
      <small>{{ ttMoi }}</small>
      <span class="gb-tom-mo">{{ hienChiTiet ? t('goi_ban_thu_gon','Thu gọn') : t('goi_ban_xem_chi_tiet','Xem chi tiết') }}</span>
    </button>
    <button class="btn gb-them" id="gbGoiThem" v-if="gb.cheDo.value==='goi'" @click="goiThem()">{{ t('goi_ban_goi_them','Gọi thêm món') }}</button>
  </div>
  <div class="gb-chi-tiet" id="gbDonChiTiet" v-if="hienChiTiet">
    <div class="gb-the" v-for="d in donHien" :key="d.ma" :data-don="d.ma" :data-tt="d.trangThai">
      <b>{{ d.cau }}</b>
      <span v-if="d.mon">{{ d.mon }}</span>
    </div>
  </div>
</section>`;

const TT_CAN_XU_LY = ['Từ chối', 'Hết hạn'];

/* Phép thuần: dòng món của một đơn, tối đa MON_HIEN_TOI_DA món rồi "và N nữa". */
export function dongMonNgan(mon, tVa) {
  const ds = (mon || []).map(x => x.sl + ' ' + x.ten + ((x.tc || []).length ? ' (' + x.tc.join(', ') + ')' : ''));
  if (ds.length <= MON_HIEN_TOI_DA) return ds.join(', ');
  return ds.slice(0, MON_HIEN_TOI_DA).join(', ') + ' ' + tVa(ds.length - MON_HIEN_TOI_DA);
}

export const GoiTaiBan = {
  name: 'GoiTaiBan',
  props: {kho: {type: Object, required: true}, tab: {type: String, default: ''}},
  template: MAU_GOI_BAN,
  setup(props) {
    const gb = props.kho.goiBan;
    const G = gb.G;
    const mo = ref(null); /* null: tự theo trạng thái; true/false: khách đã bấm */
    function goiThem() {
      try { const n = document.getElementById('gbTim'); if (n && n.scrollIntoView) n.scrollIntoView({block: 'start', behavior: 'smooth'}); } catch (e) { /* node */ }
    }
    function bat() { mo.value = !hienChiTiet.value; }
    /* Biểu thức có && để ngoài khuôn: bộ dịch khuôn của Vue giải mã thực thể
       HTML khi gặp dấu & và cần DOM, bộ kiểm node không có. */
    const hien = computed(() => props.tab === 'store' && G.don.length > 0);
    const canXuLy = computed(() => G.don.some(d => TT_CAN_XU_LY.includes((d.tt && d.tt.trang_thai) || '')));
    const hienChiTiet = computed(() => (mo.value === null ? canXuLy.value : mo.value));
    /* Có đơn mới bị từ chối hoặc hết hạn sau khi khách đã gập: mở lại cho khách thấy. */
    watch(canXuLy, (moi, cu) => { if (moi && !cu) mo.value = null; });
    const ttMoi = computed(() => (G.don.length ? gb.cauDon(G.don[G.don.length - 1]) : ''));
    const donHien = computed(() => G.don.slice().reverse().map(d => ({
      ma: d.ma, cau: gb.cauDon(d), trangThai: (d.tt && d.tt.trang_thai) || 'Chờ nhận',
      mon: dongMonNgan((d.tt && d.tt.mon) || [], n => t('goi_ban_va_nua', 'và {n} nữa', {n}))})));
    return {gb, G, t, goiThem, bat, donHien, hien, hienChiTiet, ttMoi};
  }
};

export const MAU_GOI_BAN_NOI = `
<div class="gb" v-if="tab==='store'">
  <div class="bar gb-bar" id="gbBar" :class="{on: gb.barMo.value}"><div class="wrap in">
    <span class="cnt"><b>{{ t('goi_ban_728f6901b','{so} món · {tien}',{so: gb.soMon.value, tien: tien(gb.tong.value)}) }}</b></span>
    <button class="go" id="gbXemGio" @click="G.moGio=true"><span>{{ t('dat_banh_fb62c648d','Xem giỏ') }}</span><span class="vt-so" aria-hidden="true">{{ gb.soMon.value }}</span></button>
  </div></div>

  <div class="bar gb-bar gb-bar-don" id="gbBarDon" :class="{on: gb.barDon.value}"><div class="wrap in">
    <button type="button" class="gb-bar-chu" id="gbBarDonChu" @click="gb.moDon()"><b>{{ moiTra ? t('goi_ban_bar_ban_tien','Bàn {ban} · {tien}',{ban: soBan, tien: tien(gb.tom.value.canTra)}) : t('goi_ban_0dc232137','Bàn {ban} · Đã gọi {n} lượt',{ban: soBan, n: G.don.length}) }}</b>
      <small v-if="moiTra">{{ t('goi_ban_bar_moi_tra','Tự trả, dùng điểm, voucher') }}</small>
      <small v-else>{{ t('goi_ban_bar_tam','Tạm tính {tien}',{tien: tien(gb.tom.value.canTra)}) }}<template v-if="gb.tom.value.choNhan"> · {{ t('goi_ban_bar_cho','{n} lượt chờ quầy nhận',{n: gb.tom.value.choNhan}) }}</template></small></button>
    <button v-if="moiTra" class="go" id="gbBarTra" type="button" @click="gb.moTra()">{{ t('goi_ban_thanh_toan_tieu','Thanh toán') }}</button>
    <button v-else class="go" id="gbXemDon" type="button" @click="gb.moDon()">{{ t('goi_ban_xem_don','Xem đơn') }}</button>
  </div></div>

  <section class="sheet gb-sheet" id="gbChon" :class="{open: !!G.chon}" role="dialog" aria-modal="true" aria-labelledby="gb-chon-ten">
    <div class="gb-khung" v-if="G.chon">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small v-if="G.chon.m.nhomTen">{{ G.chon.m.nhomTen }}</small><h2 id="gb-chon-ten">{{ G.chon.m.ten }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="G.chon=null"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <div class="gb-anh" v-if="G.chon.bt.anh || G.chon.m.anh"><anh-mon :src="G.chon.bt.anh || G.chon.m.anh" :nhe="gb.anhNhe(G.chon.bt.anh || G.chon.m.anh)"/></div>
        <div class="gb-gia" id="gbGiaChon">{{ tien(gb.giaChon.value) }}</div>
        <p class="gb-mo-ta" v-if="G.chon.m.mo_ta">{{ G.chon.m.mo_ta }}</p>
        <div class="gb-nhom" id="gbSize" v-if="G.chon.m.bienThe.length > 1">
          <div class="gb-nhom-dau"><h3>{{ G.chon.m.bienThe.some(b => b.nhiet) ? t('o2o_da_hay_nong','Đá hay nóng') : t('goi_ban_size','Size') }}</h3><i>{{ t('goi_ban_chon_mot','chọn một') }}</i></div>
          <div class="gb-vien-ds"><button v-for="bt in G.chon.m.bienThe" :key="bt.ma" type="button" class="gb-vien" :class="{on: G.chon.bt.ma===bt.ma}" :data-size="bt.ma" :aria-pressed="String(G.chon.bt.ma===bt.ma)" @click="gb.chonBienThe(bt)">{{ gb.nhanBienThe(bt) }}<small>{{ tien(bt.gia) }}</small></button></div>
        </div>
        <div class="gb-nhom" v-for="n in nhomChon" :key="n.nhom">
          <div class="gb-nhom-dau"><h3>{{ n.nhom }}</h3><i>{{ t('goi_ban_chon_mot','chọn một') }}</i></div>
          <div class="gb-vien-ds"><button v-for="lc in n.lua_chon" :key="lc" type="button" class="gb-vien" :class="{on: G.chon.tc[n.nhom]===lc}" :data-tc="n.nhom + '=' + lc" :aria-pressed="String(G.chon.tc[n.nhom]===lc)" @click="gb.chonTc(n.nhom, lc)">{{ lc }}</button></div>
        </div>
        <div class="gb-nhom" id="gbGhiChuLy" v-if="nhomGhiChu.length">
          <div class="gb-nhom-dau"><h3>{{ t('o2o_gc_ly','Ghi chú pha chế') }}</h3><i>{{ t('goi_ban_chon_nhieu','chọn nhiều') }}</i></div>
          <div class="gb-vien-ds"><template v-for="n in nhomGhiChu" :key="n.nhom"><button v-for="lc in n.lua_chon" :key="lc" type="button" class="gb-vien" :class="{on: G.chon.tc[n.nhom]===lc}" :data-tc="n.nhom + '=' + lc" :aria-pressed="String(G.chon.tc[n.nhom]===lc)" @click="gb.chonTc(n.nhom, lc)">{{ lc }}</button></template></div>
        </div>
        <div class="gb-nhom" id="gbTopping" v-if="G.chon.topping.length">
          <div class="gb-nhom-dau"><h3>{{ t('goi_ban_topping','Thêm topping') }}</h3><i>{{ t('goi_ban_chon_nhieu','chọn nhiều') }}</i></div>
          <button v-for="x in G.chon.topping" :key="x.ma" type="button" class="gb-tp" :class="{on: !!G.chon.tp[x.ma]}" :data-tp="x.ma" role="checkbox" :aria-checked="String(!!G.chon.tp[x.ma])" @click="gb.chonTp(x.ma)">
            <i class="gb-cb" aria-hidden="true"><bieu-tuong ten="tick"/></i><span>{{ x.ten }}</span><b>+{{ tien(x.gia) }}</b></button>
        </div>
      </div>
      <footer class="gb-day" v-if="gb.cheDo.value!=='dong'">
        <div class="gb-step"><button type="button" :aria-label="t('goi_ban_bot','Bớt một')" @click="gb.doiSlChon(-1)"><bieu-tuong ten="tru"/></button><span id="gbSlChon">{{ G.chon.sl }}</span><button type="button" :aria-label="t('goi_ban_them','Thêm một')" @click="gb.doiSlChon(1)"><bieu-tuong ten="cong"/></button></div>
        <button type="button" class="gb-cta" id="gbThemLy" @click="gb.xongChon()">{{ t('goi_ban_c7d1e2f3a','Thêm · {tien}',{tien: tien(gb.tongChon.value)}) }}</button>
      </footer>
    </div>
  </section>

  <section class="sheet gb-sheet" id="gbGio" :class="{open: G.moGio}" role="dialog" aria-modal="true" aria-labelledby="gb-gio-tieu">
    <div class="gb-khung">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small>{{ gb.nhanBan.value }}</small><h2 id="gb-gio-tieu">{{ gb.cheDo.value==='giao' ? t('web_giao_tieu_de','Đặt giao') : (G.don.length ? t('goi_ban_goi_them','Gọi thêm món') : t('goi_ban_goi_mon','Gọi món')) }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="G.moGio=false"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <div class="gb-dong" v-for="(x,i) in G.gio" :key="x.khoa" :data-dong="x.ma">
          <span class="gb-dong-anh"><anh-mon :src="x.anh" :nhe="gb.anhNhe(x.anh)"/></span>
          <div class="gb-dong-ten"><b>{{ x.ten }}</b><small v-if="chuDong(x)">{{ chuDong(x) }}</small>
            <div class="gb-dong-duoi"><em>{{ tien(giaDong(x) * x.sl) }}</em>
              <div class="gb-step gb-step-nho"><button type="button" :aria-label="t('goi_ban_bot','Bớt một')" @click="gb.doiSl(i,-1)"><bieu-tuong ten="tru"/></button><span>{{ x.sl }}</span><button type="button" :aria-label="t('goi_ban_them','Thêm một')" @click="gb.doiSl(i,1)"><bieu-tuong ten="cong"/></button></div></div>
          </div>
        </div>
        <template v-if="gb.cheDo.value!=='giao'">
        <goi-y-mua id-khoi="gyBan" nho :tieu="gb.goiYQuayHien.value.loai==='an' ? t('gy_tieu_an','DÙNG CHUNG NÂNG VỊ') : t('gy_tieu_uong','DÙNG CHUNG NÂNG VỊ')"
          :ds="gb.goiYQuayHien.value.ds" :them="gb.themGoiYQuay"/>
        <div class="gb-nhom" id="gbGhiChu" role="group" :aria-label="t('goi_ban_ghi_chu','Ghi chú cho quầy')">
          <div class="gb-nhom-dau"><h3>{{ t('goi_ban_ghi_chu','Ghi chú cho quầy') }}</h3><i>{{ t('goi_ban_chon_nhieu','chọn nhiều') }}</i></div>
          <div class="gb-vien-ds"><button v-for="c in gb.ghiChuBan()" :key="c" type="button" class="gb-vien" :class="{on: G.ghiChu.includes(c)}" :data-gc="c" :aria-pressed="String(G.ghiChu.includes(c))" @click="gb.chonGhiChu(c)">{{ c }}</button></div>
        </div>
        <div class="fld"><label for="gb-ten"><span>{{ t('goi_ban_ten','Tên để quầy gọi (không bắt buộc)') }}</span></label>
          <input id="gb-ten" maxlength="40" autocomplete="off" v-model="G.ten"></div>
        <div class="fld" v-if="!G.ban || Number(G.ban.gioi_thieu) !== 0"><label for="gb-gt"><span>{{ t('goi_ban_ma_gt','Mã giới thiệu (không bắt buộc)') }}</span></label>
          <input id="gb-gt" inputmode="tel" maxlength="20" autocomplete="off" :placeholder="t('dat_banh_ma_gt_goi','Số điện thoại nhân viên giới thiệu')" v-model="G.gt" @blur="gb.kiemGt()">
          <div class="hint" id="gbGtHint">{{ G.gtHien }}</div></div>
        <p class="gb-phu" id="gbCuoi">{{ G.don.length ? t('goi_ban_cung_bill_1369','Gọi thêm sẽ cộng vào cùng hoá đơn của bàn {ban}. Dùng xong, quý khách bấm Tính tiền để thanh toán trên điện thoại.',{ban: soBan}) : t('goi_ban_thanh_toan_1369','Nhân viên mang món ra bàn {ban}. Dùng xong, quý khách thanh toán trên điện thoại này.',{ban: soBan}) }}</p>
        <div class="gb-hai">
          <button class="gb-ghost" id="gbGioChuong" type="button" @click="moChuong('')"><bieu-tuong ten="chuong"/>{{ t('goi_ban_tro_giup','Trợ giúp') }}</button>
          <button class="gb-ghost" id="gbGioTinhTien" type="button" @click="gb.moTra()"><bieu-tuong ten="hoaDon"/>{{ t('goi_ban_tinh_tien','Tính tiền') }}</button>
        </div>
        </template>
        <template v-else>
          <goi-y-mua id-khoi="gyQuay" nho :tieu="gb.goiYQuayHien.value.loai==='an' ? t('gy_tieu_an','DÙNG CHUNG NÂNG VỊ') : t('gy_tieu_uong','DÙNG CHUNG NÂNG VỊ')"
            :ds="gb.goiYQuayHien.value.ds" :them="gb.themGoiYQuay" :thanh="gb.thanhMienPhiQuay.value"/>
          <div class="seg" id="gbWebCach" role="group" :aria-label="t('web_giao_cach','Cách nhận')">
            <button type="button" :class="{on: !G.web.tuLay}" :aria-pressed="String(!G.web.tuLay)" @click="G.web.tuLay=false; gb.xemGiaWeb()"><b>{{ t('web_giao_tan_noi','Giao tận nơi') }}</b><span>{{ t('web_giao_tan_noi_mo','Quầy gọi xe GreenSM khi đóng gói xong') }}</span></button>
            <button type="button" :class="{on: G.web.tuLay}" :aria-pressed="String(G.web.tuLay)" @click="G.web.tuLay=true; gb.xemGiaWeb()"><b>{{ t('web_giao_tu_lay','Tự lấy tại quầy') }}</b><span>{{ (gb.quayCua() || {}).dia_chi || '' }}</span></button>
          </div>
          <div class="fld"><label for="gb-web-ten"><span>{{ t('web_giao_ten','Tên người đặt') }}</span></label><input id="gb-web-ten" maxlength="80" autocomplete="name" v-model="G.web.ten"></div>
          <div class="fld"><label for="gb-web-sdt"><span>{{ t('web_giao_sdt','Số điện thoại') }}</span></label><input id="gb-web-sdt" inputmode="tel" maxlength="15" autocomplete="tel" v-model="G.web.sdt"></div>
          <div class="fld" v-if="!G.web.tuLay"><label for="gb-web-dc"><span>{{ t('web_giao_dia_chi','Địa chỉ giao') }}</span></label>
            <input id="gb-web-dc" maxlength="300" autocomplete="street-address" v-model="G.web.diaChi" @input="gb.goiYDiaChiWeb()" @blur="gb.xemGiaWeb()">
            <div class="goiy" v-if="G.web.goiY.length"><button v-for="(g,i) in G.web.goiY" :key="i" type="button" @click="gb.chonGoiYWeb(i)">{{ g.mo_ta }}</button></div></div>
          <div class="fld"><label for="gb-web-ma"><span>{{ t('dat_banh_ma_uu_dai','Mã ưu đãi') }}</span></label>
            <input id="gb-web-ma" maxlength="40" autocomplete="off" v-model="G.web.ma" @blur="gb.xemGiaWeb()"></div>
          <div class="fld"><label for="gb-web-ghi"><span>{{ t('goi_ban_ghi_chu','Ghi chú cho quầy') }}</span></label>
            <textarea id="gb-web-ghi" rows="2" maxlength="300" v-model="G.web.ghiChu"></textarea></div>
          <!-- v727 (Felix 07/12/2026): hoá đơn công ty, cùng khối và cùng chữ với trang Đặt bánh. -->
          <button type="button" class="chk" id="gbWebVat" :class="{on: G.web.vat}" role="checkbox" :aria-checked="G.web.vat ? 'true' : 'false'" aria-controls="gbWebVatKhoi" @click="G.web.vat=!G.web.vat"><span class="bx">{{ G.web.vat ? '✓' : '' }}</span>
            <span class="tx"><span>{{ t('dat_banh_2b9cdf192','Xuất hoá đơn cho công ty') }}</span><small><span>{{ t('dat_banh_2f21d2762','Điền mã số thuế, hệ thống tự lấy tên và địa chỉ công ty') }}</span></small></span></button>
          <div id="gbWebVatKhoi" v-if="G.web.vat">
            <div class="fld"><label for="gb-web-mst"><span>{{ t('dat_banh_bf1686a9c','Mã số thuế') }}</span></label>
              <input id="gb-web-mst" inputmode="numeric" maxlength="14" autocomplete="off" :placeholder="t('dat_banh_980763cf3','10 hoặc 13 số')" v-model="G.web.mst" @input="gb.traMstWeb()">
              <div class="hint" id="gbWebMstBao" :class="G.web.mstLoai">{{ G.web.mstBao || t('dat_banh_e90c92c6b','Gõ đủ mã số thuế, hệ thống sẽ tra tên công ty.') }}</div>
              <div class="hint">{{ t('mst_khong_co','Đơn vị không có mã số thuế (cơ quan nhà nước, trường học, hội, tổ chức nước ngoài) vui lòng để trống ô này, điền tên và địa chỉ.') }}</div></div>
            <div class="fld"><label for="gb-web-cty"><span>{{ t('dat_banh_24db39d3b','Tên công ty') }}</span></label>
              <input id="gb-web-cty" maxlength="200" autocomplete="organization" :placeholder="t('dat_banh_e22f738f9','Tự điền sau khi tra mã số thuế')" v-model="G.web.cty"></div>
            <div class="fld"><label for="gb-web-dc-cty"><span>{{ t('dat_banh_8f0343ae6','Địa chỉ trên hoá đơn') }}</span></label>
              <input id="gb-web-dc-cty" maxlength="300" autocomplete="off" :placeholder="t('dat_banh_e22f738f9','Tự điền sau khi tra mã số thuế')" v-model="G.web.dcCty"></div>
            <div class="fld"><label for="gb-web-mail-cty"><span>{{ t('dat_banh_36311276d','Email nhận hoá đơn') }}</span></label>
              <input id="gb-web-mail-cty" type="email" inputmode="email" maxlength="140" autocomplete="email" :placeholder="t('dat_banh_0995a8a86','ketoan@congty.vn')" v-model="G.web.mailCty"></div>
            <div class="hint"><span>{{ t('dat_banh_f10e63e4f','Tên và địa chỉ lấy từ dữ liệu của Cục Thuế. Quý khách sửa lại được nếu công ty vừa đổi thông tin.') }}</span></div>
          </div>
          <div class="gb-web-pt" role="group" :aria-label="t('web_giao_thanh_toan','Thanh toán')">
            <button v-for="p in ptWeb" :key="p.k" type="button" class="pick" :class="{on: G.web.pt===p.k}" :aria-pressed="String(G.web.pt===p.k)" @click="G.web.pt=p.k"><b>{{ t(p.kn, p.n) }}</b><span>{{ t(p.kd, p.d) }}</span></button>
          </div>
          <p class="gb-phu">{{ t('web_giao_tra_truoc','Đơn giao trả trước. Tiền về, quầy xác nhận và báo giờ xong; quầy hết món thì The Vagabond hoàn tiền cho quý khách.') }}</p>
          <button type="button" class="chk" id="gbWebDongY" :class="{on: G.web.dongY}" role="checkbox" :aria-checked="G.web.dongY ? 'true' : 'false'" @click="G.web.dongY=!G.web.dongY"><span class="bx">{{ G.web.dongY ? '✓' : '' }}</span>
            <span class="tx"><span>{{ t('web_giao_dong_y','Tôi đồng ý để The Vagabond dùng tên, số điện thoại, địa chỉ này để giao đơn.') }}</span></span></button>
        </template>
      </div>
      <footer class="gb-day gb-day-doc">
        <p class="gb-loi" id="gbLoi" role="status" v-if="G.loi">{{ G.loi }}</p>
        <template v-if="gb.cheDo.value==='giao'">
          <p class="gb-loi" id="gbWebLoi" role="status" v-if="G.web.loi">{{ G.web.loi }}</p>
          <div class="gb-tong gb-web-dong" v-if="giamWeb"><span>{{ t('web_giao_giam','Giảm') }}</span><b>- {{ tien(G.web.gia.giam) }}</b></div>
          <div class="gb-tong gb-web-dong" v-if="!G.web.tuLay"><span>{{ t('web_giao_phi','Phí giao') }}</span><b>{{ phiWebChu }}</b></div>
          <div class="gb-tong"><span>{{ t('goi_ban_so_mon','{so} món',{so: gb.soMon.value}) }}</span><b>{{ tien(gb.tongWeb.value === null ? gb.tong.value : gb.tongWeb.value) }}</b></div>
          <button type="button" class="gb-cta" id="gbDatWeb" :disabled="G.web.dangGui || !G.gio.length" @click="datWeb()">{{ G.web.dangGui ? t('goi_ban_dang_gui','Đang gửi...') : t('web_giao_dat','Đặt và trả trước') }}</button>
        </template>
        <template v-else>
        <div class="gb-tong"><span>{{ t('goi_ban_so_mon','{so} món',{so: gb.soMon.value}) }}</span><b>{{ tien(gb.tong.value) }}</b></div>
        <button type="button" class="gb-cta" id="gbGoi" :disabled="G.dangGui || !G.gio.length" @click="gb.goiMon()">{{ G.dangGui ? t('goi_ban_dang_gui','Đang gửi...') : (G.don.length ? t('goi_ban_d8e2f3a4b','Gọi thêm · {tien}',{tien: tien(gb.tong.value)}) : t('goi_ban_6a9970661','Gọi món · {tien}',{tien: tien(gb.tong.value)})) }}</button>
        </template>
      </footer>
    </div>
  </section>

  <section class="sheet gb-sheet" id="gbDonBan" :class="{open: G.moDon}" role="dialog" aria-modal="true" aria-labelledby="gb-don-tieu">
    <div class="gb-khung">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small>{{ gb.nhanBan.value }}</small><h2 id="gb-don-tieu">{{ t('goi_ban_don_ban','Đơn của bàn') }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="gb.dongDon()"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <div class="sec gb-sec"><span class="n">01</span><h3><span>{{ t('goi_ban_sec_mon','Món đã gọi') }}</span></h3><i class="rule"></i></div>
        <div class="gb-luot" v-for="l in luot" :key="l.ma" :data-luot="l.ma" :data-tt="l.trangThai" :class="{tat: l.khongTinh}">
          <div class="gb-luot-dau"><b>{{ l.tieuDe }}</b><span class="gb-tt" :class="l.lop">{{ ({'Chờ nhận': t('goi_ban_chip_cho','Chờ quầy nhận'), 'Đã nhận': t('goi_ban_chip_nhan','Quầy đã nhận'), 'Từ chối': t('goi_ban_chip_tu_choi','Quầy từ chối'), 'Hết hạn': t('goi_ban_chip_het','Hết hạn')})[l.trangThai] || l.cau }}</span></div>
          <p class="gb-luot-cau" v-if="l.trangThai !== 'Chờ nhận'">{{ l.cau }}</p>
          <div class="gb-luot-dong" v-for="(x, i) in l.mon" :key="i"><span>{{ x.sl }} × {{ x.ten }}<small v-if="(x.tc || []).length">{{ x.tc.join(' · ') }}</small></span><em>{{ tien(x.tien) }}</em></div>
        </div>
        <div class="sec gb-sec"><span class="n">02</span><h3><span>{{ t('goi_ban_sec_club','The Vagabond Club') }}</span></h3><i class="rule"></i></div>
        <div class="gb-club" id="gbClub" :class="{gan: G.tv.trang_thai === 'gan'}" :data-tv="G.tv.trang_thai">
          <template v-if="G.ud.sdtCo">
            <div class="gb-club-dau"><i class="gb-club-ic" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><ellipse cx="12" cy="12" rx="10.5" ry="4" transform="rotate(-24 12 12)"/></svg></i><span><b>{{ G.ud.sdtCo }}</b><small>{{ tvCau }}</small></span><i class="gb-chip" :class="tvChip.lop" v-if="tvChip.chu">{{ tvChip.chu }}</i></div>
            <p class="gb-loi" id="gbTvLoi" role="status" v-if="G.tv.loi">{{ G.tv.loi }}</p>
            <button type="button" class="gb-club-nut" id="gbTvGan" v-if="tvNutGan" @click="gb.ganTv()">{{ t('goi_ban_club_tich','Tích điểm cho hoá đơn này') }}</button>
            <p class="gb-phu" v-if="G.tv.trang_thai === 'gan'">{{ t('goi_ban_club_khi_chot','Điểm vào tài khoản khi quầy chốt bill. Xem điểm và hạng ở trang Thành viên.') }}</p>
            <button type="button" class="gb-ud" id="gbUdO" :class="{dung: !!udO.co}" @click="gb.moUd()"><i class="gb-ud-ic" aria-hidden="true">%</i><span><b>{{ udO.co ? udO.ten : t('goi_ban_ud_dung_duoc','Ưu đãi dùng được') }}</b><small>{{ udO.co ? udO.phu : t('goi_ban_club_so_ud','{n} ưu đãi trong Ví quà và chương trình',{n: soUdDung}) }}</small></span><em>{{ udO.nut }}</em></button>
            <button type="button" class="gb-ud" id="gbDiem" v-if="diemO" :class="{dung: diemO.dung}" :disabled="diemO.tat" @click="gb.doiDiem()"><i class="gb-ud-ic" aria-hidden="true">★</i><span><b>{{ diemO.ten }}</b><small>{{ diemO.phu }}</small></span><em v-if="diemO.nut">{{ diemO.nut }}</em></button>
            <p class="gb-loi" id="gbDiemLoi" role="status" v-if="G.diem.loi">{{ G.diem.loi }}</p>
          </template>
          <template v-else>
            <div class="gb-club-dau"><i class="gb-club-ic" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><ellipse cx="12" cy="12" rx="10.5" ry="4" transform="rotate(-24 12 12)"/></svg></i><span><b>{{ t('goi_ban_club_moi','Tích điểm cho hoá đơn này') }}</b><small>{{ t('tv767_club_moi_phu','Đăng nhập bằng mã Zalo hoặc WhatsApp một lần, dùng 30 ngày. Hoá đơn bàn {ban} tự tích điểm và mở Ví quà.',{ban: soBan}) }}</small></span></div>
            <button type="button" class="gb-club-nut" id="gbUdO" @click="gb.moUd()">{{ t('tv767_club_dn','Đăng nhập thành viên') }}</button>
          </template>
        </div>
        <div class="sec gb-sec"><span class="n">03</span><h3><span>{{ t('goi_ban_sec_tam','Tạm tính') }}</span></h3><i class="rule"></i></div>
        <div class="gb-tong-ban" id="gbTongBan">
          <div><span>{{ t('goi_ban_may_nay','Món gọi từ máy này ({n} món)',{n: gb.tom.value.soMon}) }}</span><span>{{ tien(gb.tom.value.tamTinh) }}</span></div>
          <div v-if="gb.tom.value.coHoaDon" id="gbHoaDonBan"><span>{{ t('goi_ban_hd_ban','Hoá đơn của bàn') }}</span><span>{{ tien(gb.tom.value.hoaDon) }}</span></div>
          <div v-if="gb.tom.value.giamUd" id="gbUdTru"><span>{{ t('goi_ban_ud_dong','Ưu đãi (đã trừ)') }}</span><span>- {{ tien(gb.tom.value.giamUd) }}</span></div>
          <div v-if="gb.tom.value.giamDiem" id="gbDiemTru"><span>{{ t('goi_ban_diem_dong','Điểm tích lũy (đã trừ)') }}</span><span>- {{ tien(gb.tom.value.giamDiem) }}</span></div>
          <div v-if="gb.tom.value.coNgoai" id="gbChuaVaoHd"><span>{{ t('goi_ban_chua_vao_hd','Chưa vào hoá đơn') }}</span><span>{{ tien(gb.tom.value.ngoaiHoaDon) }}</span></div>
          <div class="lon"><span>{{ t('goi_ban_can_tra','Cần thanh toán') }}</span><b>{{ tien(gb.tom.value.canTra) }}</b></div>
          <p class="gb-phu" v-if="gb.tom.value.coHoaDon">{{ t('goi_ban_hd_gom','Hoá đơn của bàn gồm cả món gọi từ máy khác cùng bàn và món quầy thêm. Món chưa vào hoá đơn là lượt chờ quầy nhận. Số tiền chốt khi quầy in bill.') }}</p>
          <p class="gb-phu" v-else>{{ t('goi_ban_chot_khi_in','Số tiền chốt khi quầy in bill. Lượt chờ quầy nhận chưa tính chắc; lượt quầy từ chối không tính.') }}</p>
        </div>
        <div class="gb-hai">
          <button class="gb-ghost" id="gbDonGoiThem" type="button" @click="goiThem()"><bieu-tuong ten="cong"/>{{ t('goi_ban_goi_them','Gọi thêm món') }}</button>
          <button class="gb-ghost" id="gbDonChuong" type="button" @click="moChuong('')"><bieu-tuong ten="chuong"/>{{ t('goi_ban_tro_giup','Trợ giúp') }}</button>
        </div>
      </div>
      <footer class="gb-day gb-day-doc">
        <button type="button" class="gb-cta" id="gbDonTra" :disabled="!gb.tom.value.soLuot" @click="gb.moTra()">{{ t('goi_ban_cd6cd79ce','Thanh toán · {tien}',{tien: tien(gb.tom.value.canTra)}) }}</button>
      </footer>
    </div>
  </section>

  <section class="sheet gb-sheet" id="gbUd" :class="{open: G.ud.mo}" role="dialog" aria-modal="true" aria-labelledby="gb-ud-tieu">
    <div class="gb-khung">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small>{{ udDau }}</small><h2 id="gb-ud-tieu">{{ G.ud.buoc==='ds' ? t('goi_ban_ud_dung_duoc','Ưu đãi dùng được') : t('goi_ban_ud_tv','Ưu đãi thành viên') }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="gb.dongUd()"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <p class="gb-phu" id="gbUdDang" v-if="G.ud.buoc==='dang'">{{ t('goi_ban_ud_dang','Đang tải ưu đãi...') }}</p>
        <template v-if="udDangNhap">
          <p class="gb-phu gb-chuong-dau">{{ t('tv767_ud_dn_mo','Mã 6 số gửi qua Zalo hoặc WhatsApp của số này, không mất phí. Đã là thành viên thì vào thẳng Ví quà.') }}</p>
          <div class="fld"><label for="gb-ud-sdt"><span>{{ t('tv767_ud_sdt','Số điện thoại') }}</span></label>
            <input id="gb-ud-sdt" inputmode="tel" autocomplete="tel" maxlength="16" v-model="G.ud.sdt" :readonly="G.ud.buoc==='ma'"></div>
          <template v-if="G.ud.buoc==='ma'">
            <div class="fld"><label for="gb-ud-ma"><span>{{ t('tv767_ud_ma','Mã 6 số vừa gửi') }}</span></label>
              <input id="gb-ud-ma" inputmode="numeric" autocomplete="one-time-code" maxlength="6" v-model="G.ud.ma"></div>
            <button type="button" class="gb-lien" id="gbUdSuaSo" @click="gb.suaSoUd()">{{ t('goi_ban_ud_sua_so','Sửa số điện thoại') }}</button>
          </template>
          <p class="gb-phu" id="gbUdBao" v-if="G.ud.bao">{{ G.ud.bao }}</p>
          <p class="gb-phu">{{ t('goi_ban_ud_30_ngay','Đăng nhập một lần dùng được 30 ngày trên máy này, như trang Thành viên.') }}</p>
        </template>
        <template v-if="G.ud.buoc==='ds'">
          <div v-for="n in nhomUd" :key="n.ma" class="gb-ud-nhom">
            <div class="sec gb-sec"><span class="n">0{{ nhomUd.indexOf(n) + 1 }}</span><h3><span>{{ n.ten }}</span></h3><i class="rule"></i></div>
            <button v-for="x in n.ds" :key="x.khoa" type="button" class="gb-ly gb-ud-k" :class="{on: G.ud.chon===x.khoa, tat: !x.dung}" :data-ud="x.khoa"
              :aria-pressed="String(G.ud.chon===x.khoa)" :disabled="!x.dung" @click="G.ud.chon=x.khoa">
              <span><b>{{ x.ten }}</b><small v-if="x.phu">{{ x.phu }}</small><i class="gb-ud-tag">{{ x.tag }}</i></span><i class="gb-ly-chon" aria-hidden="true"></i></button>
          </div>
          <p class="gb-phu" id="gbUdRong" v-if="!G.ud.ds.length">{{ t('goi_ban_ud_rong','Chưa có ưu đãi nào dùng được tại bàn. Mã trong Ví quà hiện ở đây khi còn hạn.') }}</p>
          <p class="gb-phu" id="gbUdChuaHd" v-if="!G.ud.coHoaDon">{{ t('goi_ban_ud_chua_hd','Ưu đãi chọn được khi quầy đã nhận món của bàn.') }}</p>
          <p class="gb-phu">{{ t('goi_ban_ud_mot','Mỗi hoá đơn một ưu đãi. Chọn xong máy trừ ngay vào hoá đơn của bàn, mã được tính là đã dùng khi quầy chốt bill.') }}</p>
          <button type="button" class="gb-lien" id="gbUdBo" v-if="G.ud.hienTai" @click="gb.boUd()">{{ t('goi_ban_ud_bo','Bỏ ưu đãi đang dùng') }}</button>
        </template>
      </div>
      <footer class="gb-day gb-day-doc">
        <p class="gb-loi" id="gbUdLoi" role="status" v-if="G.ud.loi">{{ G.ud.loi }}</p>
        <div v-if="G.ud.buoc==='sdt'" class="gb-hai-nut-ma">
          <button type="button" class="gb-cta" id="gbUdGuiMa" :disabled="G.ud.dangGui" @click="gb.guiMaUd('zalo')">{{ (G.ud.dangGui ? G.ud.kenh : '') === 'zalo' ? t('goi_ban_dang_gui','Đang gửi...') : t('tv767_nut_zalo','Nhận mã qua Zalo') }}</button>
          <button type="button" class="gb-cta" id="gbUdGuiMaWa" :disabled="G.ud.dangGui" @click="gb.guiMaUd('whatsapp')">{{ (G.ud.dangGui ? G.ud.kenh : '') === 'whatsapp' ? t('goi_ban_dang_gui','Đang gửi...') : t('tv767_nut_wa','Nhận mã qua WhatsApp') }}</button>
        </div>
        <button v-else-if="G.ud.buoc==='ma'" type="button" class="gb-cta" id="gbUdXacMinh" :disabled="G.ud.dangGui" @click="gb.xacThucUd()">{{ G.ud.dangGui ? t('goi_ban_dang_gui','Đang gửi...') : t('goi_ban_ud_xac_minh','Xác minh') }}</button>
        <button v-else type="button" class="gb-cta" id="gbUdDung" :disabled="!udDungDuoc" @click="gb.dungUd()">{{ G.ud.dangGui ? t('goi_ban_dang_gui','Đang gửi...') : t('goi_ban_ud_dung','Dùng ưu đãi này') }}</button>
      </footer>
    </div>
  </section>

  <section class="sheet gb-sheet" id="gbTra" :class="{open: G.tra.mo}" role="dialog" aria-modal="true" aria-labelledby="gb-tra-tieu">
    <div class="gb-khung">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small>{{ gb.nhanBan.value }}</small><h2 id="gb-tra-tieu">{{ t('goi_ban_thanh_toan_tieu','Thanh toán') }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="gb.dongTra()"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <template v-if="G.tra.xong">
          <div class="gb-xong" id="gbTraXong"><b>{{ G.tra.xong.cach==='ban' ? t('goi_ban_tra_xong_ban_1369','Đã báo quầy lúc {gio}. Nhân viên tới bàn {ban} thu tiền trong giây lát.',{gio: G.tra.xong.luc, ban: soBan}) : t('goi_ban_tra_xong_quay','Đã báo quầy lúc {gio}. Quý khách ra quầy, báo bàn {ban} với thu ngân.',{gio: G.tra.xong.luc, ban: soBan}) }}</b>
            <span>{{ t('goi_ban_tra_bill_moi','Gọi thêm món sau khi đã thanh toán sẽ thành một bill mới.') }}</span></div>
        </template>
        <template v-else>
          <div class="gb-so-lon" id="gbTraSo"><small>{{ traNhan }}</small><b>{{ traTien }}</b>
            <div class="gb-so-chip" v-if="ckHien || G.tv.trang_thai === 'gan'"><span v-if="ckHien" class="gb-chip" :class="ckChip.lop" id="gbCkChip">{{ ckChip.chu }}</span>
            <span v-if="G.tv.trang_thai === 'gan'" class="gb-chip ok" id="gbTraTich">{{ t('goi_ban_tra_tich','Tích điểm cho {sdt}',{sdt: G.ud.sdtCo}) }}</span></div></div>
          <p class="gb-phu" id="gbTraCho" v-if="traConCho">{{ t('goi_ban_tra_con_cho','Còn {n} lượt gọi đang chờ quầy nhận, chưa có trong số tiền này. Quý khách nên chờ quầy nhận rồi thanh toán một lần.',{n: gb.tom.value.choNhan}) }}</p>
          <template v-if="traMon.length">
            <button type="button" class="gb-lien" id="gbTraXem" :aria-expanded="G.tra.xemMon ? 'true' : 'false'" @click="G.tra.xemMon=!G.tra.xemMon">{{ G.tra.xemMon ? t('goi_ban_tra_an_mon','Thu gọn hoá đơn') : t('goi_ban_tra_xem_mon','Xem {n} món trong hoá đơn',{n: traSoMon}) }}</button>
            <div class="gb-luot" id="gbTraMon" v-if="G.tra.xemMon">
              <div class="gb-luot-dong" v-for="(x, i) in traMon" :key="i"><span>{{ x.sl }} × {{ x.ten }}</span><em>{{ tien(x.tien) }}</em></div>
              <div class="gb-luot-dong" v-if="Number(G.tra.ck.info.giam)"><span>{{ t('goi_ban_tra_giam','Ưu đãi, điểm đã trừ') }}</span><em>- {{ tien(G.tra.ck.info.giam) }}</em></div>
            </div>
          </template>
          <template v-if="traMo">
            <div class="gb-tra-ud" id="gbTraUd">
              <button type="button" class="gb-ud" id="gbTraUdO" :class="{dung: !!udO.co}" @click="gb.moUd()"><i class="gb-ud-ic" aria-hidden="true">%</i><span><b>{{ udO.co ? udO.ten : t('goi_ban_tra_ud','Điểm và voucher') }}</b><small>{{ udO.co ? udO.phu : (G.ud.sdtCo ? t('goi_ban_club_so_ud','{n} ưu đãi trong Ví quà và chương trình',{n: soUdDung}) : t('goi_ban_tra_ud_moi','Đăng nhập thành viên, trừ thẳng vào hoá đơn này')) }}</small></span><em>{{ G.ud.sdtCo ? udO.nut : t('goi_ban_tra_ud_mo','Dùng') }}</em></button>
              <button type="button" class="gb-ud" id="gbTraDiem" v-if="diemO" :class="{dung: diemO.dung}" :disabled="diemO.tat" @click="gb.doiDiem()"><i class="gb-ud-ic" aria-hidden="true">★</i><span><b>{{ diemO.ten }}</b><small>{{ diemO.phu }}</small></span><em v-if="diemO.nut">{{ diemO.nut }}</em></button>
              <p class="gb-loi" role="status" v-if="G.diem.loi">{{ G.diem.loi }}</p>
            </div>
            <button type="button" class="chk" id="gbTraVat" :class="{on: V.mo}" role="checkbox" :aria-checked="V.mo ? 'true' : 'false'" aria-controls="gbTraVatKhoi" @click="gb.doiVat()"><span class="bx">{{ V.mo ? '✓' : '' }}</span>
              <span class="tx"><span>{{ t('dat_banh_2b9cdf192','Xuất hoá đơn cho công ty') }}</span><small>{{ t('goi_ban_hd_truoc','Điền trước khi thanh toán, hoá đơn điện tử gửi vào email') }}</small></span></button>
            <div id="gbTraVatKhoi" v-if="V.mo">
              <div class="gb-xong" id="gbTraHdXong" v-if="V.luu==='xong'"><b>{{ t('goi_ban_hd_da_luu','Đã ghi thông tin hoá đơn') }}</b><span>{{ hdTom }}</span>
                <button type="button" class="gb-lien" id="gbTraHdSua" @click="gb.suaHd()">{{ t('goi_ban_hd_sua','Sửa thông tin') }}</button></div>
              <template v-else>
                <div class="fld"><label for="gb-tra-hd"><span>{{ t('dat_banh_bf1686a9c','Mã số thuế') }}</span></label>
                  <input id="gb-tra-hd" inputmode="numeric" maxlength="16" autocomplete="off" :placeholder="t('dat_banh_980763cf3','10 hoặc 13 số')" v-model="V.mst" @input="gb.traMstBan()">
                  <div class="hint" id="gbTraMstBao" :class="V.mstLoai">{{ V.mstBao || t('dat_banh_e90c92c6b','Gõ đủ mã số thuế, hệ thống sẽ tra tên công ty.') }}</div></div>
                <template v-if="V.tay">
                  <div class="fld"><label for="gb-tra-cty"><span>{{ t('dat_banh_24db39d3b','Tên công ty') }}</span></label><input id="gb-tra-cty" maxlength="200" autocomplete="organization" v-model="V.cty"></div>
                  <div class="fld"><label for="gb-tra-dc"><span>{{ t('dat_banh_8f0343ae6','Địa chỉ trên hoá đơn') }}</span></label><input id="gb-tra-dc" maxlength="300" autocomplete="off" v-model="V.dcCty"></div>
                </template>
                <div class="fld"><label for="gb-tra-mail"><span>{{ t('dat_banh_36311276d','Email nhận hoá đơn') }}</span></label>
                  <input id="gb-tra-mail" type="email" inputmode="email" maxlength="80" autocomplete="email" :placeholder="t('dat_banh_0995a8a86','ketoan@congty.vn')" v-model="V.mail"></div>
                <p class="gb-loi" id="gbTraHdLoi" role="status" v-if="V.loi">{{ V.loi }}</p>
                <button type="button" class="gb-ghost gb-hd-luu" id="gbTraHdLuu" :disabled="V.luu==='dang'" @click="gb.luuHd()">{{ V.luu==='dang' ? t('goi_ban_dang_gui','Đang gửi...') : t('goi_ban_hd_luu','Lưu thông tin hoá đơn') }}</button>
              </template>
            </div>
          </template>
          <template v-if="G.tra.khac">
            <div class="sec gb-sec"><h3><span>{{ t('goi_ban_sec_khac','Tiền mặt hoặc thẻ') }}</span></h3><i class="rule"></i></div>
            <button v-for="c in CACH_NGUOI" :key="c.ma" type="button" class="gb-ly" :class="{on: G.tra.cach===c.ma}" :data-cach="c.ma" :aria-pressed="String(G.tra.cach===c.ma)" @click="gb.chonCach(c.ma)">
              <i class="gb-ly-ic" aria-hidden="true"><bieu-tuong :ten="icCach(c.ma)"/></i><span><b>{{ c.ten }}</b><small>{{ c.phu }}</small></span><i class="gb-ly-chon" aria-hidden="true"></i></button>
            <button type="button" class="gb-lien" id="gbTraVeCk" @click="gb.traKhac(false)">{{ t('goi_ban_tra_ve_ck','Chuyển khoản ngay, không phải chờ') }}</button>
          </template>
          <template v-else>
            <div class="gb-ck" id="gbCk" v-if="ckHien" :data-tt="G.tra.ck.tt">
              <template v-if="ckCho">
                <p class="gb-phu">{{ t('goi_ban_ck_buoc','Chọn app ngân hàng của quý khách. App mở ra với số tiền và nội dung điền sẵn, quý khách chỉ cần xác nhận.') }}</p>
                <div class="gb-ck-app" id="gbCkApp">
                  <a v-for="a in ckApp" :key="a.ma" class="gb-ck-nut" :href="a.link" rel="noopener" :data-app="a.ma" @click="gb.moApp(a)"><b>{{ a.ten }}</b><small>{{ Number(a.tu_dien) ? t('goi_ban_ck_dien_san','Điền sẵn số tiền') : t('goi_ban_ck_dan','Mở app, dán nội dung') }}</small></a>
                </div>
                <button v-if="!G.tra.ck.them" type="button" class="gb-ck-them" id="gbCkThem" @click="G.tra.ck.them=true">{{ t('goi_ban_ck_them','Ngân hàng khác') }}</button>
                <div class="gb-ck-qr"><img :src="G.tra.ck.info.anh" :alt="t('goi_ban_ck_qr_alt','Mã VietQR chuyển khoản')" v-if="G.tra.ck.info.anh"><small>{{ t('goi_ban_ck_qr','Hoặc quét mã này bằng app ngân hàng bất kỳ') }}</small></div>
                <dl class="gb-ck-tt">
                  <div><dt>{{ t('goi_ban_ck_nh','Ngân hàng') }}</dt><dd>{{ G.tra.ck.info.ngan_hang }}</dd></div>
                  <div><dt>{{ t('goi_ban_ck_stk','Số tài khoản') }}</dt><dd><b>{{ G.tra.ck.info.stk }}</b><button type="button" class="gb-ck-chep" id="gbCkChepStk" @click="gb.chepCk('stk')">{{ G.tra.ck.chep==='stk' ? t('goi_ban_ck_da_chep','Đã chép') : t('goi_ban_ck_chep','Chép') }}</button></dd></div>
                  <div><dt>{{ t('goi_ban_ck_chu','Chủ tài khoản') }}</dt><dd>{{ G.tra.ck.info.chu_tk }}</dd></div>
                  <div><dt>{{ t('goi_ban_ck_nd','Nội dung') }}</dt><dd><b>{{ G.tra.ck.info.noi_dung }}</b><button type="button" class="gb-ck-chep" id="gbCkChepNd" @click="gb.chepCk('nd')">{{ G.tra.ck.chep==='nd' ? t('goi_ban_ck_da_chep','Đã chép') : t('goi_ban_ck_chep','Chép') }}</button></dd></div>
                </dl>
                <p class="gb-phu" role="status" id="gbCkCho">{{ t('goi_ban_ck_cho','Tiền về là bill tự thanh toán, quý khách không cần ra quầy. Giữ nguyên nội dung để hệ thống nhận ra bàn.') }}</p>
              </template>
              <div v-else class="gb-xong" id="gbCkXong"><b>{{ ckXong }}</b><span>{{ t('goi_ban_tra_bill_moi','Gọi thêm món sau khi đã thanh toán sẽ thành một bill mới.') }}</span></div>
            </div>
            <p class="gb-phu" id="gbCkDang" role="status" v-else-if="G.tra.ck.dang">{{ t('goi_ban_ck_dang','Đang lấy hoá đơn của bàn...') }}</p>
          </template>
        </template>
      </div>
      <footer class="gb-day gb-day-doc">
        <p class="gb-loi" id="gbTraLoi" role="status" v-if="traLoi">{{ traLoi }}</p>
        <button v-if="traDong" type="button" class="gb-cta" @click="gb.dongTra()">{{ t('goi_ban_dong','Đóng') }}</button>
        <button v-else type="button" class="gb-cta" id="gbTraGui" :disabled="traKhoa" @click="gb.guiTra()">{{ traNut }}</button>
        <button v-if="traGoiNguoi" type="button" class="gb-ghost gb-tra-nguoi" id="gbTraKhac" @click="gb.traKhac(true)"><bieu-tuong ten="vayTay"/>{{ t('goi_ban_tra_khac','Gọi nhân viên, trả tiền mặt hoặc thẻ') }}</button>
      </footer>
    </div>
  </section>

  <section class="sheet gb-sheet" id="gbChuong" :class="{open: G.chuong.mo}" role="dialog" aria-modal="true" aria-labelledby="gb-chuong-tieu">
    <div class="gb-khung">
      <header class="gb-dau-bang"><div class="gb-dau-chu"><small>{{ gb.nhanBan.value }}</small><h2 id="gb-chuong-tieu">{{ t('goi_ban_tro_giup','Trợ giúp') }}</h2></div>
        <button class="gb-x" type="button" :aria-label="t('goi_ban_dong','Đóng')" @click="gb.dongChuong()"><bieu-tuong ten="dong"/></button></header>
      <div class="gb-than">
        <template v-if="G.chuong.xong">
          <div class="gb-xong" id="gbChuongXong"><b>{{ t('goi_ban_chuong_da_bao','Đã báo quầy lúc {gio}. Nhân viên tới bàn {ban} trong giây lát.',{gio: G.chuong.xong.luc, ban: soBan}) }}</b>
            <span>{{ G.chuong.xong.lyDo }}</span>
            <span>{{ t('goi_ban_chuong_qua_lau_1369','Quá 3 phút chưa thấy nhân viên, quý khách vui lòng bấm lại.') }}</span></div>
        </template>
        <template v-else>
          <div class="sec gb-sec"><h3><span>{{ t('goi_ban_giup_may','Làm ngay trên điện thoại') }}</span></h3><i class="rule"></i></div>
          <div class="gb-giup">
            <button v-for="x in tuLam" :key="x.ma" type="button" class="gb-giup-o" :class="{lon: x.ma==='tra'}" :data-tulam="x.ma" @click="lamNgay(x.ma)">
              <i class="gb-ly-ic" aria-hidden="true"><bieu-tuong :ten="x.ic"/></i><span><b>{{ x.ten }}</b><small>{{ x.phu }}</small></span></button>
          </div>
          <div class="sec gb-sec"><h3><span>{{ t('goi_ban_giup_nguoi','Cần nhân viên tới bàn') }}</span></h3><i class="rule"></i></div>
          <div class="gb-giup-chip">
            <button v-for="ly in LY_DO_CAN_NGUOI" :key="ly" type="button" class="gb-giup-c" :class="{on: G.chuong.lyDo===ly}" :data-lydo="ly" :aria-pressed="String(G.chuong.lyDo===ly)" @click="G.chuong.lyDo=ly">
              <i aria-hidden="true"><bieu-tuong :ten="ICON_LY_DO[LY_DO_GOI.indexOf(ly)]"/></i>{{ chipLyDo(ly) }}</button>
          </div>
          <div class="fld" v-if="G.chuong.lyDo===LY_DO_GOI[4]"><label for="gb-chuong-chi-tiet"><span>{{ t('goi_ban_chuong_chi_tiet','Gõ vài chữ cho quầy') }}</span></label>
            <input id="gb-chuong-chi-tiet" maxlength="120" autocomplete="off" v-model="G.chuong.chiTiet"></div>
          <p class="gb-phu">{{ t('goi_ban_chuong_gioi_han','Mỗi bàn bấm được tối đa 3 lần trong 10 phút để tránh bấm nhầm.') }}</p>
        </template>
      </div>
      <footer class="gb-day gb-day-doc">
        <p class="gb-loi" id="gbChuongLoi" role="status" v-if="G.chuong.loi">{{ G.chuong.loi }}</p>
        <button v-if="G.chuong.xong" type="button" class="gb-cta" @click="gb.dongChuong()">{{ t('goi_ban_dong','Đóng') }}</button>
        <button v-else type="button" class="gb-cta" id="gbChuongGui" :disabled="G.chuong.dangGui || !G.chuong.lyDo" @click="gb.goiNhanVien()">{{ G.chuong.dangGui ? t('goi_ban_dang_gui','Đang gửi...') : t('goi_ban_chuong_gui','Báo quầy') }}</button>
      </footer>
    </div>
  </section>
</div>`;

export const GoiTaiBanNoi = {
  name: 'GoiTaiBanNoi',
  props: {kho: {type: Object, required: true}, tab: {type: String, default: ''}},
  components: {AnhMon, BieuTuong, GoiYMua},
  template: MAU_GOI_BAN_NOI,
  setup(props) {
    const gb = props.kho.goiBan;
    const G = gb.G;
    const tien = n => T.tienVN(n);
    const soBan = computed(() => (G.ban && G.ban.ban) || '');
    /* v1370 việc máy làm được trong bảng Trợ giúp; bấm là làm luôn, không gọi ai. */
    const tuLam = computed(() => {
      const w = G.ban && G.ban.wifi, ra = [
        {ma: 'tra', ic: 'theNganHang', ten: t('goi_ban_tinh_tien', 'Tính tiền'), phu: t('goi_ban_giup_tra', 'Xem hoá đơn, dùng điểm, voucher rồi thanh toán')},
        {ma: 'hd', ic: 'hoaDon', ten: t('goi_ban_giup_hd', 'Hoá đơn công ty'), phu: t('goi_ban_giup_hd_phu', 'Nhập mã số thuế, hệ thống tự tra tên')}];
      if (G.don.length) ra.push({ma: 'don', ic: 'tick', ten: t('goi_ban_giup_don', 'Món đã gọi'), phu: t('goi_ban_giup_don_phu', 'Xem quầy đã nhận món chưa')});
      if (w) ra.push({ma: 'wifi', ic: 'wifi', ten: t('goi_ban_giup_wifi', 'Wifi {ten}', {ten: w.ten}), phu: !w.mk ? t('goi_ban_giup_wifi_mo', 'Không cần mật khẩu') : (!G.wifi.mo ? t('o2o_wifi_bam', 'Chạm để chép mật khẩu wifi')
        : (G.wifi.chep === 'xong' ? t('goi_ban_giup_wifi_xong', 'Đã chép mật khẩu {mk}', {mk: w.mk}) : t('goi_ban_giup_wifi_mk', 'Mật khẩu: {mk}', {mk: w.mk})))});
      return ra;
    });
    function lamNgay(ma) {
      if (ma === 'wifi') return gb.vaoWifi();
      gb.dongChuong();
      return ma === 'don' ? gb.moDon() : gb.moTra({hoaDon: ma === 'hd'});
    }
    function moChuong(lyDo) { G.moGio = false; gb.moChuong(lyDo); }
    /* v642 màn Đơn của bàn: lượt mới nhất trên cùng; lượt bị từ chối, hết hạn
       vẫn hiện (khách biết món nào không lên) nhưng mờ và không vào tổng. */
    const luot = computed(() => G.don.map((d, i) => ({d, so: i + 1})).reverse().map(({d, so}) => {
      const tt = (d.tt && d.tt.trang_thai) || 'Chờ nhận';
      const luc = (d.tt && d.tt.luc) || '';
      return {ma: d.ma, trangThai: tt, khongTinh: TT_KHONG_TINH.includes(tt), cau: gb.cauDon(d),
        lop: tt === 'Đã nhận' ? 'ok' : (TT_KHONG_TINH.includes(tt) ? 'tat' : 'cho'),
        tieuDe: t('goi_ban_luot','Lượt {so}',{so}) + (luc ? ' · ' + luc : ''), mon: (d.tt && d.tt.mon) || []};
    }));
    /* Gọi thêm từ màn Đơn của bàn: đóng màn, đưa khách về ô tìm món. */
    function goiThem() {
      gb.dongDon();
      try { const n = document.getElementById('gbTim'); if (n && n.scrollIntoView) n.scrollIntoView({block: 'start', behavior: 'smooth'}); } catch (e) { /* node */ }
    }
    /* Dòng phụ của một món trong giỏ: tuỳ chọn rồi topping, gọn một dòng. */
    const chuDong = x => [x.thanhPhan ? moTaCombo(x.thanhPhan) : gb.chuTuyChon(x.tc, x.nhom), (x.tp || []).length ? '+ ' + x.tp.map(y => y.ten).join(', ') : '']
      .filter(Boolean).join(' · ');
    /* v643 ô Ưu đãi trong màn Đơn của bàn: đã chọn thì tên, số đã trừ (hoặc vì
       sao chưa trừ) và nút Đổi; chưa chọn thì mời đăng nhập Zalo. */
    const udO = computed(() => {
      /* Máy chưa gọi món nào thì không có lượt để đọc, lấy ưu đãi máy chủ vừa báo. */
      const hd = G.ud.hienTai, u = gb.tom.value.uuDai || (!G.don.length && hd ? {ten: hd.ten, giam: Number(hd.giam) || 0, lyDo: hd.ly_do || ''} : null);
      if (u) {
        return {co: 1, ten: u.ten || t('goi_ban_ud_tv', 'Ưu đãi thành viên'), nut: t('goi_ban_ud_doi', 'Đổi'),
          phu: u.giam > 0 ? t('goi_ban_ud_da_tru', 'Đã trừ {tien} vào hoá đơn của bàn', {tien: tien(u.giam)})
            : t('goi_ban_ud_chua_tru', 'Chưa trừ: {ly_do}', {ly_do: u.lyDo || t('goi_ban_ud_chua_du', 'chưa đủ điều kiện')})};
      }
      return {co: 0, ten: t('goi_ban_ud_tv', 'Ưu đãi thành viên'), nut: t('goi_ban_ud_chon', 'Chọn'),
        phu: t('tv767_ud_moi', 'Đăng nhập thành viên để dùng mã trong Ví quà')};
    });
    /* v1114 ô Điểm tích lũy: dùng được thì số điểm và nút Dùng, đang dùng thì nút Bỏ, không thì lý do. */
    const soDiem = n => new Intl.NumberFormat('vi-VN').format(Number(n) || 0);
    const diemO = computed(() => {
      const d = G.diem.the;
      if (!d || G.tv.trang_thai !== 'gan') return null;
      const cho = G.diem.dangGui;
      if (Number(d.da_tru) > 0) {
        return {dung: true, tat: cho, ten: t('goi_ban_diem_dang', 'Đang dùng {so} điểm', {so: soDiem(d.da_tru)}),
          phu: t('goi_ban_ud_da_tru', 'Đã trừ {tien} vào hoá đơn của bàn', {tien: tien(d.tien)}), nut: cho ? '...' : t('goi_ban_diem_bo', 'Bỏ')};
      }
      if (!(Number(d.toi_da) > 0)) {
        return {dung: false, tat: true, ten: t('goi_ban_diem_ten', 'Điểm tích lũy: {so}', {so: soDiem(d.so_du)}), phu: d.ly_do || '', nut: ''};
      }
      return {dung: false, tat: cho, ten: t('goi_ban_diem_ten', 'Điểm tích lũy: {so}', {so: soDiem(d.so_du)}),
        phu: t('goi_ban_diem_duoc', 'Dùng {so} điểm, giảm {tien} cho hoá đơn này', {so: soDiem(d.toi_da), tien: tien(d.tien)}), nut: cho ? '...' : t('goi_ban_diem_nut', 'Dùng')};
    });
    const traGoiNguoi = computed(() => !G.tra.xong && !G.tra.khac && traMo.value);
    /* Chip ngắn cho hai chip một hàng; lời gửi quầy vẫn là LY_DO_GOI. */
    const chipLyDo = ly => [t('goi_ban_chip_nv', 'Gọi nhân viên'), '', t('goi_ban_chip_nuoc', 'Nước lọc, đá'), t('goi_ban_chip_dao', 'Dao nĩa, khăn'), t('goi_ban_chip_khac', 'Việc khác')][LY_DO_GOI.indexOf(ly)] || ly;
    const soUdDung = computed(() => G.ud.ds.filter(x => Number(x.dung_duoc)).length);
    /* Mọi lượt đã vào hoá đơn thì thanh đáy MỜI khách tự trả; còn lượt chờ thì vẫn Xem đơn. */
    const moiTra = computed(() => !!gb.tom.value.coHoaDon && !gb.tom.value.coNgoai && gb.tom.value.canTra > 0);
    const udDangNhap = computed(() => G.ud.buoc === 'sdt' || G.ud.buoc === 'ma');
    /* v677 tích điểm: câu và chip theo trạng thái máy chủ báo (tich_diem_ban). */
    const tvCau = computed(() => ({
      gan: t('goi_ban_club_gan', 'Hoá đơn bàn {ban} đang tích điểm cho số này', {ban: soBan.value}),
      cho: t('goi_ban_club_cho', 'Quầy nhận món xong thì hoá đơn bàn {ban} tự tích điểm cho số này', {ban: soBan.value}),
      khac: t('goi_ban_club_khac', 'Hoá đơn bàn đã tích điểm cho một số khác. Cần đổi thì báo nhân viên.'),
    })[G.tv.trang_thai] || (G.tv.dangGan ? t('goi_ban_club_dang', 'Đang gắn số này vào hoá đơn của bàn...') : t('goi_ban_club_chua', 'Hoá đơn của bàn chưa tích điểm cho số này')));
    const tvNutGan = computed(() => G.tv.trang_thai === 'trong' && !G.tv.dangGan);
    const tvChip = computed(() => ({
      gan: {lop: 'ok', chu: t('goi_ban_club_da_gan', 'Đã gắn')},
      cho: {lop: 'cho', chu: t('goi_ban_club_chip_cho', 'Chờ quầy')},
      khac: {lop: 'tat', chu: t('goi_ban_club_chip_khac', 'Số khác')},
    })[G.tv.trang_thai] || {lop: '', chu: ''});
    const udDau = computed(() => (G.ud.sdtCo ? t('goi_ban_ud_so', 'Số {sdt}', {sdt: G.ud.sdtCo}) : gb.nhanBan.value));
    /* Ví quà trước, chương trình sau; dòng không dùng được mờ kèm lý do. */
    const nhomUd = computed(() => [['vi', t('goi_ban_ud_vi', 'Ví quà của quý khách')], ['ctkm', t('goi_ban_ud_ct', 'Chương trình đang chạy')]]
      .map(([ma, ten]) => ({ma, ten, ds: G.ud.ds.filter(x => x.nhom === ma).map(x => ({...x, dung: !!Number(x.dung_duoc),
        tag: x.giam == null ? t('goi_ban_ud_sau_nhan', 'Tính khi quầy nhận món')
          : (Number(x.dung_duoc) ? t('goi_ban_ud_giam', 'Giảm {tien}', {tien: tien(x.giam)}) : (x.ly_do || t('goi_ban_ud_chua_du', 'chưa đủ điều kiện')))}))}))
      .filter(n => n.ds.length));
    const udDungDuoc = computed(() => !G.ud.dangGui && G.ud.ds.some(x => x.khoa === G.ud.chon && Number(x.dung_duoc)));
    /* v662 WEBORDER: trả trước, không có tiền mặt; thẻ chỉ khi cổng OnePay đang bật. */
    const ptWeb = computed(() => PAYS.filter(p => p.k !== 'cash' && (!p.the || !!(props.kho.S && props.kho.S.cauHinh && Number(props.kho.S.cauHinh.onepay) === 1))));
    const phiWebChu = computed(() => {
      const g = G.web.gia;
      if (!g || g.trang_thai_phi === 'thieu_dia_chi') return t('web_giao_phi_cho_dc', 'Điền địa chỉ để báo phí');
      if (g.trang_thai_phi === 'mien_phi') return t('web_giao_mien_phi', 'Miễn phí');
      return (g.phi === null || g.phi === undefined) ? t('web_giao_phi_chua_ro', 'Chưa báo được') : tien(g.phi);
    });
    /* Biểu thức && để ngoài khuôn (bản Vue chạy trong node không giải mã thực thể). */
    const giamWeb = computed(() => Number((G.web.gia || {}).giam) || 0);
    async function datWeb() {
      const m = await gb.datWeb();
      if (m && m.ok && m.duong_dan && /^\/banh\/xong\/[A-Za-z0-9_-]+$/.test(m.duong_dan)) {
        try { window.location.assign(m.duong_dan); } catch (e) { /* node */ }
      }
      return m;
    }
    /* v678 chuyển khoản ngay. Biểu thức && để ngoài khuôn (bộ kiểm node). */
    const icCach = ma => (ma === 'ban' ? 'vayTay' : 'cuaHang');
    const CACH_NGUOI = CACH_TRA.filter(c => c.ma !== 'ck'), V = G.tra.vat;
    /* Số tiền đọc từ hoá đơn của bàn trên máy chủ; chưa đọc được thì tạm theo các lượt của máy này. */
    const traTien = computed(() => (G.tra.ck.info ? tien(G.tra.ck.info.tien) : (gb.tom.value.soLuot ? tien(gb.tom.value.canTra) : '...')));
    const traNhan = computed(() => (G.tra.ck.tt === 'da_tra' ? t('goi_ban_da_tra', 'Đã thanh toán') : t('goi_ban_can_tra', 'Cần thanh toán')));
    const traMon = computed(() => (G.tra.ck.info && G.tra.ck.info.mon) || []);
    const traSoMon = computed(() => traMon.value.reduce((a, x) => a + (Number(x.sl) || 0), 0));
    const traMo = computed(() => ckCho.value);
    const traConCho = computed(() => ckHien.value && ckCho.value && gb.tom.value.choNhan > 0);
    const hdTom = computed(() => [V.cty, V.mst, V.mail].map(x => String(x || '').trim()).filter(Boolean).join(' · '));
    const ckHien = computed(() => !!G.tra.ck.info);
    const ckCho = computed(() => G.tra.ck.tt === 'cho' || !G.tra.ck.tt);
    const ckApp = computed(() => appCk(G.tra.ck.info && G.tra.ck.info.app, G.tra.ck.them));
    const ckChip = computed(() => {
      const tt = G.tra.ck.tt;
      if (tt === 'da_tra') return {lop: 'ok', chu: t('goi_ban_ck_chip_da', 'Đã nhận tiền')};
      if (tt === 'da_chot') return {lop: 'ok', chu: t('goi_ban_ck_chip_chot', 'Quầy đã tính tiền')};
      if (tt === 'huy') return {lop: 'xam', chu: t('goi_ban_ck_chip_huy', 'Bill đã huỷ')};
      return {lop: 'cho', chu: t('goi_ban_ck_chip_cho', 'Chờ tiền về')};
    });
    const ckXong = computed(() => {
      const tt = G.tra.ck.tt;
      if (tt === 'huy') return t('goi_ban_ck_huy', 'Bill của bàn đã huỷ. Quý khách hỏi nhân viên trước khi chuyển khoản.');
      if (tt === 'da_chot') return t('goi_ban_ck_chot', 'Quầy đã tính tiền bill bàn {ban}. Quý khách không cần chuyển khoản nữa.', {ban: soBan.value});
      return t('goi_ban_ck_xong', 'Đã nhận đủ tiền. Bill bàn {ban} đã thanh toán, cảm ơn quý khách.', {ban: soBan.value});
    });
    const traLoi = computed(() => G.tra.loi || (G.tra.cach === 'ck' ? G.tra.ck.loi : ''));
    const traDong = computed(() => !!G.tra.xong || (G.tra.cach === 'ck' && !!G.tra.ck.info && !ckCho.value));
    const traKhoa = computed(() => G.tra.dangGui || !G.tra.cach || (G.tra.cach === 'ck' && G.tra.ck.dang));
    const traNut = computed(() => {
      if (G.tra.cach === 'ck') {
        if (G.tra.ck.dang) return t('goi_ban_dang_gui', 'Đang gửi...');
        return G.tra.ck.info ? t('goi_ban_ck_kiem', 'Kiểm tra tiền về') : t('goi_ban_ck_lai', 'Thử lại');
      }
      return G.tra.dangGui ? t('goi_ban_dang_gui', 'Đang gửi...') : (G.tra.cach === 'ban' ? t('goi_ban_tra_goi_nv', 'Gọi nhân viên tới thu') : t('goi_ban_tra_bao_quay', 'Báo quầy chuẩn bị'));
    });
    /* Tuỳ chọn pha chế và chip ghi chú cùng một nguồn từ máy chủ, chỉ tách khối khi hiện. */
    const nhomChon = computed(() => (G.chon ? G.chon.nhomTc.filter(n => !n.gc) : []));
    const nhomGhiChu = computed(() => (G.chon ? G.chon.nhomTc.filter(n => n.gc) : []));
    return {gb, G, t, tien, soBan, nhomChon, nhomGhiChu, giaDong, LY_DO_GOI, ICON_LY_DO, moChuong, chuDong, luot, goiThem, CACH_TRA,
      udO, diemO, udDangNhap, udDau, nhomUd, udDungDuoc, tvCau, tvChip, tvNutGan, ptWeb, phiWebChu, datWeb, giamWeb,
      icCach, LY_DO_CAN_NGUOI, CACH_NGUOI, V, tuLam, lamNgay, traTien, traGoiNguoi, chipLyDo, moiTra, soUdDung, traNhan, traMon, traSoMon, traMo, traConCho, hdTom, ckHien, ckCho, ckApp, ckChip, ckXong, traLoi, traDong, traKhoa, traNut};
  }
};
