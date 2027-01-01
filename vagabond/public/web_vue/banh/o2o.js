/* Trang khách quét QR dán trên bàn để gọi món (O2O), bố cục như app đồ ăn trên điện
   thoại (anh Việt 31/12/2026: "nhìn như mấy cái food app... cho khách hào hứng hơn khi
   chọn món"). Chỉ dựng khi mở từ QR của bàn; tab Giao bánh tại tiệm giữ khuôn cũ trong mau.js.

   Thành phần này CHỈ bày món: mọi số, giá, giỏ, quy tắc thêm món vẫn ở kho-goi-ban.js;
   bảng chọn món, giỏ, đơn của bàn, gọi nhân viên vẫn là GoiTaiBanNoi. Không v-html. */
import {t, tMon} from '../kho/chu.js';
import {computed, ref, watch, onMounted, onBeforeUnmount, nextTick} from '../lib/vue.esm-browser.prod.js';
import * as T from '../kho/thuan.js';
import {AnhMon} from './thanh-phan.js';
import {BieuTuong} from './bieu-tuong.js';
import {GoiTaiBan} from './goi-tai-ban.js';
import {khoiO2O, cacNhiet, moTaCombo, LINK_CAI_DAT_WIFI} from './kho-goi-ban.js';

/* Bánh còn từ mức này trở xuống mới ghi "Chỉ còn N": báo đúng lúc cần, không rối thẻ. */
export const CON_IT = 3;
/* Dải nhóm dính cao bao nhiêu: chạm nhóm thì cuộn chừa đúng chỗ này. Khớp o2o.css. */
const CHUA = 124;

/* Một món trên lưới. kieu 'lon' là thẻ băng ngang (Được gọi nhiều, Combo). */
export const TheMonO2o = {
  name: 'TheMonO2o',
  props: {m: {type: Object, required: true}, gb: {type: Object, required: true}, kieu: {type: String, default: 'luoi'}},
  components: {AnhMon, BieuTuong},
  template: `
<article class="oo-the" :class="{lon: kieu==='lon', het: het}" :data-ma="m.ma">
  <div class="oo-khung">
    <button type="button" class="oo-anh" :aria-label="t('o2o_xem_mon','Xem {ten}',{ten})" @click="gb.xemMon(m)"><anh-mon :src="m.anh" :nhe="gb.anhNhe(m.anh)"/></button>
    <span class="oo-nhan it" v-if="it">{{ t('o2o_chi_con','Chỉ còn {so}',{so: m.con}) }}</span>
    <span class="oo-nhan" v-else-if="tietKiem">{{ t('o2o_tiet_kiem','Tiết kiệm {tien}',{tien: tietKiem}) }}</span>
    <div class="oo-dem" v-if="goi" :class="{nhieu: sl > 0}">
      <template v-if="sl > 0"><button type="button" class="oo-tru" :data-bot="m.ma" :aria-label="t('o2o_bot_mon','Bớt một {ten}',{ten})" @click="gb.bot(m)"><bieu-tuong ten="tru"/></button><b aria-live="polite">{{ sl }}</b></template>
      <button type="button" class="oo-cong" :data-them="m.ma" :aria-label="t('goi_ban_them_mon','Thêm {ten} vào giỏ gọi món',{ten})" @click="gb.bamThem(m)"><bieu-tuong ten="cong"/></button>
    </div>
  </div>
  <button type="button" class="oo-chu" @click="gb.xemMon(m)">
    <b>{{ ten }}</b>
    <small v-if="phu">{{ phu }}</small>
    <span class="oo-gia"><i v-if="tu">{{ t('mv_gia_tu','từ') }}</i>{{ tien(m.gia) }}<s v-if="m.gocHien">{{ tien(m.gocHien) }}</s><em class="oo-loai" v-if="nhiet.length">{{ nhiet.map(gb.nhanNhiet).join(' · ') }}</em></span>
  </button>
</article>`,
  setup(props) {
    const m = computed(() => props.m);
    const tien = n => T.tienVN(n);
    const ten = computed(() => (m.value.loai === 'banh' ? tMon(m.value.ma, 'ten', m.value.ten) : m.value.ten));
    const goi = computed(() => props.gb.cheDo.value === 'goi');
    const sl = computed(() => props.gb.slCua(m.value));
    const con = computed(() => (m.value.loai === 'nuoc' ? Infinity : Number(m.value.con) || 0));
    const it = computed(() => con.value > 0 && con.value <= CON_IT);
    const het = computed(() => con.value <= 0);
    const tietKiem = computed(() => { const k = (Number(m.value.gocHien) || 0) - (Number(m.value.gia) || 0); return m.value.loai === 'combo' && k > 0 ? tien(k) : ''; });
    const nhiet = computed(() => cacNhiet(m.value));
    const tu = computed(() => new Set((m.value.bienThe || []).map(b => b.gia)).size > 1);
    const phu = computed(() => (m.value.loai === 'combo' ? moTaCombo(m.value.thanh_phan || m.value.thanhPhan || []) : ''));
    return {t, tien, ten, goi, sl, it, het, tietKiem, nhiet, tu, phu};
  }
};

export const ManO2o = {
  name: 'ManO2o',
  props: {kho: {type: Object, required: true}, qh: {type: Object, default: null}, logo: {type: String, default: ''}, tab: {type: String, default: 'store'}},
  components: {AnhMon, BieuTuong, GoiTaiBan, TheMonO2o},
  template: `
<div class="oo" id="manO2O">
  <div class="oo-dau" id="gbDau">
    <img class="oo-logo" v-if="logo" :src="logo" :alt="t('dat_banh_913466c0d','The Vagabond Pâtisserie')">
    <div class="oo-ban"><b>{{ t('goi_ban_ban','Bàn') }} {{ G.ban.ban }}</b><small>{{ G.ban.ten }}</small></div>
    <button type="button" class="oo-chuong" id="gbChuongNut" v-if="gb.cheDo.value==='goi'" @click="gb.moChuong('')"><bieu-tuong ten="chuong"/><span>{{ t('goi_ban_chuong_nut','Gọi nhân viên') }}</span></button>
  </div>
  <div class="oo-dong" id="gbNgoaiGio" v-if="gb.cheDo.value==='dong'" role="status">{{ t('goi_ban_ngoai_gio','Quầy đang ngoài giờ mở cửa ({gio}). Quý khách xem món, quầy mở cửa thì gọi được.',{gio: G.ban.gio || ''}) }}</div>
  <h1 class="oo-chao">{{ t('o2o_chao','Lựa bánh gì đây cho tâm trạng hôm nay?') }}</h1>
  <div class="gb-tim oo-tim" id="gbTim">
    <bieu-tuong ten="kinhLup"/>
    <input id="gbTimO" type="search" enterkeyhint="search" autocomplete="off" :placeholder="t('goi_ban_tim','Tìm món, ví dụ trà lài, canelé')" :aria-label="t('goi_ban_tim','Tìm món, ví dụ trà lài, canelé')" v-model="S.timQuay">
    <button v-if="S.timQuay" type="button" class="gb-tim-xoa" :aria-label="t('goi_ban_tim_xoa','Xoá chữ tìm')" @click="S.timQuay=''"><bieu-tuong ten="dong"/></button>
  </div>
  <section class="oo-wifi" id="gbWifi" v-if="wifi" :aria-label="t('o2o_wifi','Wifi')">
    <button type="button" class="oo-wifi-nut" id="gbWifiNut" :aria-expanded="G.wifi.mo ? 'true' : 'false'" @click="gb.vaoWifi()"><bieu-tuong ten="wifi"/><span><b>{{ wifi.ten }}</b><small>{{ wifiMoi }}</small></span></button>
    <div class="oo-wifi-chi" id="gbWifiChi" v-if="G.wifi.mo">
      <p v-if="wifi.mk" class="oo-wifi-mk"><span>{{ t('o2o_wifi_mk','Mật khẩu') }}</span><b id="gbWifiMk">{{ wifi.mk }}</b></p>
      <p role="status" id="gbWifiBao">{{ wifiBao }}</p>
      <a v-if="gb.mayWifi==='android'" class="oo-wifi-mo" id="gbWifiCaiDat" :href="LINK_CAI_DAT_WIFI">{{ t('o2o_wifi_mo_cai_dat','Mở Cài đặt Wifi') }}</a>
    </div>
  </section>
  <goi-tai-ban :kho="kho" :tab="tab"/>
  <template v-if="qh">
    <nav class="oo-nhom" id="ooNhom" v-if="khoi.length > 1" :aria-label="t('o2o_nhom','Nhóm món')"><button v-for="k in khoi" :key="k.k" type="button" :data-nhom="k.k" :aria-pressed="String(k.k===dang)" @click="toi(k.k)">{{ k.ten }}</button></nav>
    <div class="oo-khong" id="gbTimRong" v-if="qh.rong==='tim'">{{ t('goi_ban_tim_rong','Không có món nào khớp "{tim}". Quý khách thử chữ khác hoặc chọn nhóm.',{tim: qh.tim}) }}</div>
    <div class="oo-khong" v-else-if="qh.rong">{{ t('o2o_het_mon','Quầy hiện chưa có món gọi được. Quý khách vui lòng hỏi nhân viên tại quầy.') }}</div>
    <div id="storeLuoi" v-else>
      <section class="oo-muc" v-for="k in khoi" :key="k.k" :data-muc="k.k" :aria-label="k.ten">
        <h2>{{ k.ten }}</h2>
        <div :class="k.kieu==='lon' ? 'oo-bang' : 'oo-luoi'"><the-mon-o2o v-for="m in k.mon" :key="m.loai + m.ma" :m="m" :gb="gb" :kieu="k.kieu"/></div>
      </section>
    </div>
    <p class="oo-cuoi">{{ t('o2o_cuoi','Số bánh trên tủ cập nhật liên tục theo từng hoá đơn tại quầy.') }}</p>
  </template>
  <div class="oo-khong" v-else>{{ S.storeLoi ? t('quay_rong','Chưa có dữ liệu tại điểm bán. Quý khách thử tải lại hoặc liên hệ chúng tôi.') : t('o2o_dang_tai','Đang mở thực đơn...') }}<button v-if="S.storeLoi" type="button" class="cm-nut" @click="kho.napQuay()">{{ t('tai_lai_quay','Tải lại danh sách') }}</button></div>
</div>`,
  setup(props) {
    const gb = props.kho.goiBan, G = gb.G, S = props.kho.S;
    const khoi = computed(() => khoiO2O(props.qh, props.qh ? props.qh.hot : [], t));
    const dang = ref('');
    watch(khoi, ds => { if (!ds.some(k => k.k === dang.value)) dang.value = ds.length ? ds[0].k : ''; }, {immediate: true});
    const muc = () => Array.from(document.querySelectorAll('#storeLuoi [data-muc]'));
    /* Chạm nhóm: nhóm sáng ngay và giữ tới khi cuộn xong, không nhảy qua từng nhóm ở giữa. */
    let khoaToi = 0, xep = 0;
    function toi(k) {
      const n = muc().find(x => x.getAttribute('data-muc') === k);
      if (!n) return;
      dang.value = k; khoaToi = Date.now() + 700;
      const em = window.matchMedia && window.matchMedia('(prefers-reduced-motion:reduce)').matches;
      window.scrollTo({top: Math.max(0, n.getBoundingClientRect().top + window.scrollY - CHUA + 1), behavior: em ? 'auto' : 'smooth'});
    }
    function theo() {
      xep = 0;
      if (Date.now() < khoaToi) return;
      let k = '';
      const ds = muc();
      for (const n of ds) { if (n.getBoundingClientRect().top <= CHUA + 40) k = n.getAttribute('data-muc'); else break; }
      dang.value = k || (ds[0] ? ds[0].getAttribute('data-muc') : '');
    }
    const cuon = () => { if (!xep) xep = window.requestAnimationFrame(theo); };
    /* Nhóm đang sáng luôn nằm trong tầm nhìn của dải; chỉ cuộn dải, không động tới trang. */
    watch(dang, () => nextTick(() => {
      const d = typeof document.getElementById === 'function' ? document.getElementById('ooNhom') : null;
      const n = d && d.querySelector('[aria-pressed=true]');
      if (n) d.scrollTo({left: n.offsetLeft - (d.clientWidth - n.offsetWidth) / 2, behavior: 'smooth'});
    }));
    onMounted(() => { if (typeof window !== 'undefined' && window.addEventListener) window.addEventListener('scroll', cuon, {passive: true}); });
    onBeforeUnmount(() => { if (typeof window !== 'undefined' && window.removeEventListener) window.removeEventListener('scroll', cuon); });
    /* Wifi của cửa hàng: máy chủ chỉ trả khi QR của bàn đúng và quầy đang mở. */
    const wifi = computed(() => (G.ban && G.ban.wifi) || null);
    const wifiMoi = computed(() => (wifi.value.mk ? (gb.mayWifi === 'android' ? t('o2o_wifi_bam_android', 'Chạm để chép mật khẩu và mở Cài đặt Wifi') : t('o2o_wifi_bam', 'Chạm để chép mật khẩu wifi'))
      : t('o2o_wifi_bam_mo', 'Wifi không cần mật khẩu, chạm để xem cách vào')));
    const wifiBao = computed(() => {
      const w = wifi.value, ten = w.ten;
      if (!w.mk) return t('o2o_wifi_chi_mo', 'Vào Cài đặt, Wifi, chọn {ten}.', {ten});
      if (G.wifi.chep === 'loi') return t('o2o_wifi_chi_loi', 'Máy chưa chép được. Quý khách nhấn giữ vào mật khẩu để chép, rồi vào Cài đặt, Wifi, chọn {ten}.', {ten});
      if (!G.wifi.chep) return '';
      return t('o2o_wifi_chi', 'Đã chép mật khẩu. Vào Cài đặt, Wifi, chọn {ten}, nhấn giữ ô mật khẩu rồi bấm Dán.', {ten});
    });
    return {gb, G, S, t, khoi, dang, toi, wifi, wifiMoi, wifiBao, LINK_CAI_DAT_WIFI};
  }
};
