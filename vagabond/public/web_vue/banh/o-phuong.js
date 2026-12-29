/* Ô Phường giao: MỘT ô dùng chung cho màn Thông tin đơn hàng (/banh) và trang Bánh sỉ (/banh-si).

   v684 (BẢN 2 mục 2.3): ô gõ tìm phường mới thay ô chọn 20 khu vực. Gõ tên phường mới, tên quận cũ
   hay phường cũ, không dấu cũng tìm được. Bảng phường đến từ máy chủ (cau_hinh_web.phuong).
   v1188 (anh Việt 29/12/2026: "không tách ra như màn check out à, phường phải tách chứ"): tách khỏi
   mau.js và kho-banh.js để trang Bánh sỉ dùng đúng ô này. */
import {computed} from '../lib/vue.esm-browser.prod.js';
import {t} from '../kho/chu.js';
import * as T from '../kho/thuan.js';

/* Phần tính của ô. `co` là đối tượng reactive giữ {phuong, phTim, phMo}; `ds()` trả bảng phường;
   `khiDoi` chạy sau khi khách chọn hoặc bỏ phường; `baoNgoai` false thì không ghi "chưa tính được"
   (trang Bánh sỉ không tính phí giao). */
export function taoPhuong({co, ds, t: chu = t, khiDoi = () => {}, baoNgoai = true}) {
  const timPhuong = ma => (!ma ? null : ds().find(p => p.ma === ma) || null);
  const phuongDangChon = computed(() => timPhuong(co.phuong));
  /* Máy chủ trả tên quận cũ ('Quận 3'); chữ 'cũ' lấy từ bảng chữ (Codex #606). */
  const chuQuanCu = p => (p.quan_cu ? p.quan_cu + ' ' + chu('ph684_cu', 'cũ') : '');
  const goiYPhuong = computed(() => {
    if (!co.phMo) return [];
    return T.locPhuong(ds(), co.phTim).map(p => ({ma: p.ma, ten: p.ten, khop: p.khop || '',
      phu: chuQuanCu(p) + (p.cu && p.cu.length ? ' · ' + (p.khop && p.khop !== p.quan_cu ? p.khop : p.cu.slice(0, 3).join(', ')) : ''),
      ngoai: baoNgoai && p.loai === 'mot_phan'}));
  });
  /* Chữ hiện trong ô khi đã chọn: "Phường … · Quận X cũ". */
  const theoPhuong = computed(() => { const p = phuongDangChon.value; return p ? {chu: p.ten + ' · ' + chuQuanCu(p)} : null; });
  function moPhuong() { co.phMo = true; co.phTim = ''; }
  function goPhuong(v) { co.phTim = String(v || ''); co.phMo = true; }
  function dongPhuong() { co.phMo = false; co.phTim = ''; }
  function chonPhuong(ma) { const p = timPhuong(ma); if (!p) return; co.phuong = p.ma; dongPhuong(); khiDoi(); }
  function boPhuong() { co.phuong = ''; dongPhuong(); khiDoi(); }
  return {dsPhuong: ds, timPhuong, phuongDangChon, goiYPhuong, theoPhuong, moPhuong, goPhuong, dongPhuong, chonPhuong, boPhuong};
}

export const OPhuong = {
  name: 'OPhuong',
  props: {kho: Object, co: Object, coBang: Boolean},
  methods: {t},
  template: `<div class="fld" id="phuongBlock" v-show="coBang"><label for="f-phuong"><span>{{ t('ph684_nhan','Phường giao') }}</span></label>
  <div class="ph-o" :class="{mo: co.phMo, da: !!kho.theoPhuong.value && !co.phMo}">
    <svg class="ph-ghim" aria-hidden="true" viewBox="0 0 24 24"><path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/></svg>
    <input id="f-phuong" type="text" autocomplete="off" role="combobox" aria-autocomplete="list" aria-controls="phuongDs" :aria-expanded="co.phMo ? 'true' : 'false'"
      :placeholder="t('ph684_goi','Gõ tên phường, quận cũ hoặc phường cũ')"
      :value="co.phMo ? co.phTim : (kho.theoPhuong.value ? kho.theoPhuong.value.chu : '')"
      @focus="kho.moPhuong()" @input="kho.goPhuong($event.target.value)" @keydown.esc="kho.dongPhuong()">
    <button v-if="!co.phMo && kho.theoPhuong.value" type="button" class="ph-bo" :aria-label="t('ph684_bo','Bỏ phường đã chọn')" @click="kho.boPhuong()"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  </div>
  <div class="ph-ds" id="phuongDs" role="listbox" v-if="co.phMo && co.phTim.trim()">
    <button v-for="p in kho.goiYPhuong.value" :key="p.ma" type="button" role="option" class="ph-dong" @mousedown.prevent @click="kho.chonPhuong(p.ma)">
      <span class="ph-chu"><b>{{ p.ten }}</b><small><template v-for="(m, i) in p.phu.split(p.khop || '\u0000')" :key="i"><template v-if="i"><em>{{ p.khop }}</em></template>{{ m }}</template></small></span>
      <span class="ph-tien" v-if="p.ngoai">{{ t('ph684_chua_tinh','chưa tính được') }}</span>
    </button>
    <p class="ph-rong" v-if="!kho.goiYPhuong.value.length">{{ t('ph684_rong','Không thấy phường này trong vùng giao. Quý khách gõ địa chỉ bên dưới hoặc gọi cho chúng tôi.') }}</p>
  </div>
</div>`
};
