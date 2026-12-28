/* Bo ca kiem HANH VI cho man danh sach ho so thanh toan.
 *
 * Khac han bo kiem thu tang khung: cho kia do CHUOI trong ma nguon, cho nay
 * CHAY THAT ham `scrHoSoTT`, dung DOM gia, roi ban su kien nhu nguoi that go
 * va bam. Codex neu tren PR #207: "hai ca moi dang kiem tra su co mat cua
 * chuoi code, chua chay chuoi tuong tac". Tep nay la cau tra loi cho cho do.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/chay.js
 * Ma tra ve 0 la dat het. Chay duoc tren may CI vi buoc `node --check` cua
 * cong da chung minh may do co node, va tep nay khong can goi ngoai nao.
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');

function docTep(ten) { return fs.readFileSync(path.join(BEP, ten), 'utf8'); }

/* Lay dung mot ham that tu tep khac, khong bia lai. Bia lai la kiem thu tu
   noi chuyen voi chinh minh: `posChipNut` phai la ban that thi cai chip moi
   mang dung thuoc tinh `data-hstkc` ma man hinh dua vao. */
/* Lay nguyen mot dong khai bao that, de con so nguong khong bi go lai o day
   roi lech voi ban that. */
function layDong(src, dau) {
  var i = src.indexOf(dau);
  if (i < 0) throw new Error('Khong thay dong ' + dau);
  return src.slice(i, src.indexOf('\n', i));
}

function layNeuCo(src, ten) {
  return src.indexOf('function ' + ten + '(') >= 0 ? layHam(src, ten) : '';
}

function layHam(src, ten) {
  var dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  /* Ham async thi tu khoa `async` nam TRUOC chu `function`, phai keo vao
     khong thi `await` ben trong thanh loi cu phap. */
  if (src.slice(Math.max(0, dau - 6), dau) === 'async ') dau -= 6;
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}

var ket = { dat: 0, hong: 0, loi: [] };

function dung(mo, dk) {
  if (!dk) throw new Error(mo + ': duoc false, mong true');
}
function bang(mo, a, b) {
  if (a !== b) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b));
}

/* ---------- dung moi truong ---------- */

function dungMan(canh) {
  canh = canh || {};
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);

  var goiApi = [];
  var daGo = [];
  var dangCho = [];

  var that = {
    S: {user: 'thu@example.invalid', roles: canh.vai || ['Accounts Manager']},
    document: tai,
    window: {},
    console: console,
    Math: Math, JSON: JSON, Date: Date, String: String, Number: Number,
    Array: Array, Object: Object, RegExp: RegExp, Promise: Promise,
    setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, parseInt: parseInt,

    /* Chan ca phan chan trang vao cung mot khung. Man Chi tu TK cong ty dat
       hai nut Luu o chan va goi thang `getElementById('huLuu').onclick`, nen
       bo chan trang di la ca kiem no ngay o dong do chu khong phai o cho
       dang kiem. */
    frame: function (tieuDe, html, o) {
      khung.innerHTML = html + ((o && o.footer) || '');
      return khung;
    },
    api: function (duong, ts) {
      goiApi.push({ duong: duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      if (duong === 'vagabond.ho_so_tt.danh_sach_apptt') return Promise.resolve(canh.danhSach || { rows: [], nhan: {}, quyen: {}, tk_chi_co: [] });
      if (duong === 'vagabond.ho_so_tt.xuat_excel_apptt') return Promise.resolve({ ten_file: 'x.xlsx', b64: '' });
      if (duong === 'vagabond.ho_so_tt.ds_tai_khoan') return Promise.resolve({ tk: canh.tk || [] });
      if (duong === 'vagabond.ho_so_tt.ds_tk_cong_ty') return Promise.resolve({ tk: canh.tkCty || [{ ma: '11211 - VGB', ten: 'MB', so_tk: '31561568' }] });
      if (duong === 'vagabond.ho_so_tt.ds_ncc_con_no') return Promise.resolve({ ncc: canh.nccNo || [] });
      if (duong === 'vagabond.ho_so_tt.ds_ncc_chon') return Promise.resolve({ ncc: canh.nccChon || [] });
      if (duong === 'vagabond.ho_so_tt.hoa_don_cho_tra') return Promise.resolve(canh.hoaDon || { rows: [], tong: 0, qua_han: 0 });
      if (duong === 'vagabond.ho_so_tt.ds_tk_hoan_ung') return Promise.resolve(canh.tkHoan || { tk: [], doan: 0 });
      if (duong === 'vagabond.ho_so_tt.sepay_ocb' && canh.sepay) return Promise.resolve(canh.sepay(ts));
      if (duong === 'vagabond.ho_so_tt.tao' && canh.taoTra) return Promise.resolve(canh.taoTra);
      if (duong === 'vagabond.ho_so_tt.ds_nguoi_ung') {
        /* Tra ve theo tu khoa de ca kiem chung minh duoc rang bam Enter la
           HOI THAT may chu, chu khong phai loc lai tren danh sach cu. Ham
           `nguoiUngTim` duoc tra ve mang HOAC mot promise, de ca kiem thu
           tu phan hoi giu duoc phan hoi lai roi tha ra sau. */
        var q = (ts && ts.tu_khoa) || '';
        if (q && canh.nguoiUngTim) {
          return Promise.resolve(canh.nguoiUngTim(q)).then(function (ds) { return { ncc: ds }; });
        }
        return Promise.resolve({ ncc: canh.nguoiUng || [] });
      }
      if (duong === 'frappe.client.get_value') {
        /* Tra theo MA, doc lap voi danh sach goi y. `canh.supplier` la
           {ma: {supplier_name, disabled}}; khong co thi null nhu Frappe. */
        var ma = ts && ts.filters && ts.filters.name;
        var hs = (canh.supplier || {})[ma];
        if (canh.supplierHong) return Promise.reject(new Error('mat mang'));
        return Promise.resolve(hs ? { name: ma, supplier_name: hs.supplier_name, disabled: hs.disabled || 0 } : null);
      }
      return Promise.resolve({});
    },
    hasRole: function (v) { return (canh.vai || ['Accounts Manager']).indexOf(v) >= 0; },
    /* Man hinh ve lai bang mot ham ASYNC. Goi xong tra ve ngay mot loi hua
       con dang chay, nen doc DOM lien sau do la doc phai ban cu. Bai hoc
       vong bon cua PR #213: giu lai loi hua de kich ban CHO duoc. */
    go: function (fn) {
      daGo.push(fn);
      var ra = fn();
      if (ra && typeof ra.then === 'function') dangCho.push(ra);
      return ra;
    },
    busy: function () {}, toast: function () {}, baoTin: function () {},
    bcTaiVe: function () {}, vnSt: function (x) { return x || ''; },
  };
  that.globalThis = that;

  /* Ten toan cuc chua dat thi tra ve ham rong - NHUNG chi trong danh sach
     duoi day. Codex neu vong ba tren PR #207: mot cai bay nuot moi ten chua
     biet se lam ca kiem xanh oan khi go sai ten ham. Nen danh sach phai viet
     ra, va ten ngoai danh sach thi NEM LOI.

     Moi ten o day deu la ham that o tep khac, ma man dang kiem co goi toi
     nhung khong phai la thu dang kiem. Them ten moi vao day la mot quyet
     dinh co y thuc, khong phai chuyen tu dong. */
  var CHO_GIA = [
    'busy', 'toast', 'baoTin', 'bcTaiVe', 'vnSt', 'hoiChu', 'hoiCo', 'hoiNhap',
    'hopKhungDong', 'sheet', 'nutDong', 'kmChipNut', 'posHangNut', 'icon',
    'scrHoSoTTView', 'scrPayView', 'scrTraTruocTao',
    'ttReset', 'huChonTep', 'napTep',
    'quyenCo', 'ngayVn', 'nowVn', 'tepTaiVe', 'moTep', 'hienAnh',
    'nccTaoNhanh', 'hoiNhap', 'hopKhung', 'locHang', 'locTim',
  ];
  var daGia = {};
  var bay = new Proxy(that, {
    has: function () { return true; },
    get: function (t, k) {
      if (k in t) return t[k];
      if (typeof k === 'symbol') return undefined;
      /* Do san co cua JavaScript (Error, Symbol, Intl...) thi tra ve do
         that, khong tinh la ten chua dat. */
      if (k in globalThis) return globalThis[k];
      if (CHO_GIA.indexOf(k) < 0) {
        throw new ReferenceError(
          'Ten toan cuc "' + k + '" chua duoc dat va cung khong nam trong ' +
          'danh sach CHO_GIA. Go sai ten, hay quen nap ham that?');
      }
      daGia[k] = (daGia[k] || 0) + 1;
      return function () { return ''; };
    },
    set: function (t, k, v) { t[k] = v; return true; },
  });
  that._daGia = daGia;

  var nen = docTep('00-nen.js');
  var hop = docTep('07-hop-thoai.js');
  /* Nap ham THAT, khong bia lai. `hoiChon` va bo o tim cua no la thu Codex
     doi phai chay that chu khong duoc thay bang stub: co chay that thi moi
     biet go tim co loc dung khong, bam Thoi co tra ve null khong. */
  var ma = [
    layHam(nen, 'h'),
    layHam(nen, 'money'),
    layHam(nen, 'soTien'),
    layHam(nen, 'tienChuoi'),
    layHam(nen, 'tienGo'),
    /* v583: phep tim chung (vgbChuan, vgbKhop) cho moi o tim. */
    layHam(nen, 'vgbChuan'),
    layHam(nen, 'vgbKhop'),
    layHam(docTep('09-tinh-tien-quay.js'), 'posChipNut'),
    layHam(docTep('09-tinh-tien-quay.js'), 'locTim'),
    layHam(docTep('09-tinh-tien-quay.js'), 'locHang'),
    layHam(docTep('13-khuyen-mai.js'), 'kmHangChip'),
    layHam(docTep('11-khach-ca-hop-dong.js'), 'mvKhongDau'),
    /* Quyen tao nha cung cap la ham THAT, khong bia lai: bay nut ra ma bam
       vao bi tu choi quyen thi con te hon la khong co nut. */
    layHam(docTep('01-khung-app.js'), 'coQuyenMua'),
    /* #793: màn tải của 19-ho-so-tt.js hỏi vgbManNay THẬT của khung (lời đáp muộn không vẽ đè). */
    'var VGB_SO_VE = 0;',
    layHam(docTep('01-khung-app.js'), 'vgbManNay'),
    layDong(hop, 'var VGB_NGUONG_TIM'),
    layHam(hop, 'hopKhung'),
    layHam(hop, 'vgbCanOTim'),
    layHam(hop, 'vgbOTim'),
    layHam(hop, 'vgbNoiOTim'),
    layHam(hop, 'hoiChon'),
    /* Giu ben da chon va luot hoi may chu: phan dung chung moi (#217 P1).
       Nap NEU CO, de chay duoc tren ban cu chua co chung va nhin thay dung
       hanh vi cua ban cu (do vi the sai, khong phai do vi thieu ham). */
    hop.indexOf('var VGB_CHON') >= 0 ? layDong(hop, 'var VGB_CHON') : '',
    layNeuCo(hop, 'vgbGiuChon'),
    layNeuCo(hop, 'vgbBenDaChon'),
    layNeuCo(hop, 'vgbTraBenTheoMa'),
    layNeuCo(hop, 'vgbLuot'),
    layNeuCo(hop, 'vgbChonLaiGoLoi'),
    layHam(docTep('15-khuon-danh-sach.js'), 'tienTrinhPhieu'),
    layHam(docTep('15-khuon-danh-sach.js'), 'hsTienTrinh'),
    layHam(docTep('15-khuon-danh-sach.js'), 'ttnbTienTrinh'),
    docTep('19-ho-so-tt.js'),
  ].join('\n;\n');

  require('./loc_gon_that.js')(bay);
  require('./nap_quyen_vao_that.cjs')(bay);
  vm.runInNewContext(ma, bay, { filename: '19-ho-so-tt.js' });
  return { g: that, tai: tai, khung: khung, goiApi: goiApi, daGo: daGo,
    dangCho: dangCho };
}

/* Cho het phan ve lai dang treo va TRA VE so lan da cho. Tra ve so de kich
   ban khang dinh duoc rang minh that su co cho mot cai gi do, chu khong
   phai goi cho vui roi doc ket qua cu. */
async function choVeLai(m) {
  var dem = 0;
  for (var vong = 0; vong < 50 && m.dangCho.length; vong++) {
    var ds = m.dangCho.splice(0, m.dangCho.length);
    dem += ds.length;
    await Promise.all(ds);
    await new Promise(function (r) { setTimeout(r, 0); });
  }
  return dem;
}

/* Hop chon hien ra sau mot vai nhip vi `huChonTaiKhoan` con doi may chu tra
   danh muc. Cho toi khi thay nut Thoi, toi da 50 nhip. */
async function choHopChon(m) {
  for (var i = 0; i < 50; i++) {
    if (m.tai.querySelectorAll('[data-hcx]').length) return;
    await new Promise(function (r) { setTimeout(r, 0); });
  }
  throw new Error('Cho mai khong thay hop chon hien ra');
}

function soDongHien(m) {
  return m.tai.querySelectorAll('[data-hc]').filter(function (e) {
    return e.style.display !== 'none';
  }).length;
}

function chipTheo(m, thuocTinh, giaTri) {
  return m.tai.querySelectorAll('[' + thuocTinh + ']').filter(function (e) {
    return e.getAttribute(thuocTinh) === giaTri;
  })[0] || null;
}

var HAI_TK = {
  rows: [{ name: 'HS-1', ten_ncc: 'A', trang_thai: 'Da thanh toan', tong_tien: 100, ngay_thanh_toan: '2026-09-01', tk_chi: '6277 - VGB' }],
  nhan: {}, quyen: { lap: 1 },
  tk_chi_co: ['6277 - VGB', '1111 - VGB'],
};

async function chayHet() {
  await caAsync('476 ngoại lệ SePay chỉ hiện cho vai được máy chủ cấp', async function () {
    for (var duoc of [0,1]) {
      var m=dungMan();
      m.g.api=async function(){return {ho_so:{ma:'APP-THU',loai:'NCC',trang_thai:'Da duyet',
        nhan:'Đã duyệt',tong_tien:100,da_tam_ung:0,con_lai:100,
        ten_ncc:'Người thử',ngay:'2026-10-14'},quyen:{fin:true,ngoai_le_sepay:duoc},dong:[]};};
      await m.g.scrHoSoTTView('APP-THU');
      bang('nút theo quyền',m.khung.innerHTML.includes('data-hsv="datra_lydo"'),!!duoc);
    }
  });
  await caAsync('476 ghi nhận kèm lý do gửi lý do thật, trống và hủy không ghi', async function () {
    var m=dungMan(), calls=[];
    m.g.xacNhan=async()=>true;m.g.busy=()=>{};m.g.toast=()=>{};m.g.baoTin=()=>{};
    m.g.go=()=>{};
    m.g.api=async function(method,args){calls.push({method:method,args:args});return {};};
    for (var reason of [null,'   ','Sao kê về chậm, đã đính UNC']) {
      m.g.hoiNhap=async()=>reason;
      await m.g.hsHanh('datra_lydo',{ma:'APP-THU',tong_tien:100,con_lai:100,da_tam_ung:0});
    }
    bang('chỉ lần có lý do ghi',calls.length,1);
    bang('đúng cửa ghi',calls[0].method,'vagabond.ho_so_tt.danh_dau_da_tra');
    bang('không mất lý do',calls[0].args.ly_do_som,'Sao kê về chậm, đã đính UNC');
  });
  await caAsync('342 màn cấn đủ: không đòi UNC, không tạo lệnh chuyển thêm', async function () {
    var m=dungMan();
    m.g.api=async function(){return {ho_so:{ma:'APP-THU',loai:'Hoan ung HD',trang_thai:'Da duyet',
      nhan:'Đã duyệt',tong_tien:100,da_tam_ung:100,con_lai:0,vgb_can_ung:'JE-THU',tk_nhan:'BANK',
      ten_ncc:'Người thử',ngay:'2026-09-16'},quyen:{fin:true},dong:[]};};
    await m.g.scrHoSoTTView('APP-THU');
    dung('có nút quyết toán',m.khung.innerHTML.includes('Hoàn tất quyết toán'));
    dung('không đòi UNC mới',!m.khung.innerHTML.includes('Chưa có uỷ nhiệm chi'));
    dung('không tạo nội dung chi',!m.khung.innerHTML.includes('data-hsv="noidungck"'));
    dung('không đòi sao kê chi',!m.khung.innerHTML.includes('data-hsv="khoptay"'));
    dung('còn đường sửa cấn',m.khung.innerHTML.includes('Bỏ cấn tạm ứng'));
  });

  await caAsync('342 cấp quỹ: nút thật gửi đúng BT,111 và NQ tùy chọn; hủy không ghi', async function () {
    for (var huy of [false,true]) {
      var calls=[], messages=[], picks=['BANK','111','-'];
      var g={money:String, hsNgayVn:String, hoiNhap:async()=> '100', go:fn=>fn(),
        scrKhopSepay:async o=>{await o.chon('[{"name":"BT","phan_bo":100}]');},
        hoiChon:async function(){return huy?null:picks.shift();},
        xacNhan:async function(){return true;}, baoTin:async function(s){messages.push(s);},
        api:async function(m,p){calls.push([m,p]);
          if(m.endsWith('ds_tk_hoan_ung')) return {tk:[{ma:'BANK',nhan:'Quỹ thử'}]};
          if(m.endsWith('ung_vien_cap')) return {giao_dich:[{name:'BT',deposit:100,date:'2026-09-16',description:'Thử',reference_number:'FT'}],tai_khoan_nguon:[{name:'111'}],nop_quy:[]};
          return {name:'JE'};
        }};
      vm.createContext(g);vm.runInContext(layHam(docTep('19-ho-so-tt.js'),'hsCapQuyTienMat'),g);
      await g.hsCapQuyTienMat();
      var writes=calls.filter(function(x){return x[0].endsWith('ghi_nhan_cap');});
      bang('ghi đúng số lần',writes.length,huy?0:1);
      if(!huy) {
        bang('bộ đúng BT',writes[0][1].giao_dich,'[{"name":"BT","phan_bo":100}]');
        bang('tổng100',writes[0][1].so_tien,100);bang('nguồn111',writes[0][1].tai_khoan_nguon,'111');
        bang('NQ tùy chọn',writes[0][1].nop_quy,'');dung('mã retry',!!writes[0][1].ma_lan);
      }
    }
  });

  await caAsync('476 cấp quỹ: không biến số lẻ hoặc chữ thành số tiền khác', async function () {
    for (var input of ['', '0', '-1', '1.5', '1,5', '1e3', 'NaN', '12abc', '9007199254740992', '100.000', '100000']) {
      var picks=['BANK','111','-'], opened=[],messages=[];
      var g={money:String, hsNgayVn:String, hoiNhap:async()=>input, go:fn=>fn(),
        hoiChon:async()=>picks.shift(), baoTin:async s=>messages.push(s),scrKhopSepay:async o=>opened.push(o),
        api:async m=>m.endsWith('ds_tk_hoan_ung')?{tk:[{ma:'BANK'}]}:{tai_khoan_nguon:[{name:'111'}],nop_quy:[]}};
      vm.createContext(g);vm.runInContext(layHam(docTep('19-ho-so-tt.js'),'hsCapQuyTienMat'),g);
      await g.hsCapQuyTienMat();
      var good=input==='100.000'||input==='100000';
      bang('chỉ mở chọn khi tiền hợp lệ '+input,opened.length,good?1:0);
      if(good)bang('đúng tiền nguyên',opened[0].tham_so_doc.so_tien,100000);
      else dung('có lý do nhập lại',messages.length>0);
    }
  });

  await caAsync('342 cấn quỹ: hủy xác nhận không ghi, lỗi API không báo hoàn tất', async function () {
    for (var huy of [false,true]) {
      var calls=[],messages=[],moved=0;
      var g={money:String, hoiNhap:async function(){return '100';}, xacNhan:async function(){return !huy;},
        baoTin:async function(s){messages.push(s);},go:function(){moved++;},
        api:async function(m,p){calls.push(m);if(m.endsWith('danh_sach'))return {con_lai:100};throw new Error('Nguồn đã được dùng');}};
      vm.createContext(g);vm.runInContext(layHam(docTep('00-nen.js'),'soTien'),g);vm.runInContext(layHam(docTep('19-ho-so-tt.js'),'hsHanh'),g);
      await g.hsHanh('canung',{ma:'APP',tk_nhan:'BANK',tong_tien:100});
      bang('không điều hướng thành công',moved,0);
      bang('chỉ gọi ghi khi xác nhận',calls.filter(function(x){return x.endsWith('.can');}).length,huy?0:1);
      if(!huy) dung('giữ lỗi cụ thể',messages[0].includes('Nguồn đã được dùng'));
    }
  });

  await caAsync('342 cấn quỹ không biến tiền âm thành tiền dương', async function () {
    var writes=0, confirmed=0, messages=[];
    var g={money:String,hoiNhap:async function(){return '-100.000';},
      xacNhan:async function(){confirmed++;return true;},baoTin:async function(s){messages.push(s);},
      api:async function(m){if(m.endsWith('danh_sach'))return {con_lai:200000};writes++;}};
    vm.createContext(g);vm.runInContext(layHam(docTep('00-nen.js'),'soTien'),g);
    vm.runInContext(layHam(docTep('19-ho-so-tt.js'),'hsHanh'),g);
    await g.hsHanh('canung',{ma:'APP',tk_nhan:'BANK',tong_tien:200000});
    bang('không ghi',writes,0);bang('không hỏi duyệt tiền sai',confirmed,0);
    dung('báo số tiền không hợp lệ',messages[0].includes('lớn hơn 0'));
  });

  await caAsync('502 nối phiếu: truyền ngữ cảnh, hiện lý do và không tự chọn', async function () {
    var m = dungMan({});
    var params, muc, chon = 0;
    m.g.huDong = [{so_tien:1400000,noi_dung:'TTNB260900001',ma_giao_dich:'FT1'}];
    m.g.api = async function (duong, ts) {
      params = ts;
      return {ds:[{ma:'TTNB-26-09-00001',ten:'Khoản chi',so_tien:1400000,
        goi_y:'Cùng giao dịch',ngay:'2026-09-16',trang_thai:'Da chi'}]};
    };
    m.g.sheet = function (ten, rows) { muc = rows; };
    m.g.huXemVaNoiPhieu = function () { chon++; };
    await m.g.huNoiPhieuNoiBo(0);
    bang('gửi số tiền', params.so_tien, 1400000);
    bang('gửi mã giao dịch', params.ma_giao_dich, 'FT1');
    bang('gửi nội dung', params.noi_dung, 'TTNB260900001');
    dung('lý do nhìn thấy', muc[0].phu.indexOf('Cùng giao dịch') === 0);
    bang('người dùng chưa chọn', chon, 0);
  });

  await caAsync('Tiến trình APP không suy chữ ký FIN từ trạng thái đã duyệt', async function () {
    var row = {name:'APP1',ma:'APP1',trang_thai:'Da duyet',gd_boi:'GD',ten_ncc:'Người thử',ngay:'2026-09-16',tong_tien:100};
    var m = dungMan({danhSach:{rows:[row],quyen:{},nhan:{}}});
    await m.g.scrHoSoTT();
    dung('danh sách thật gọi renderer',m.khung.innerHTML.includes('Kế toán: chưa xác nhận'));
    var html = m.g.hsTienTrinh(row);
    dung('FIN chưa xác nhận', html.includes('Kế toán: chưa xác nhận'));
    dung('GD đã xong', html.includes('Giám đốc: đã xong'));
    dung('chờ thanh toán', html.includes('Thanh toán: đang chờ'));
    bang('hủy không có tiến trình hoàn tất', m.g.hsTienTrinh({name:'APP1',trang_thai:'Huy'}), '');
    html=m.g.hsTienTrinh({name:'APP1',trang_thai:'Da thanh toan',canh_bao_doi_chieu:'Kiểm lại'});
    dung('cảnh báo không tô xanh thanh toán',html.includes('Thanh toán: chưa xác nhận'));
    html=m.g.ttnbTienTrinh({trang_thai:'Hoan tat'});
    dung('không nhận là tiền ra', !html.includes('Thanh toán') && html.includes('Kế toán xử lý: đã xong'));
  });

  await caAsync('#498: ba cửa công thức trên máy, bếp phó soạn được nhưng không thấy nút Ghi sổ', async function () {
    var HO = {
      'bếp trưởng': ['Manufacturing Manager'],
      'bếp phó': ['Bếp phó', 'Manufacturing User'],
      'quầy bar': ['Quầy Bar'],
      'thợ bếp': ['Manufacturing User'],
      'người ngoài': ['Stock User']
    };
    var MONG = {
      'bếp trưởng': [true, true, true],
      'bếp phó': [true, true, false],
      'quầy bar': [true, true, false],
      'thợ bếp': [true, false, false],
      'người ngoài': [false, false, false]
    };
    var src = docTep('26-cong-thuc.js');
    for (var ten in HO) {
      var vai = HO[ten];
      var g = {hasRole: function (v) { return vai.indexOf(v) >= 0; }};
      vm.createContext(g); require('./loc_gon_that.js')(g);
      vm.runInContext(layHam(src, 'ctGhiSoDuoc') + '\n' + layHam(src, 'ctSoanDuoc') + '\n' + layHam(src, 'ctXemDuoc'), g);
      bang(ten + ' xem', g.ctXemDuoc(), MONG[ten][0]);
      bang(ten + ' soạn', g.ctSoanDuoc(), MONG[ten][1]);
      bang(ten + ' ghi sổ', g.ctGhiSoDuoc(), MONG[ten][2]);
    }
  });
  await caAsync('327: ba cửa UI phân biệt mapping, lệch tiền và trùng giao dịch', async function () {
    var ht = docTep('11-khach-ca-hop-dong.js'), tt = docTep('16-mua-hang.js');
    var callbacks = [
      layHam(ht.slice(ht.indexOf('if (s) s.onclick = async function ()', ht.indexOf('function htDsVe('))).replace('async function ()', 'async function test327()'), 'test327'),
      layHam(tt.slice(tt.indexOf('if (nSoat) nSoat.onclick = async function ()')).replace('async function ()', 'async function test327()'), 'test327'),
      layHam(ht, 'htKhopSepayTuDong').replace('htKhopSepayTuDong', 'test327')
    ];
    for (var i=0; i<callbacks.length; i++) {
      for (var mapping of [true, false]) {
        var messages=[];
        var row = mapping ? {ho_so:'HT-1',phieu:'TTNB-1',vi_sao:'Tài khoản chưa nối SePay'} : {tien_chuyen:90,tien_phieu:100};
        var g={api:async function(){return {xem_xet:[row]};},busy:function(){},money:String,
          baoTin:function(text,title){messages.push((title||'')+' '+text);},
          go:function(){},chay:function(){},scrHoanTien:function(){}};
        vm.createContext(g); require('./loc_gon_that.js')(g); vm.runInContext(callbacks[i],g);
        await g.test327({name:'HT-1'});
        bang('đúng một thông báo',messages.length,1);
        dung('nói đúng loại vấn đề',mapping ? messages[0].includes(row.vi_sao) : /số tiền lệch/i.test(messages[0]));
        if(mapping) dung('không báo nhầm lệch tiền',!/số tiền lệch/i.test(messages[0]));
      }
    }
  });

  await caAsync('328: ba màn gọi cùng API, đổi ngân hàng/ngày/thứ tự và trang trên server', async function () {
    for (var loai of ['ttnb','hoan_tien','app']) {
      var tai=dg.taiLieuGia(), khung=new dg.ElementGia('div'), calls=[], writes=[], messages=[], timers=[], confirms=0;
      tai.body.children.push(khung);khung.parentNode=tai.body;
      var g={document:tai,h:String,money:String,hsNgayVn:String,setTimeout:function(f){timers.push(f);return timers.length;},clearTimeout:function(){},
        frame:function(_,html){khung.innerHTML=html;return khung;},
        api:async function(url,args){calls.push([url,args]);return {so_tien:100,tong:61,con_nua:1,tai_khoan_sepay:[{ma:'CN',nhan:'MB · 0615'}],rows:[{name:'CHAN',date:'2026-09-15',tien:100,dung_duoc:0,vi_sao_khong:'Nguồn cá nhân'}, {name:'OK',date:'2026-09-16',tien:100,dung_duoc:1}]};},
        baoTin:function(t){messages.push(t);}, ttnbKhopTay:function(d,gd){writes.push(gd);},htKhopTay:function(d,gd){writes.push(gd);},
        confirmSheet:async function(){confirms++;return false;}};
      vm.createContext(g); require('./loc_gon_that.js')(g);
      vm.runInContext(layHam(docTep('23-khop-sepay.js'),'scrKhopSepay'),g);
      if(loai==='ttnb') {vm.runInContext(layHam(docTep('16-mua-hang.js'),'ttnbFormGdRa'),g);await g.ttnbFormGdRa({name:'P'});}
      if(loai==='hoan_tien') {vm.runInContext(layHam(docTep('11-khach-ca-hop-dong.js'),'htFormGdRa'),g);await g.htFormGdRa({name:'P'});}
      if(loai==='app') {vm.runInContext("var tgdHoSo='',tgdSoTien=0,tgdTim='',tgdNgay=120,tgdChuaGom=0;"+layHam(docTep('21-ke-toan-khac.js'),'scrTimGiaoDich'),g);await g.scrTimGiaoDich('P',100);}
      bang('API chung',calls[0][0],'vagabond.doi_soat_sepay.ung_vien');bang('đúng adapter',calls[0][1].loai,loai);
      await khung.querySelector('[data-gd="CHAN"]').onclick();bang('chặn không ghi',writes.length,0);bang('lý do',messages[0],'Nguồn cá nhân');
      await khung.querySelector('[data-sepaytk="CN"]').onclick();
      bang('ngân hàng tới server',calls.at(-1)[1].tai_khoan,'CN');
      await khung.querySelector('[data-ksngay="365"]').onclick();
      bang('khoảng ngày tới server',Number(calls.at(-1)[1].so_ngay),365);
      await khung.querySelector('[data-ksngay="1200"]').onclick();
      bang('giữ khoảng cũ APP',Number(calls.at(-1)[1].so_ngay),1200);
      await khung.querySelector('[data-ksxep="moi_nhat"]').onclick();
      bang('thứ tự tới server',calls.at(-1)[1].thu_tu,'moi_nhat');
      await tai.getElementById('ksTiep').onclick();bang('trang tiếp',calls.at(-1)[1].bat_dau,60);
      await khung.querySelector('[data-sepaytk=""]').onclick();bang('đổi lọc về trang đầu',calls.at(-1)[1].bat_dau,0);
      var oTim=tai.getElementById('ksTim');oTim.value='noi dung moi';oTim.oninput();
      await khung.querySelector('[data-gd="OK"]').onclick();bang('đang gõ không chọn dòng cũ',writes.length,0);bang('APP không mở xác nhận dòng cũ',confirms,0);
      await timers.at(-1)();await Promise.resolve();await Promise.resolve();
      bang('không cần blur đã tìm',calls.at(-1)[1].tu_khoa,'noi dung moi');

    }
  });
  await caAsync('327: bấm theo thuộc tính thực của dòng chặn và dòng được khớp', async function () {
    for (var spec of [['16-mua-hang.js','ttnbFormGdRa','.ttnbgd','ttnbKhopTay'],['11-khach-ca-hop-dong.js','htFormGdRa','.htgdra','htKhopTay']]) {
      var html='', writes=[], message='', nodes=[];
      var g={document:{getElementById:function(){return null;}},hsNgayVn:String,h:String,money:String,baoTin:function (v) {message=v;},api:async function () {return {tai_khoan_sepay:[{ma:'CT',nhan:'MB'}],rows:[{name:'CHAN',tien:100,withdrawal:100,dung_duoc:0,vi_sao_khong:'Chưa nối',lech:0},{name:'DUOC',tien:90,withdrawal:90,dung_duoc:1,vi_sao_khong:'',lech:10}]};},frame:function (_,v) {
        html=v;nodes=[];
        for (var match of v.matchAll(/<div class="ksDong [^"]*" data-gd="([^"]*)" data-chan="([^"]*)" data-tien="([^"]*)"/g)) {
          var attrs={'data-chan':match[2],'data-gd':match[1],'data-tien':match[3]};
          nodes.push({getAttribute:(function (a) {return function (k) {return a[k];};})(attrs)});
        }
        return {querySelectorAll:function (q) {return q==='.ksDong'?nodes:[];}};
      }};
      g[spec[3]]=function (d,gd,tien) {writes.push([gd,tien]);};
      vm.createContext(g); require('./loc_gon_that.js')(g);vm.runInContext(layHam(docTep('23-khop-sepay.js'),'scrKhopSepay'),g);vm.runInContext(layHam(docTep(spec[0]),spec[1]),g);
      await g[spec[1]]({name:'P',tien:100,so_tien:100});
      bang('hai dòng từ HTML thật',nodes.length,2);
      nodes[0].onclick();bang('dòng chặn không ghi',writes.length,0);bang('nói lý do',message,'Chưa nối');
      nodes[1].onclick();bang('đúng một lần ghi',writes.length,1);bang('đúng mã',writes[0][0],'DUOC');bang('đúng tiền',writes[0][1],90);
    }
  });
  await caAsync('Hoàn tiền327: mapping rỗng báo cấu hình, không báo thiếu sao kê', async function () {
    var output = '';
    var g = {document:{getElementById:function(){return null;}},hsNgayVn:String,h:String, money:String, api:async function () {return {rows:[], tai_khoan_sepay:[]};}, frame:function (_, html) {output=html;return {querySelectorAll:function () {return [];}};}};
    vm.createContext(g); require('./loc_gon_that.js')(g);vm.runInContext(layHam(docTep('23-khop-sepay.js'),'scrKhopSepay'),g);
    vm.runInContext(layHam(docTep('11-khach-ca-hop-dong.js'), 'htFormGdRa'), g);
    await g.htFormGdRa({name:'HT-TEST',so_tien:100});
    dung('chỉ đúng cấu hình', output.includes('Chưa có tài khoản SePay đang hoạt động') && output.includes('Cài đặt SePay'));
    dung('không đổ lỗi sao kê', !output.includes('nào còn trống'));
  });
  await caAsync('SePay325: 0/1/60 dòng, bỏ danh sách chưa nối, giữ nhãn ngắn', async function () {
    for (var count of [-1, 0, 1, 60]) {
      var output = '';
      var g = {document:{getElementById:function(){return null;}},hsNgayVn:String,h: String, money: String, api: async function () { return {
        tai_khoan_sepay: count < 0 ? [] : [{ma:'CT', nhan:'MB · 0615', ten_day_du:'MB - Ngân hàng đầy đủ'}],
        chua_noi_sepay: ['KHONG_DUOC_HIEN'],
        rows: Array.from({length:count}, function (_, i) {return {name:'GD'+i, tien:100, lech:0, nhan_ngan_hang:'MB · 0615'};})
      };}, frame: function (title, html) {output=html; return {querySelectorAll: function () {return [];}};}};
      vm.createContext(g); require('./loc_gon_that.js')(g);vm.runInContext(layHam(docTep('23-khop-sepay.js'),'scrKhopSepay'),g);
      vm.runInContext(layHam(docTep('16-mua-hang.js'), 'ttnbFormGdRa'), g);
      await g.ttnbFormGdRa({name:'TTNB-TEST', tien:100});
      dung('không hiện tài khoản chưa nối', !output.includes('KHONG_DUOC_HIEN'));
      if (count < 0) {
        dung('lý do không mapping', output.includes('Chưa có tài khoản SePay đang hoạt động') && output.includes('Cài đặt SePay'));
        dung('không đổ lỗi sao kê', !output.includes('nào còn trống'));
        continue;
      }
      dung('giữ tên đầy đủ trong title', output.includes('title="MB - Ngân hàng đầy đủ"'));
      bang('đủ số dòng ứng viên', (output.match(/class="ksDong ttnbgd"/g)||[]).length, count);
      if (!count) dung('có lời báo rỗng', output.includes('Không có giao dịch khớp bộ lọc'));
      else dung('chip trước sao kê', output.indexOf('data-sepaytk') < output.indexOf('class="ksDong ttnbgd"'));
    }
  });
  await caAsync('#332: app đổi mã dùng cùng API, hủy và lỗi không báo đã sửa', async function () {
    for (var cach of ['xong','huy','loi']) {
      var hop=[], ghi=[], bao=0, tai=0, loi=0;
      var g={money:String, kl:String, busy:function(){}, toast:function(){bao++;}, go:function(){tai++;}, baoTin:function(){loi++;},
        confirmSheet:async function(){return cach !== 'huy';},
        sheet:function(t,ds,cur,fn){hop.push({ds:ds,fn:fn});},
        api:async function(m,a){
          if(m.endsWith('lua_chon'))return {co_nguon:true,modified:'M',dong:[{name:'ROW',idx:3}],nguon:[{vi_tri:0,ten:'Nguồn',sl:3,gia:331818,dvt:'Chai'}]};
          if(m.endsWith('don_vi_cua_mon'))return {kho:'ML',dvt:[{ten:'Chai 700 ml',he_so:700}]};
          ghi.push({m:m,a:a}); if(cach==='loi')throw Error('save lỗi');return {};
        }};
      vm.createContext(g); require('./loc_gon_that.js')(g);
      vm.runInContext(layHam(docTep('18-doi-chieu-may-in.js'),'dcmDoiMaTheoNguon')+'\n'+layHam(docTep('18-doi-chieu-may-in.js'),'dcmGanXong'),g);
      await g.dcmGanXong('PI',3,'MOI',true);
      await hop[0].fn(hop[0].ds[0]);
      await hop[1].fn(hop[1].ds.find(function(d){return d.value==='Chai 700 ml';}));
      bang('hủy không ghi',ghi.length,cach==='huy'?0:1);
      if(ghi.length){bang('cùng cửa Desk',ghi[0].m,'vagabond.sua_ma_hoa_don.sua');bang('dòng thật',ghi[0].a.dong,'ROW');bang('nguồn0 không bị bỏ',ghi[0].a.vi_tri,'0');}
      bang('không báo xong giả',bao,cach==='xong'?1:0);
      bang('lỗi nói rõ',loi,cach==='loi'?1:0);
      bang('chỉ reload khi xong',tai,cach==='xong'?1:0);
    }
  });
  await caAsync('#332: Desk sửa mã gọi API với dòng nguồn, lỗi không báo thành công', async function () {
    for (var loi of [false, true]) {
      var goi=[], hop, mo=0, tai=0, bao=0;
      var g={format_currency:String, setTimeout:setTimeout, frappe:{utils:{escape_html:function(s){return String(s).replace(/</g,'&lt;');}},
        ui:{form:{on:function(){}}, Dialog:function(c){hop=c;this.show=function(){};this.hide=function(){mo++;};
          this.disable_primary_action=function(){goi.push('tat');};this.enable_primary_action=function(){goi.push('bat');};}},
        msgprint:function(){}, show_alert:function(){bao++;}, call:async function(c){
          if(c.method.endsWith('lua_chon')) return {message:{co_nguon:true,modified:'M',dong:[{name:'R',nhan:'<Hàng>'}],nguon:[{vi_tri:0,ten:'<Nguồn>',sl:3,gia:331818,dvt:'Chai'}]}};
          goi.push(c.args); if(loi) throw Error('API lỗi'); return {message:{name:'PI'}};
        }}};
      vm.createContext(g); require('./loc_gon_that.js')(g);
      vm.runInContext(fs.readFileSync(path.join(GOC,'vagabond/public/js/purchase_invoice.js'),'utf8'),g);
      await g.vgbSuaMaTheoNguon({doc:{name:'PI'},is_dirty:function(){return false;},reload_doc:async function(){tai++;}});
      dung('escape tên nguồn',hop.fields[2].options[0].label.includes('&lt;Nguồn>'));
      try {await hop.primary_action({dong:'R',vi_tri:'0',item_code:'MOI',uom:'Chai 700 ml'});} catch(e){if(!loi)throw e;}
      bang('đúng version',goi[1].modified,'M');
      bang('đúng dòng nguồn',goi[1].vi_tri,'0');
      bang('mở lại nút cả khi lỗi',goi[2],'bat');
      bang('chỉ tải lại khi thành công',tai,loi?0:1);
      bang('không báo thành công giả',bao,loi?0:1);
      bang('lỗi giữ hộp sửa',mo,loi?0:1);
    }
  });
  await caAsync('PNK: phân biệt tiền gốc và phần còn, hướng dẫn không bù kho', async function () {
    var g = {money: String, h: function (v) { return String(v).replace(/</g, '&lt;'); }};
    vm.createContext(g); require('./loc_gon_that.js')(g);
    vm.runInContext(layHam(docTep('18-doi-chieu-may-in.js'), 'dcmCanCuConLai'), g);
    var html = g.dcmCanCuConLai({hd_da_dung:['HD-TEST'], tien_pnk_goc:100, tien_pnk:60});
    dung('giữ hai số riêng', html.includes('100 đ') && html.includes('60 đ'));
    dung('không nhận toàn bộ số dư là nối được', html.includes('Tiền hàng còn lại trên các phiếu') && !html.includes('Phần còn được nối'));
    dung('nêu rõ giới hạn món và đơn vị', html.includes('món không thuộc hoá đơn hoặc khác đơn vị'));
    dung('chỉ đúng chứng từ cần kiểm', html.includes('HD-TEST') && html.includes('kế toán'));
    dung('không gợi ý bù kho', html.includes('Không nhập thêm kho'));
    bang('đã khớp không cảnh báo', g.dcmCanCuConLai({khop:1, hd_da_dung:['HD'], tien_pnk:60, tien_pnk_goc:100}), '');
    bang('không cảnh báo khi chưa ai dùng', g.dcmCanCuConLai({hd_da_dung:[]}), '');
    dung('escape tên chứng từ', !g.dcmCanCuConLai({hd_da_dung:['<img>'], tien_pnk_goc:100, tien_pnk:60}).includes('<img>'));
  });
  await caAsync('PR263. chip viec can lam dem dung, loc giao va bo loc duoc khi rong', async function () {
    var canh = { danhSach: { rows: [
      {name:'APP-A', trang_thai:'Da thanh toan', tong_tien:100, chip_nghiep_vu:['da_chi','cho_hoa_don']},
      {name:'APP-B', trang_thai:'Da duyet', tong_tien:200, chip_nghiep_vu:['thieu_unc','cho_hoa_don']},
      {name:'APP-C', trang_thai:'Da duyet', tong_tien:300, chip_nghiep_vu:['thieu_unc']}
    ], nhan:{}, quyen:{}, trang_thai_co:['Da thanh toan','Da duyet'],
    nhan_chip:{cho_hoa_don:'Chờ hóa đơn đến sau',thieu_unc:'Chưa có UNC',da_chi:'Đã chi theo hồ sơ'} } };
    var m = dungMan(canh);
    await m.g.scrHoSoTT();
    dung('đếm 2 hồ sơ chờ', chipTheo(m,'data-hsviec','cho_hoa_don').textContent.includes('(2)'));
    chipTheo(m,'data-hsviec','cho_hoa_don').click();
    await m.g.scrHoSoTT();
    bang('hai dòng đúng nhóm', m.tai.querySelectorAll('[data-hs]').length, 2);
    m.g.hsTT='Da thanh toan';
    await m.g.scrHoSoTT();
    bang('giao hai bộ lọc', m.tai.querySelectorAll('[data-hs]').length, 1);
    m.g.hsViec='thieu_unc';
    await m.g.scrHoSoTT();
    bang('không lấy sai hồ sơ', m.tai.querySelectorAll('[data-hs]').length, 0);
    dung('chip chọn 0 vẫn hiện', !!chipTheo(m,'data-hsviec','thieu_unc'));
    chipTheo(m,'data-hsviec','').click();
    await m.g.scrHoSoTT();
    bang('bỏ lọc lấy lại dòng', m.tai.querySelectorAll('[data-hs]').length, 1);
    dung('nhắc không đánh đồng cấn nợ', m.khung.innerHTML.includes('chưa xác nhận đã cấn nợ'));
  });
  await caAsync('A. dang loc tai khoan khong con trong ky: con chip bo loc va co loi giai thich', async function () {
    var m = dungMan({ danhSach: { rows: [], nhan: {}, quyen: {}, tk_chi_co: ['1111 - VGB'] } });
    m.g.hsTkChi = '6277 - VGB';
    await m.g.scrHoSoTT();
    var chipBo = chipTheo(m, 'data-hstkc', '');
    dung('van con chip "Moi tai khoan chi" de bam bo loc', !!chipBo);
    dung('chip cua tai khoan dang chon van co mat', !!chipTheo(m, 'data-hstkc', '6277 - VGB'));
    dung('co cau giai thich vi sao rong', m.khung.innerHTML.indexOf('Mọi tài khoản chi</b> để bỏ lọc') > 0);
    chipBo.click();
    bang('bam vao la bo loc that', m.g.hsTkChi, '');
  });

  await caAsync('A2. tai khoan dang chon CO trong ky thi khong bay cau giai thich thua', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    m.g.hsTkChi = '6277 - VGB';
    await m.g.scrHoSoTT();
    dung('khong co cau giai thich', m.khung.innerHTML.indexOf('Mọi tài khoản chi</b> để bỏ lọc') < 0);
  });

  await caAsync('B. dang ap A, go B roi bam chip: giu B trong o, may chu van dung A', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    m.g.hsTim = 'alpha'; m.g.hsTimGo = 'alpha';
    await m.g.scrHoSoTT();
    var o = m.tai.getElementById('hsTimO');
    bang('o tim tra lai chu dang ap', o.value, 'alpha');
    o.value = 'beta';
    o.dispatchEvent(dg.suKien('input', {}, o));
    bang('go toi dau ghi lai toi do', m.g.hsTimGo, 'beta');
    bang('chua bam Enter thi chu dang AP van la cai cu', m.g.hsTim, 'alpha');
    m.goiApi.length = 0;
    chipTheo(m, 'data-hsng', '30').click();
    await new Promise(function (r) { setTimeout(r, 0); });
    var goi = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.danh_sach_apptt'; });
    dung('bam chip co goi lai may chu', goi.length > 0);
    bang('may chu van nhan tu khoa CU', goi[goi.length - 1].ts.tu_khoa, 'alpha');
    bang('o tim khong mat chu vua go', m.tai.getElementById('hsTimO').value, 'beta');
  });

  await caAsync('B2. bam Enter thi moi ap, va may chu nhan chu moi', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    m.g.hsTim = 'alpha'; m.g.hsTimGo = 'alpha';
    await m.g.scrHoSoTT();
    var o = m.tai.getElementById('hsTimO');
    o.value = 'beta';
    o.dispatchEvent(dg.suKien('input', {}, o));
    m.goiApi.length = 0;
    o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
    await new Promise(function (r) { setTimeout(r, 0); });
    bang('chu da ap doi sang chu moi', m.g.hsTim, 'beta');
    var goi = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.danh_sach_apptt'; });
    bang('may chu nhan chu moi', goi[goi.length - 1].ts.tu_khoa, 'beta');
  });

  await caAsync('B3. xuat Excel gui dung chu DA AP, khong phai chu dang go', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    m.g.hsTim = 'alpha'; m.g.hsTimGo = 'alpha'; m.g.hsTkChi = '6277 - VGB'; m.g.hsCpThue = 'Hop le';
    await m.g.scrHoSoTT();
    var o = m.tai.getElementById('hsTimO');
    o.value = 'beta';
    o.dispatchEvent(dg.suKien('input', {}, o));
    m.goiApi.length = 0;
    m.g.hsViec = 'cho_hoa_don';
    await m.tai.getElementById('hsXuat').onclick();
    var goi = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.xuat_excel_apptt' })[0];
    dung('co goi xuat Excel', !!goi);
    bang('gui tu khoa da ap', goi.ts.tu_khoa, 'alpha');
    bang('gui ca o loc tai khoan', goi.ts.tk_chi, '6277 - VGB');
    bang('gui ca o loc chi phi thue', goi.ts.loai_cp_thue, 'Hop le');
    bang('gui chip nghiep vu', goi.ts.chip, 'cho_hoa_don');
  });

  await caAsync('C. go va xoa thi dong nhac doi NGAY, khong goi may chu, khong ve lai man', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    m.g.hsTim = 'alpha'; m.g.hsTimGo = 'alpha';
    await m.g.scrHoSoTT();
    var o = m.tai.getElementById('hsTimO');
    var nhac = m.tai.getElementById('hsTimNhac');
    dung('luc ve man dong nhac noi dang loc theo chu nao', nhac.innerHTML.indexOf('Đang lọc theo') === 0);
    m.goiApi.length = 0;
    var soLanGo = m.daGo.length;

    o.value = 'alphab';
    o.dispatchEvent(dg.suKien('input', {}, o));
    dung('go them mot chu la dong nhac doi ngay',
      m.tai.getElementById('hsTimNhac').innerHTML.indexOf('Đã gõ nhưng chưa tìm') === 0);

    o.value = '';
    o.dispatchEvent(dg.suKien('input', {}, o));
    dung('xoa het chu thi nhac bam Enter de bo loc',
      m.tai.getElementById('hsTimNhac').innerHTML.indexOf('Bấm <b>Enter</b> để bỏ lọc') > 0);

    o.value = 'alpha';
    o.dispatchEvent(dg.suKien('input', {}, o));
    dung('go lai dung chu dang ap thi ve lai trang thai dang loc',
      m.tai.getElementById('hsTimNhac').innerHTML.indexOf('Đang lọc theo') === 0);

    bang('suot ca doan go khong goi may chu lan nao', m.goiApi.length, 0);
    bang('va khong ve lai ca man', m.daGo.length, soLanGo);
    dung('o nhap van la dung cai cu, tuc la con nguyen cho con tro',
      m.tai.getElementById('hsTimO') === o);
  });

  await caAsync('C2. chu nguoi ta go duoc loc the truoc khi dap vao dong nhac', async function () {
    var m = dungMan({ danhSach: HAI_TK });
    await m.g.scrHoSoTT();
    var o = m.tai.getElementById('hsTimO');
    o.value = '<img src=x>';
    o.dispatchEvent(dg.suKien('input', {}, o));
    var html = m.tai.getElementById('hsTimNhac').innerHTML;
    dung('the bi loc thanh chu', html.indexOf('&lt;img') > 0);
    dung('khong con the that trong dong nhac', html.indexOf('<img') < 0);
  });

  await caAsync('D. o chon tai khoan No: dung HOP CHON THAT, go tim loc dung, bam Thoi tra ve null', async function () {
    var tk = [];
    for (var i = 0; i < 158; i++) tk.push({ ma: '6' + (100 + i) + ' - VGB', ten: 'Tai khoan ' + i, loai: 'Expense' });
    tk[7] = { ma: '6277 - VGB', ten: 'Chi phí dịch vụ mua ngoài', loai: 'Expense' };
    var m = dungMan({ tk: tk });
    var hua = m.g.huChonTaiKhoan('Tài khoản Nợ', '');
    await choHopChon(m);

    var goi = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.ds_tai_khoan' })[0];
    dung('co hoi may chu danh muc tai khoan', !!goi);
    bang('xin LAY HET chu khong cat', goi.ts.gioi_han, 0);
    bang('bay du ca danh muc thanh dong bam duoc', m.tai.querySelectorAll('[data-hc]').length, 158);

    var oTim = m.tai.getElementById('hcTim');
    dung('danh sach dai thi co o tim', !!oTim);
    oTim.value = '6277';
    oTim.dispatchEvent(dg.suKien('input', {}, oTim));
    bang('go so hieu thi loc con dung mot dong', soDongHien(m), 1);

    // Bo loc di qua mvKhongDau CA HAI PHIA, nen phai thu ca hai chieu: go co
    // dau (loc phia nguoi go) va go khong dau (loc phia danh muc).
    oTim.value = 'dịch vụ';
    oTim.dispatchEvent(dg.suKien('input', {}, oTim));
    bang('go co dau van tim ra', soDongHien(m), 1);
    oTim.value = 'dich vu';
    oTim.dispatchEvent(dg.suKien('input', {}, oTim));
    bang('go khong dau cung tim ra', soDongHien(m), 1);

    oTim.value = 'khong co gi khop';
    oTim.dispatchEvent(dg.suKien('input', {}, oTim));
    bang('go bay ba thi khong con dong nao', soDongHien(m), 0);
    dung('va co cau bao khong khop',
      m.tai.getElementById('hcTimTrong').style.display !== 'none');

    m.tai.querySelectorAll('[data-hcx]')[0].click();
    var kq = await hua;
    bang('bam Thoi thi tra ve null', kq, null);
    bang('bam Thoi xong thi hop dong lai', m.tai.querySelectorAll('[data-hc]').length, 0);
  });

  await caAsync('D2. bam mot dong trong hop chon that thi tra ve dung ma tai khoan', async function () {
    var tk = [];
    for (var i = 0; i < 20; i++) tk.push({ ma: '6' + (100 + i) + ' - VGB', ten: 'Tai khoan ' + i, loai: 'Expense' });
    var m = dungMan({ tk: tk });
    var hua = m.g.huChonTaiKhoan('Tài khoản Nợ', '');
    await choHopChon(m);
    var dong = m.tai.querySelectorAll('[data-hc]').filter(function (e) {
      return e.getAttribute('data-hc') === '6105 - VGB';
    })[0];
    dung('tim duoc dong can bam', !!dong);
    dong.click();
    bang('tra ve ma tai khoan cua dong da bam', await hua, '6105 - VGB');

    // Lan hai: danh muc da tai roi thi khong hoi may chu nua.
    var soGoi = m.goiApi.length;
    var hua2 = m.g.huChonTaiKhoan('Tài khoản Nợ', '6105 - VGB');
    await choHopChon(m);
    bang('lan hai khong hoi lai may chu', m.goiApi.length, soGoi);
    m.tai.querySelectorAll('[data-hcx]')[0].click();
    bang('van bam Thoi ra duoc', await hua2, null);
  });

  await caAsync('D3. danh muc rong thi bao chu, khong bay hop rong', async function () {
    var m = dungMan({ tk: [] });
    var kq = await m.g.huChonTaiKhoan('Tài khoản Nợ', '');
    bang('tra ve null', kq, null);
    bang('khong bay hop chon nao', m.tai.querySelectorAll('[data-hc]').length, 0);
  });

  /* ============ MOT CUA CHON BEN NHAN TIEN (Issue #196, con sot) ============
     Codex neu 06/09/2026: man Chi tu TK cong ty, nhanh Khong hop le tinh
     thue, muc 3 "Tra cho ai" VAN bay danh sach NCC dai thanh chip ngay tren
     form. Cac ca duoi day mo DUNG man do va dung man hoan ung co hoa don,
     kiem theo dung chuoi thao tac cua nguoi that. */

  var NCC_NO = [
    { ncc: 'NCC-1', ten: 'CÔNG TY ĐIỆN LỰC SÀI GÒN', so_hd: 2, tien: 5000000, qua_han: 1000000 },
    { ncc: 'NCC-2', ten: 'CÔNG TY TNHH TÁC KHÍ VIỆT', so_hd: 1, tien: 300000, qua_han: 0 },
  ];
  var NGUOI_UNG = [
    { ncc: 'NCC-9', ten: 'NGUYỄN HOÀNG VIỆT - HOÀN ỨNG', hay_dung: 1 },
    { ncc: 'NCC-1', ten: 'CÔNG TY ĐIỆN LỰC SÀI GÒN', hay_dung: 0 },
    { ncc: 'NCC-3', ten: 'Bếp Cô Minh', hay_dung: 0 },
  ];

  function canhChi(them) {
    var c = { nccNo: NCC_NO, nguoiUng: NGUOI_UNG };
    Object.keys(them || {}).forEach(function (k) { c[k] = them[k]; });
    return c;
  }

  async function moManChi(canh, cpThue, benDangChon) {
    var m = dungMan(canh);
    m.g.huCpThue = cpThue;
    m.g.huNguoi = benDangChon || '';
    await m.g.scrChiCongTyTao();
    return m;
  }

  function theThuGon(m) { return m.tai.querySelectorAll('[data-hsbn-mo]'); }
  function dongTrongTruot(m) { return m.tai.querySelectorAll('[data-hsbn]'); }
  function oTimTruot(m) { return m.tai.getElementById('hsbnTim'); }

  function goVao(m, chu) {
    var o = oTimTruot(m);
    o.value = chu;
    o.dispatchEvent(dg.suKien('input', {}, o));
  }

  async function bamEnter(m) {
    var o = oTimTruot(m);
    o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
    for (var i = 0; i < 50; i++) {
      if (m.tai.getElementById('hsbnDs').innerHTML.indexOf('Đang hỏi máy chủ') < 0) return;
      await new Promise(function (r) { setTimeout(r, 0); });
    }
  }

  await caAsync('E1. chi cong ty, nhanh KHONG hop le: form chi co MOT the, khong bay danh muc',
    async function () {
      var m = await moManChi(canhChi(), 'Chi phi khong hop le');
      bang('dung mot the thu gon cho ben nhan', theThuGon(m).length, 1);
      bang('chua mo tam truot', m.g.HS_BN_MO, 0);
      bang('khong dong danh muc nao bay san', dongTrongTruot(m).length, 0);
      dung('khong con chip nguoi nhan tren form',
        m.khung.innerHTML.indexOf('data-hun') < 0);
      dung('the noi ro la cham de chon',
        m.khung.innerHTML.indexOf('Chạm để chọn người nhận tiền') > 0);
      dung('ten cua nguoi trong danh muc KHONG lo tren form',
        m.khung.innerHTML.indexOf('Bếp Cô Minh') < 0);
    });

  await caAsync('E2. chi cong ty, nhanh HOP LE: cung mot the, cung khong bay danh muc',
    async function () {
      var m = await moManChi(canhChi(), 'Chi phi hop le');
      bang('dung mot the thu gon', theThuGon(m).length, 1);
      bang('khong dong danh muc nao bay san', dongTrongTruot(m).length, 0);
      dung('ten nha cung cap KHONG lo tren form',
        m.khung.innerHTML.indexOf('TÁC KHÍ VIỆT') < 0);
      dung('the noi ro la cham de chon',
        m.khung.innerHTML.indexOf('Chạm để chọn nhà cung cấp') > 0);
    });

  await caAsync('E3. cham the moi mo tam truot, trong do co o tim va loc duoc khong dau',
    async function () {
      var m = await moManChi(canhChi(), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      bang('tam truot dang mo', m.g.HS_BN_MO, 1);
      dung('co o tim', !!oTimTruot(m));
      bang('bay du ba nguoi', dongTrongTruot(m).length, 3);
      goVao(m, 'dien luc');
      bang('go khong dau van loc ra dung mot dong', dongTrongTruot(m).length, 1);
      bang('va dung dong can tim', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-1');
      goVao(m, 'khong co ai ten the nay');
      bang('khong khop thi khong con dong nao', dongTrongTruot(m).length, 0);
      dung('va noi ro duong di tiep',
        m.tai.getElementById('hsbnDs').innerHTML.indexOf('Bấm Enter để hỏi cả danh mục') > 0);
    });

  await caAsync('E4. bam Thoi: dong tam truot va GIU NGUYEN moi thu dang lam',
    async function () {
      var m = await moManChi(canhChi(), 'Chi phi khong hop le', 'NCC-9');
      m.g.huDong = [{ noi_dung: 'Tiền điện tháng 8', so_tien: 1234000, tk_no: '6277 - VGB' }];
      m.g.huGhiChu = 'ghi chu dang go';
      await m.g.scrChiCongTyTao();
      var truocHtml = m.khung.innerHTML;
      theThuGon(m)[0].click();
      m.tai.querySelectorAll('[data-hsbn-dong]')[0].click();
      bang('tam truot da dong', m.g.HS_BN_MO, 0);
      bang('khong con dong nao cua tam truot', dongTrongTruot(m).length, 0);
      bang('ben nhan giu nguyen', m.g.huNguoi, 'NCC-9');
      bang('khoan chi giu nguyen', m.g.huDong.length, 1);
      bang('so tien giu nguyen', m.g.huDong[0].so_tien, 1234000);
      bang('ghi chu giu nguyen', m.g.huGhiChu, 'ghi chu dang go');
      bang('man hinh khong he ve lai', m.khung.innerHTML, truocHtml);
    });

  await caAsync('E5. doi ben thi xoa tick hoa don cua ben cu, chon lai chinh no thi khong xoa',
    async function () {
      var m = await moManChi(canhChi({
        hoaDon: { rows: [{ hoa_don: 'HD-1', so_hd_ncc: 'A1', con_no: 500000 }], tong: 500000 },
      }), 'Chi phi hop le', 'NCC-1');
      m.g.huChonHd = { 'HD-1': { con_no: 500000 } };
      await m.g.scrChiCongTyTao();

      /* Chon lai DUNG ben dang chon: khong duoc coi la doi, khong duoc xoa. */
      theThuGon(m)[0].click();
      dongTrongTruot(m).filter(function (e) {
        return e.getAttribute('data-hsbn') === 'NCC-1';
      })[0].click();
      bang('chon lai chinh no thi tick con nguyen', Object.keys(m.g.huChonHd).length, 1);

      /* Doi sang ben khac: hoa don cua ben cu phai bi bo, khong duoc ghep
         nham no cua nha nay sang nha kia. */
      theThuGon(m)[0].click();
      dongTrongTruot(m).filter(function (e) {
        return e.getAttribute('data-hsbn') === 'NCC-2';
      })[0].click();
      bang('doi ben thi xoa tick hoa don cu', Object.keys(m.g.huChonHd).length, 0);
      bang('ben nhan da doi that', m.g.huNguoi, 'NCC-2');
      /* Ve lai man la mot ham async. Khong cho cho xong ma doc ngay la doc
         phai ban cu, va ca kiem se XANH ca tren ban chua sua. */
      dung('co cho man ve lai xong', (await choVeLai(m)) > 0);
      bang('the hien ten ben moi',
        m.khung.innerHTML.indexOf('TÁC KHÍ VIỆT') > 0, true);
    });

  await caAsync('E6. bam Enter la HOI THAT may chu, voi duoc nguoi ngoai danh sach da tai',
    async function () {
      var m = await moManChi(canhChi({
        nguoiUngTim: function (q) {
          return q.indexOf('bao hiem') >= 0
            ? [{ ncc: 'NCC-BH', ten: 'BẢO HIỂM XÃ HỘI QUẬN 1', hay_dung: 0 }] : [];
        },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      goVao(m, 'bao hiem');
      bang('loc tai cho khong ra gi', dongTrongTruot(m).length, 0);
      var soGoi = m.goiApi.length;
      await bamEnter(m);
      dung('co hoi them may chu', m.goiApi.length > soGoi);
      var goi = m.goiApi[m.goiApi.length - 1];
      bang('hoi dung cua', goi.duong, 'vagabond.ho_so_tt.ds_nguoi_ung');
      bang('va mang theo tu khoa dang go', goi.ts.tu_khoa, 'bao hiem');
      bang('bay ra nguoi vua tim duoc', dongTrongTruot(m).length, 1);
      dongTrongTruot(m)[0].click();
      bang('chon duoc nguoi nam ngoai danh sach dau', m.g.huNguoi, 'NCC-BH');
      /* Codex P1 (06/09/2026): truoc day ca nay dung o day, tuc chi kiem
         MA ngay sau click. Man ve lai roi tra ma trong danh sach goi y (300
         nguoi dau) khong thay nguoi vua tim, the bao "Chua chon ai" trong
         khi ma van duoc mang di luu. Phai CHO ve lai xong roi soi the. */
      dung('co cho man ve lai xong', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('the hien dung nguoi vua chon, khong bao chua chon: ' + the,
        the.indexOf('BẢO HIỂM XÃ HỘI QUẬN 1') >= 0 && the.indexOf('Chưa chọn') < 0);
      bang('ma va the la cung mot nguoi', m.g.huNguoi, 'NCC-BH');
    });

  await caAsync('E7. may chu hong luc tim: noi ro va chi duong lam lai, khong im lang',
    async function () {
      var m = await moManChi(canhChi({
        nguoiUngTim: function () { throw new Error('mat mang'); },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      goVao(m, 'gi do');
      await bamEnter(m);
      var trong = m.tai.getElementById('hsbnDs').innerHTML;
      dung('noi ro loi cua may chu', trong.indexOf('mat mang') > 0);
      dung('va chi duong lam lai', trong.indexOf('bấm Enter tìm lại') > 0);
      bang('tam truot van con mo de nguoi ta thu lai', m.g.HS_BN_MO, 1);
    });

  await caAsync('E8. nut tao moi: co quyen thi co nut va mang dung chu dang go',
    async function () {
      var m = await moManChi(canhChi({ vai: ['Accounts Manager'] }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      var nut = m.tai.getElementById('hsbnTao');
      dung('co nut tao moi', !!nut);
      goVao(m, 'bao hiem xa hoi');
      bang('nut van con sau khi go khong ra gi', !!m.tai.getElementById('hsbnTao'), true);
      var mang = null;
      m.g.nccTaoNhanh = function (goiY) { mang = goiY; };
      nut.click();
      bang('mang dung cai DANG go sang man tao', mang, 'bao hiem xa hoi');
      bang('bam xong thi tam truot dong lai', m.g.HS_BN_MO, 0);
    });

  await caAsync('E8b. o duoc dien san ma khong ban su kien: nut tao van mang dung chu',
    async function () {
      /* Chinh ra cai bay: neu nut tao doc BIEN da luu thay vi doc thang o,
         thi moi duong nao dien chu vao o ma khong ban su kien `input` (dan
         tu dong, hay chinh may dien san) deu lam nut tao mang chu rong.
         Ca E8 mot minh KHONG bat duoc, vi o do `goVao` co ban su kien nen
         hai duong doc ra cung mot ket qua. */
      var m = await moManChi(canhChi({ vai: ['Accounts Manager'] }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      oTimTruot(m).value = 'bhxh co so tan dinh';
      var mang = null;
      m.g.nccTaoNhanh = function (goiY) { mang = goiY; };
      m.tai.getElementById('hsbnTao').click();
      bang('doc thang gia tri trong o', mang, 'bhxh co so tan dinh');
    });

  await caAsync('E9. khong co quyen thu mua thi KHONG bay nut tao moi',
    async function () {
      var m = await moManChi(canhChi({ vai: ['Nhân viên bán hàng'] }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      bang('khong co nut tao moi', !!m.tai.getElementById('hsbnTao'), false);
      dung('nhung van chon duoc nguoi co san', dongTrongTruot(m).length > 0);
    });

  await caAsync('E10. man hoan ung CO hoa don: nguoi duoc hoan ung cung mot the, khong chip',
    async function () {
      var m = dungMan(canhChi({ nccChon: NCC_NO, tkHoan: { tk: [], doan: 0 } }));
      m.g.hsTaoLoai = 'Hoan ung HD';
      await m.g.scrHoSoTTTao();
      dung('co the chon nguoi duoc hoan ung',
        m.khung.innerHTML.indexOf('Chạm để chọn người được hoàn ứng') > 0);
      dung('khong con chip nguoi ung', m.khung.innerHTML.indexOf('data-hsu') < 0);
      bang('khong dong danh muc nao bay san', dongTrongTruot(m).length, 0);
      /* Hai the: mot cho nguoi duoc hoan ung, mot cho nha cung cap. Hai
         khai niem khac nhau nen phai la HAI o, khong duoc gop lam mot. */
      bang('co dung hai the ben nhan', theThuGon(m).length, 2);
      var the = theThuGon(m).filter(function (e) {
        return e.getAttribute('data-hsbn-mo') === 'hsMoUng';
      })[0];
      dung('the nguoi duoc hoan ung co that', !!the);
      the.click();
      bang('mo ra dung danh sach nguoi ung', dongTrongTruot(m).length, 3);
      dongTrongTruot(m).filter(function (e) {
        return e.getAttribute('data-hsbn') === 'NCC-3';
      })[0].click();
      bang('chon duoc nguoi nhan', m.g.hsTaoNguoiUng, 'NCC-3');
    });

  await caAsync('E11. man hoan ung KHONG hoa don van khong co o chon ben nhan',
    async function () {
      var m = dungMan(canhChi({ tkHoan: { tk: [{ ma: 'TK1', nhan: 'ACB · 123' }], doan: 0 } }));
      await m.g.scrHoanUngTao();
      bang('khong the ben nhan nao', theThuGon(m).length, 0);
      dung('van con o chon tai khoan nhan tien',
        m.khung.innerHTML.indexOf('data-hutk') > 0);
    });

  /* ============ GIU BEN DA CHON, LUOT HOI, PHIEN TAM (Codex #217, 06/09) ============
     Cac ca duoi day KIEM KET QUA SAU KHI BAT DONG BO XONG: ten tren the va
     ma se gui phai la cung mot nguoi. */

  /* Mot phan hoi giu duoc lai: tra ve promise va ham tha. */
  function giuPhanHoi() {
    var tha;
    var p = new Promise(function (r) { tha = r; });
    return { p: p, tha: tha };
  }

  await caAsync('E12. hai lan Enter ve NGUOC thu tu: lan CU khong duoc de len lan MOI',
    async function () {
      var g1 = giuPhanHoi(), g2 = giuPhanHoi();
      var m = await moManChi(canhChi({
        nguoiUngTim: function (q) { return q === 'bao hiem' ? g1.p : g2.p; },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      var o = oTimTruot(m);
      goVao(m, 'bao hiem');
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      goVao(m, 'dien luc');
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      /* Lan MOI ve truoc. */
      g2.tha([{ ncc: 'NCC-DL', ten: 'ĐIỆN LỰC', hay_dung: 0 }]);
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('bay dung ket qua lan moi', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-DL');
      /* Lan CU ve sau: phai bi bo, khong duoc de len. */
      g1.tha([{ ncc: 'NCC-BH', ten: 'BẢO HIỂM', hay_dung: 0 }]);
      for (var j = 0; j < 5; j++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('van la ket qua lan moi', dongTrongTruot(m).length, 1);
      bang('khong bi lan cu de len', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-DL');
    });

  await caAsync('E13. go tiep tu khoa trong luc dang tai: phan hoi cua tu khoa cu bi bo',
    async function () {
      var g1 = giuPhanHoi();
      var m = await moManChi(canhChi({ nguoiUngTim: function () { return g1.p; } }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      var o = oTimTruot(m);
      goVao(m, 'bao');
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      dung('dang bao la hoi may chu', m.tai.getElementById('hsbnDs').innerHTML.indexOf('Đang hỏi') >= 0);
      goVao(m, 'bao hiem xa');       /* nguoi ta go tiep, chua bam Enter */
      /* Ten tra ve KHOP CA tu khoa moi: ban cu se loc tai cho va bay ra,
         tuc bay ket qua cua mot cau hoi nguoi ta chua he bam Enter. Ban
         moi bo phan hoi do vi tu khoa trong o da khac tu khoa da hoi. */
      g1.tha([{ ncc: 'NCC-BH', ten: 'BẢO HIỂM XÃ HỘI', hay_dung: 0 }]);
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('khong bay ket qua cua tu khoa cu', dongTrongTruot(m).length, 0);
      bang('o tim van giu chu dang go', o.value, 'bao hiem xa');
      dung('khong con bao dang hoi, cung khong bao loi',
        m.tai.getElementById('hsbnDs').innerHTML.indexOf('Đang hỏi') < 0 &&
        m.tai.getElementById('hsbnDs').innerHTML.indexOf('⚠️') < 0);
    });

  await caAsync('E14. dong tam roi mo tam MOI: phan hoi cua tam cu ve muon khong ve vao tam moi',
    async function () {
      var g1 = giuPhanHoi();
      var m = await moManChi(canhChi({
        nguoiUngTim: function (q) { return q === 'cu' ? g1.p : []; },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      var o = oTimTruot(m);
      goVao(m, 'cu');
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      m.tai.querySelector('[data-hsbn-dong]').click();   /* dong tam */
      bang('tam da dong', m.g.HS_BN_MO, 0);
      theThuGon(m)[0].click();                            /* mo tam moi */
      bang('tam moi dang mo', m.g.HS_BN_MO, 1);
      var truoc = m.tai.getElementById('hsbnDs').innerHTML;
      g1.tha([{ ncc: 'NCC-CU', ten: 'CŨ', hay_dung: 0 }]);
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('tam moi khong doi', m.tai.getElementById('hsbnDs').innerHTML, truoc);
      bang('khong co dong nao cua phien cu', dongTrongTruot(m).filter(function (e) {
        return e.getAttribute('data-hsbn') === 'NCC-CU'; }).length, 0);
    });

  await caAsync('E15. mo lai voi MA nam ngoai danh sach (ban nhap): the tra ten theo ma, khong bao chua chon',
    async function () {
      var m = await moManChi(canhChi({
        supplier: { 'NCC-XA': { supplier_name: 'CÔNG TY XA LẮC' } },
      }), 'Chi phi khong hop le', 'NCC-XA');
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('the hien ten tra theo ma: ' + the, the.indexOf('CÔNG TY XA LẮC') >= 0);
      dung('khong noi chua chon', the.indexOf('Chưa chọn') < 0);
      var goi = m.goiApi.filter(function (x) { return x.duong === 'frappe.client.get_value'; });
      bang('co tra dung ma', goi.length && goi[0].ts.filters.name, 'NCC-XA');
    });

  await caAsync('E16. ma khong con trong danh muc: the noi ro, va CHAN gui',
    async function () {
      var m = await moManChi(canhChi({ supplier: {} }), 'Chi phi khong hop le', 'NCC-MAT');
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('noi ro ma khong con: ' + the, the.indexOf('không còn trong danh mục') >= 0);
      dung('khong noi chua chon', the.indexOf('Chưa chọn') < 0);
      var baoTinGoi = [];
      m.g.baoTin = function (t) { baoTinGoi.push(String(t)); };
      var soGoi = m.goiApi.length;
      m.tai.getElementById('huLuu').click();
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      dung('bi chan voi cau ro', baoTinGoi.length && baoTinGoi[0].indexOf('không còn') >= 0);
      bang('khong goi may chu lap ho so', m.goiApi.length, soGoi);
    });

  await caAsync('E17. ben bi VO HIEU HOA: the noi ro va chan gui',
    async function () {
      var m = await moManChi(canhChi({
        supplier: { 'NCC-TAT': { supplier_name: 'NHÀ ĐÃ NGHỈ', disabled: 1 } },
      }), 'Chi phi khong hop le', 'NCC-TAT');
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('noi ro bi vo hieu hoa: ' + the, the.indexOf('vô hiệu hoá') >= 0);
      var baoTinGoi = [];
      m.g.baoTin = function (t) { baoTinGoi.push(String(t)); };
      m.tai.getElementById('huLuu').click();
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      dung('bi chan', baoTinGoi.length && baoTinGoi[0].indexOf('vô hiệu') >= 0);
    });

  await caAsync('E18. hoan ung co HD: chon nguoi ngoai danh sach dau, the van hien dung ten sau ve lai',
    async function () {
      var m = dungMan(canhChi({ nccChon: NCC_NO, tkHoan: { tk: [], doan: 0 },
        nguoiUngTim: function (q) {
          return q === 'xa' ? [{ ncc: 'NCC-XA', ten: 'NGƯỜI Ở XA', hay_dung: 0 }] : [];
        } }));
      m.g.hsTaoLoai = 'Hoan ung HD';
      await m.g.scrHoSoTTTao();
      theThuGon(m).filter(function (e) { return e.getAttribute('data-hsbn-mo') === 'hsMoUng'; })[0].click();
      goVao(m, 'xa');
      await bamEnter(m);
      dongTrongTruot(m)[0].click();
      bang('ma da chon', m.g.hsTaoNguoiUng, 'NCC-XA');
      dung('co cho ve lai', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('hsMoUng').textContent;
      dung('the hien dung ten: ' + the, the.indexOf('NGƯỜI Ở XA') >= 0 && the.indexOf('Chưa chọn') < 0);
    });

  await caAsync('E19. tao NCC moi tu tam: chi co ma, the van tra ra ten',
    async function () {
      var m = await moManChi(canhChi({
        supplier: { 'NCC-MOI': { supplier_name: 'NHÀ VỪA TẠO' } },
      }), 'Chi phi khong hop le');
      /* nccTaoNhanh la ham gia trong CHO_GIA; goi thang callback tao_xong
         voi dung mot ma, y nhu duong tao that. */
      m.g.nccTaoNhanh = function (goiY, xong) { xong('NCC-MOI'); };
      theThuGon(m)[0].click();
      m.tai.getElementById('hsbnTao').click();
      dung('co cho ve lai', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('the hien ten nha vua tao: ' + the, the.indexOf('NHÀ VỪA TẠO') >= 0);
      bang('ma dung', m.g.huNguoi, 'NCC-MOI');
    });

  /* ---- Vong 2 tren #221 (Codex P2 x2 + hai ca Codex doi them) ---- */

  await caAsync('E20. the dang bao loi tra ma: chon lai DUNG ma do phai go duoc loi va mo lai duong gui',
    async function () {
      /* Mo lai ban nhap luc mang rot: the bao "Chua tra duoc ten cua ma". Nguoi
         ta mo tam, tim ra dung nguoi do, bam chon. Ban cu: `ma === huNguoi`
         thoat som, loi con nguyen, nut gui van bi chan. */
      var canh = canhChi({ supplierHong: true,
        nguoiUngTim: function (q) {
          return q === 'xa' ? [{ ncc: 'NCC-XA', ten: 'CÔNG TY XA LẮC', hay_dung: 0 }] : [];
        } });
      var m = await moManChi(canh, 'Chi phi khong hop le', 'NCC-XA');
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('the dang bao chua tra duoc: ' + the, the.indexOf('Chưa tra được') >= 0);
      dung('co cau loi dang cam', !!m.g.huBenLoi);
      /* Mang da co lai: tim thay nguoi qua Enter, chon lai chinh ma dang cam. */
      theThuGon(m)[0].click();
      goVao(m, 'xa');
      await bamEnter(m);
      bang('tim ra dung nguoi', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-XA');
      dongTrongTruot(m)[0].click();
      dung('co cho man ve lai', (await choVeLai(m)) > 0);
      bang('ma khong doi', m.g.huNguoi, 'NCC-XA');
      var the2 = m.tai.getElementById('huMoBen').textContent;
      dung('the hien ten that, het bao loi: ' + the2,
        the2.indexOf('CÔNG TY XA LẮC') >= 0 && the2.indexOf('Chưa tra được') < 0);
      bang('cau loi da duoc go', m.g.huBenLoi, '');
      var baoTinGoi = [];
      m.g.baoTin = function (t) { baoTinGoi.push(String(t)); };
      var soGoi = m.goiApi.length;
      m.tai.getElementById('huLuu').click();
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('khong con bi chan vi ben chua ro', baoTinGoi.filter(function (t) { return t.indexOf('Chưa tra được') >= 0; }).length, 0);
      dung('duong gui da chay tiep (co goi may chu hoac chan vi ly do khac)', m.goiApi.length > soGoi || baoTinGoi.length > 0);
    });

  await caAsync('E20b. khong co loi: chon lai dung ben dang chon van KHONG ve lai, khong xoa tick (giu E5)',
    async function () {
      var m = await moManChi(canhChi({
        hoaDon: { rows: [{ hoa_don: 'HD-1', so_hd_ncc: 'A1', con_no: 500000 }], tong: 500000 },
      }), 'Chi phi hop le', 'NCC-1');
      m.g.huChonHd = { 'HD-1': { con_no: 500000 } };
      await m.g.scrChiCongTyTao();
      var truocHtml = m.khung.innerHTML;
      theThuGon(m)[0].click();
      dongTrongTruot(m).filter(function (e) { return e.getAttribute('data-hsbn') === 'NCC-1'; })[0].click();
      bang('khong ve lai man', (await choVeLai(m)), 0);
      bang('tick con nguyen', Object.keys(m.g.huChonHd).length, 1);
      bang('man y nguyen', m.khung.innerHTML, truocHtml);
    });

  await caAsync('E20c. hoan ung: nguoi dang cam bao loi tra ma, chon lai chinh nguoi do cung go duoc loi',
    async function () {
      var m = dungMan(canhChi({ nccChon: NCC_NO, tkHoan: { tk: [], doan: 0 }, supplierHong: true,
        nguoiUngTim: function (q) {
          return q === 'xa' ? [{ ncc: 'NCC-XA', ten: 'NGƯỜI Ở XA', hay_dung: 0 }] : [];
        } }));
      m.g.hsTaoLoai = 'Hoan ung HD';
      m.g.hsTaoNguoiUng = 'NCC-XA';
      await m.g.scrHoSoTTTao();
      dung('the dang bao chua tra duoc', m.tai.getElementById('hsMoUng').textContent.indexOf('Chưa tra được') >= 0);
      theThuGon(m).filter(function (e) { return e.getAttribute('data-hsbn-mo') === 'hsMoUng'; })[0].click();
      goVao(m, 'xa');
      await bamEnter(m);
      dongTrongTruot(m)[0].click();
      dung('co cho ve lai', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('hsMoUng').textContent;
      dung('the hien ten, het loi: ' + the, the.indexOf('NGƯỜI Ở XA') >= 0 && the.indexOf('Chưa tra được') < 0);
      bang('cau loi da go', m.g.hsUngLoi, '');
    });

  await caAsync('E21. tim may chu xong roi XOA tu khoa: goi y ban dau quay lai, ke ca sau lan tim khong ra',
    async function () {
      var m = await moManChi(canhChi({
        nguoiUngTim: function (q) {
          return q === 'bao hiem' ? [{ ncc: 'NCC-BH', ten: 'BẢO HIỂM XÃ HỘI', hay_dung: 0 }] : [];
        },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      bang('ban dau bay ba nguoi', dongTrongTruot(m).length, 3);
      goVao(m, 'bao hiem');
      await bamEnter(m);
      bang('ket qua may chu bay ra', dongTrongTruot(m).length, 1);
      /* Go tiep NOI TIEP tu khoa da hoi: van loc tren ket qua may chu. */
      goVao(m, 'bao hiem xa');
      bang('noi tiep tu khoa thi van dung ket qua may chu', dongTrongTruot(m).length, 1);
      goVao(m, '');
      bang('xoa trang thi goi y ban dau quay lai', dongTrongTruot(m).length, 3);
      goVao(m, 'dien luc');
      bang('tu khoa khac thi loc tren goi y ban dau', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-1');
      /* Tim KHONG RA roi xoa: khong duoc trong tron. */
      goVao(m, 'khong ai');
      await bamEnter(m);
      bang('may chu khong ra ai', dongTrongTruot(m).length, 0);
      goVao(m, '');
      bang('xoa trang sau lan tim khong ra: van du ba goi y', dongTrongTruot(m).length, 3);
    });

  await caAsync('E22. hai lan Enter CUNG tu khoa ve nguoc thu tu: lan cu khong de len lan moi',
    async function () {
      /* Dot bien M2a vong truoc song sot vi moi ca deu doi tu khoa giua hai
         lan Enter, nen cua kiem tu khoa do het. Ca nay giu NGUYEN tu khoa,
         chi cua kiem luot moi bat duoc. */
      var lan = 0, g1 = giuPhanHoi(), g2 = giuPhanHoi();
      var m = await moManChi(canhChi({
        nguoiUngTim: function () { lan++; return lan === 1 ? g1.p : g2.p; },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      var o = oTimTruot(m);
      goVao(m, 'bao hiem');
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o));
      bang('may chu bi hoi hai lan', lan, 2);
      g2.tha([{ ncc: 'NCC-MOI', ten: 'BẢO HIỂM BẢN MỚI', hay_dung: 0 }]);
      for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('bay ket qua lan moi', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-MOI');
      g1.tha([{ ncc: 'NCC-CU', ten: 'BẢO HIỂM BẢN CŨ', hay_dung: 0 }]);
      for (var j = 0; j < 5; j++) await new Promise(function (r) { setTimeout(r, 0); });
      bang('lan cu ve sau bi bo', dongTrongTruot(m)[0].getAttribute('data-hsbn'), 'NCC-MOI');
      bang('chi con mot dong', dongTrongTruot(m).length, 1);
    });

  await caAsync('E23. hai nguoi TRUNG TEN khac ma: chu nhin thay phai khac nhau, chon nguoi thu hai thi ma, the va ho so la cua nguoi thu hai',
    async function () {
      var m = await moManChi(canhChi({
        nguoiUngTim: function (q) {
          return q === 'nguyen van a' ? [
            { ncc: 'NCC-A1', ten: 'NGUYỄN VĂN A', hay_dung: 0 },
            { ncc: 'NCC-A2', ten: 'NGUYỄN VĂN A', hay_dung: 0 },
          ] : [];
        },
      }), 'Chi phi khong hop le');
      theThuGon(m)[0].click();
      goVao(m, 'nguyen van a');
      await bamEnter(m);
      var ds = dongTrongTruot(m);
      bang('bay du hai nguoi trung ten', ds.length, 2);
      /* Codex P2 vong 3 tren #221: cung ten, cung hay_dung thi hai dong chi
         khac o data-hsbn, mat khong thay. Chu NHIN THAY phai khac nhau TRUOC
         khi bam, va cai khac do phai la ma. */
      var c1 = ds[0].textContent, c2 = ds[1].textContent;
      dung('chu hai dong khac nhau: ' + c1 + ' | ' + c2, c1 !== c2);
      dung('dong 1 co ma A1', c1.indexOf('NCC-A1') >= 0 && c1.indexOf('NCC-A2') < 0);
      dung('dong 2 co ma A2', c2.indexOf('NCC-A2') >= 0 && c2.indexOf('NCC-A1') < 0);
      ds.filter(function (e) { return e.getAttribute('data-hsbn') === 'NCC-A2'; })[0].click();
      bang('ma gui di la cua nguoi thu hai', m.g.huNguoi, 'NCC-A2');
      var giu = m.g.VGB_CHON['hu_ben'];
      dung('ho so giu lai dung nguoi thu hai', !!(giu && giu.ho_so && giu.ho_so.ncc === 'NCC-A2'));
      dung('co cho ve lai', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('huMoBen').textContent;
      dung('the hien ten', the.indexOf('NGUYỄN VĂN A') >= 0);
      dung('the hien dung ma A2, khong phai A1: ' + the, the.indexOf('NCC-A2') >= 0 && the.indexOf('NCC-A1') < 0);
      /* Chon lai nguoi thu nhat: ma va the phai doi sang A1, khong dinh A2. */
      theThuGon(m)[0].click();
      goVao(m, 'nguyen van a');
      await bamEnter(m);
      dongTrongTruot(m).filter(function (e) { return e.getAttribute('data-hsbn') === 'NCC-A1'; })[0].click();
      bang('doi sang nguoi thu nhat', m.g.huNguoi, 'NCC-A1');
      bang('ho so giu lai la A1', m.g.VGB_CHON['hu_ben'].ho_so.ncc, 'NCC-A1');
      dung('co cho ve lai lan hai', (await choVeLai(m)) > 0);
      var the2 = m.tai.getElementById('huMoBen').textContent;
      dung('the doi sang ma A1: ' + the2, the2.indexOf('NCC-A1') >= 0 && the2.indexOf('NCC-A2') < 0);
    });

  await caAsync('E24. hoan ung: hai nguoi trung ten, cung hay_dung, khac ma: dong va the deu bay ma, ma giu la nguoi da bam',
    async function () {
      var m = dungMan(canhChi({ nccChon: NCC_NO, tkHoan: { tk: [], doan: 0 },
        nguoiUngTim: function (q) {
          return q === 'tran thi b' ? [
            { ncc: 'NCC-B1', ten: 'TRẦN THỊ B', hay_dung: 1 },
            { ncc: 'NCC-B2', ten: 'TRẦN THỊ B', hay_dung: 1 },
          ] : [];
        } }));
      m.g.hsTaoLoai = 'Hoan ung HD';
      await m.g.scrHoSoTTTao();
      theThuGon(m).filter(function (e) { return e.getAttribute('data-hsbn-mo') === 'hsMoUng'; })[0].click();
      goVao(m, 'tran thi b');
      await bamEnter(m);
      var ds = dongTrongTruot(m);
      bang('bay du hai nguoi', ds.length, 2);
      var c1 = ds[0].textContent, c2 = ds[1].textContent;
      dung('chu hai dong khac nhau du cung hay_dung: ' + c1 + ' | ' + c2, c1 !== c2);
      dung('dong 2 mang ma B2', c2.indexOf('NCC-B2') >= 0 && c2.indexOf('NCC-B1') < 0);
      ds.filter(function (e) { return e.getAttribute('data-hsbn') === 'NCC-B2'; })[0].click();
      bang('ma nguoi duoc hoan ung la B2', m.g.hsTaoNguoiUng, 'NCC-B2');
      dung('co cho ve lai', (await choVeLai(m)) > 0);
      var the = m.tai.getElementById('hsMoUng').textContent;
      dung('the hien ten', the.indexOf('TRẦN THỊ B') >= 0);
      dung('the hien ma B2, khong phai B1: ' + the, the.indexOf('NCC-B2') >= 0 && the.indexOf('NCC-B1') < 0);
    });
  await caAsync('APP247 UX: tick, sua tien tai cho, Chi het va Luu nhap dung so da chon', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử', disabled: 0 } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        so_hd_ncc: '123', con_no: 7000000, co_the_chi: 7000000 }] } }));
    m.g.scrHoSoTTView = function () {}; // màn đích sau tạo không thuộc ca nhập tiền
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    dung('chua tick thi chua co o chi dot nay', !m.tai.querySelector('[data-hstien]'));
    m.tai.querySelector('[data-hstick]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hstien]');
    dung('co o chi dot nay', !!o);
    bang('tick xong dien so con no', o.value, '7.000.000');
    o.dispatchEvent(dg.suKien('focus', {}, o));
    dung('cham o tien thi chon het chu', o._daChon === true);
    o.value = '3000000'; o.dispatchEvent(dg.suKien('input', {}, o));
    bang('go toi dau cham nghin toi do', o.value, '3.000.000');
    bang('khong bien thanh 3 dong', m.g.hsTaoChon['HD-1'].so_tien, 3000000);
    dung('so lech bay vien cam', o.closest('.otd').className.indexOf('lech') >= 0);
    bang('tong dang chon doi tai cho', m.tai.getElementById('hsTongChon').textContent, '3.000.000 đ');
    var oCu = o;
    m.tai.querySelector('[data-hshet]').click();
    bang('Chi het tra ve so con no', o.value, '7.000.000');
    bang('Chi het cap nhat trang thai', m.g.hsTaoChon['HD-1'].so_tien, 7000000);
    dung('Chi het bo vien lech', o.closest('.otd').className.indexOf('lech') < 0);
    bang('Chi het cap nhat tong dang chon', m.tai.getElementById('hsTongChon').textContent, '7.000.000 đ');
    dung('sua tien va Chi het khong ve lai man', m.tai.querySelector('[data-hstien]') === oCu);
    o.value = '3.000.000'; o.dispatchEvent(dg.suKien('input', {}, o));
    m.tai.getElementById('hsLuuNhap').click();
    for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
    var tao = m.goiApi.filter(function (r) { return r.duong === 'vagabond.ho_so_tt.tao'; });
    bang('mot lan tao', tao.length, 1);
    bang('payload3 trieu', JSON.parse(tao[0].ts.hoa_don)[0].so_tien, 3000000);
  });

  await caAsync('APP247 P1-1: xoa trang o Chi dot nay giua chung van giu tick, khong ve lai man', async function () {
    /* Codex neu ra 10/09/2026: cham o, bam Xoa, chua kip go so moi thi o
       rong mot khoanh. Ban loi bo tick va ve lai NGAY luc do, mat con tro va
       xoa luon phieu noi bo da noi (QT-09). Chuoi duoi day lam DUNG thao tac
       do: input voi gia tri rong, CHUA roi o. */
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử', disabled: 0 } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        so_hd_ncc: '123', con_no: 7000000, co_the_chi: 7000000 }] } }));
    m.g.scrHoSoTTView = function () {};
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hstick]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hstien]');
    m.g.hsPhieuCua['HD-1'] = 'PHIEU-1';
    var soLanGoTruoc = m.daGo.length;
    o.value = ''; o.dispatchEvent(dg.suKien('input', {}, o));
    dung('dong van con tick giua luc o dang rong', !!m.g.hsTaoChon['HD-1']);
    dung('phieu noi bo da noi khong bi go', m.g.hsPhieuCua['HD-1'] === 'PHIEU-1');
    bang('khong ve lai man luc dang go', m.daGo.length, soLanGoTruoc);
    bang('o van la chinh no, khong mat con tro', m.tai.querySelector('[data-hstien]'), o);
    o.value = '2.000.000'; o.dispatchEvent(dg.suKien('input', {}, o));
    bang('go lai duoc so moi', m.g.hsTaoChon['HD-1'].so_tien, 2000000);
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('roi o giu nguyen so vua go lai', m.g.hsTaoChon['HD-1'].so_tien, 2000000);
  });

  await caAsync('APP247 P1-1b: xoa trang roi ROI O that su moi bo tick va ve lai man', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử', disabled: 0 } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        so_hd_ncc: '123', con_no: 7000000, co_the_chi: 7000000 }] } }));
    m.g.scrHoSoTTView = function () {};
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hstick]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hstien]');
    var soLanGoTruoc = m.daGo.length;
    o.value = ''; o.dispatchEvent(dg.suKien('input', {}, o));
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choVeLai(m);
    dung('roi o voi gia tri rong thi bo tick that', !m.g.hsTaoChon['HD-1']);
    dung('man co ve lai sau khi roi o', m.daGo.length > soLanGoTruoc);
  });

  await caAsync('APP247 P1-2: go so am bi chan ngay tai man, khong gui so am len may chu', async function () {
    /* Codex neu ra 10/09/2026: soTien() giu lai dau tru, dieu kien chan da
       mat mat ve tien <= 0 nen so am song qua ca buoc roi o va len toi
       payload gui may chu. */
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử', disabled: 0 } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        so_hd_ncc: '123', con_no: 7000000, co_the_chi: 7000000 }] } }));
    m.g.scrHoSoTTView = function () {};
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hstick]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hstien]');
    o.value = '-3000'; o.dispatchEvent(dg.suKien('input', {}, o));
    dung('so am bay vien canh lech ngay tai o', o.closest('.otd').className.indexOf('lech') >= 0);
    bang('chua ghi so am vao dang chon', m.g.hsTaoChon['HD-1'].so_tien, 7000000);
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('roi o thi tra lai so cu, khong giu so am', o.value, '7.000.000');
    bang('dang chon van la so cu, khong phai so am', m.g.hsTaoChon['HD-1'].so_tien, 7000000);
    m.tai.getElementById('hsLuuNhap').click();
    for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
    var tao = m.goiApi.filter(function (r) { return r.duong === 'vagabond.ho_so_tt.tao'; });
    bang('mot lan tao', tao.length, 1);
    dung('khong gui so am len may chu', JSON.parse(tao[0].ts.hoa_don)[0].so_tien > 0);
  });

  await caAsync('APP247 P1 vong 2: cham nhan, don vi va chip lech khong bo tick hay mat phieu', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử', disabled: 0 } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        so_hd_ncc: '123', con_no: 7000000, co_the_chi: 7000000 }] } }));
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hstick]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hstien]');
    o.value = '3000000'; o.dispatchEvent(dg.suKien('input', {}, o));
    m.g.hsPhieuCua['HD-1'] = 'PHIEU-1';
    var soLanGo = m.daGo.length;
    var vung = [o.closest('.otd').querySelector('.lb'), o.closest('.otd').querySelector('.dv'),
      m.tai.querySelector('[data-hslech]')];
    vung.forEach(function (n) {
      n.click();
      bang('cham trong khoi tien van giu 3 trieu', m.g.hsTaoChon['HD-1'].so_tien, 3000000);
      bang('cham trong khoi tien van giu phieu noi bo', m.g.hsPhieuCua['HD-1'], 'PHIEU-1');
      bang('cham trong khoi tien khong ve lai man', m.daGo.length, soLanGo);
    });
    m.tai.getElementById('hsChonHet').click(); await choVeLai(m);
    bang('Chon het khong ghi de so da go tay', m.g.hsTaoChon['HD-1'].so_tien, 3000000);
  });

  await caAsync('APP247: chi cong ty gui so tien tung dot thay vi ca hoa don', async function () {
    var m = dungMan(canhChi({ supplier: { 'NCC-1': { supplier_name: 'NCC thử' } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        con_no: 10000000, co_the_chi: 7000000, dang_giu: 3000000 }] } }));
    m.g.scrHoSoTTView = function () {};
    m.g.huCpThue = 'Chi phi hop le'; m.g.huNguoi = 'NCC-1'; m.g.huTkChi = '11211 - VGB';
    await m.g.scrChiCongTyTao();
    m.tai.querySelector('[data-huhd]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hucttien]'); dung('co o tien', !!o);
    var oCu = o, soLanGo = m.daGo.length;
    o.value = '2000000'; o.dispatchEvent(dg.suKien('input', {}, o));
    bang('chi cong ty cham nghin khi go', o.value, '2.000.000');
    bang('dang chon2 trieu', m.g.huChonHd['HD-1'], 2000000);
    bang('chi cong ty cap nhat tong tai cho', m.tai.getElementById('huTongChon').textContent, '2.000.000 đ');
    dung('chi cong ty bay canh bao lech', o.closest('.otd').className.indexOf('lech') >= 0);
    dung('chi cong ty khong ve lai man moi phim', m.daGo.length === soLanGo && m.tai.querySelector('[data-hucttien]') === oCu);
    m.tai.querySelector('[data-huhet]').click();
    bang('Chi het dung phan co the chi', m.g.huChonHd['HD-1'], 7000000);
    dung('Chi het bo canh bao lech', o.closest('.otd').className.indexOf('lech') < 0);
    o.value = '2.000.000'; o.dispatchEvent(dg.suKien('input', {}, o));
    m.tai.getElementById('huNhap').click();
    for (var i = 0; i < 5; i++) await new Promise(function (r) { setTimeout(r, 0); });
    var tao = m.goiApi.filter(function (r) { return r.duong === 'vagabond.ho_so_tt.tao'; });
    bang('mot lan tao', tao.length, 1);
    bang('payload2 trieu', JSON.parse(tao[0].ts.hoa_don)[0].so_tien, 2000000);
  });

  await caAsync('APP247 P1 vong 2: Chi cong ty cham moi vung o tien khong bo tick', async function () {
    var m = dungMan(canhChi({ supplier: { 'NCC-1': { supplier_name: 'NCC thử' } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        con_no: 10000000, co_the_chi: 7000000, dang_giu: 3000000 }] } }));
    m.g.huCpThue = 'Chi phi hop le'; m.g.huNguoi = 'NCC-1'; m.g.huTkChi = '11211 - VGB';
    await m.g.scrChiCongTyTao();
    m.tai.querySelector('[data-huhd]').click(); await choVeLai(m);
    var o = m.tai.querySelector('[data-hucttien]');
    o.value = '2000000'; o.dispatchEvent(dg.suKien('input', {}, o));
    var soLanGo = m.daGo.length;
    var vung = [o.closest('.otd').querySelector('.lb'), o.closest('.otd').querySelector('.dv'),
      m.tai.querySelector('[data-hulech]')];
    vung.forEach(function (n) {
      n.click();
      bang('Chi cong ty van giu 2 trieu', m.g.huChonHd['HD-1'], 2000000);
      bang('Chi cong ty khong ve lai man khi cham o tien', m.daGo.length, soLanGo);
    });
  });

  await caAsync('APP247 UX: man chon sao ke hoan ung dung checkbox that va mau chon chung', async function () {
    var m = dungMan(canhChi({}));
    await m.g.scrHuSepay({ ngan_hang: 'OCB', so_tk: '123', rows: [
      { ma_giao_dich: 'GD-1', ngay: '2026-09-10', noi_dung: 'Chi vat tu', so_tien: 120000 }
    ] });
    var tick = m.tai.querySelector('[data-hugdtick]');
    dung('sao ke hoan ung co checkbox that', !!tick && tick.tagName === 'INPUT');
    tick.click(); await choVeLai(m);
    dung('tick sao ke dung nen chon chung', m.tai.querySelector('[data-hugd]').className.indexOf('chon') >= 0);
    dung('tick sao ke khong dung ky tu gia', m.tai.querySelector('[data-hugd]').textContent.indexOf('☑') < 0);
  });

  await caAsync('APP247: nguoi lap khong co vai FIN khong thay nut can coc o ca hai man', async function () {
    var m = dungMan(canhChi({ vai: ['Purchase Manager', 'AP Officer'],
      nccChon: NCC_NO, supplier: { 'NCC-1': { supplier_name: 'NCC thử' } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        con_no: 1000000, co_the_chi: 1000000 }] } }));
    var trong = dungMan(canhChi({vai:['Purchase Manager','AP Officer'],nccChon:[]}));
    trong.g.hsTaoNcc = ''; trong.g.hsTaoLoai = 'NCC';
    await trong.g.scrHoSoTTTao();
    dung('man APP chưa NCC không nhắc', !trong.tai.getElementById('hsCanCocNhac'));
    trong.g.huCpThue = 'Chi phi hop le';
    trong.g.huNguoi = '';
    await trong.g.scrChiCongTyTao();
    dung('man chi cong ty chưa đối tượng không nhắc', !trong.tai.getElementById('huCanCocNhac'));
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    dung('man APP khong bay nut khong bam duoc', !m.tai.getElementById('hsCanCoc'));
    dung('man APP hiện lời nhắc kế toán', !!m.tai.getElementById('hsCanCocNhac'));
    m.g.huCpThue = 'Chi phi hop le'; m.g.huNguoi = 'NCC-1'; m.g.huTkChi = '11211 - VGB';
    await m.g.scrChiCongTyTao();
    dung('man chi cong ty khong bay nut khong bam duoc', !m.tai.getElementById('huCanCoc'));
    dung('man chi cong ty hiện lời nhắc kế toán', !!m.tai.getElementById('huCanCocNhac'));
  });

  await caAsync('v642 hoan ung CO hoa don (chi Dung 06/11/2026): moi hoa don da tick co nut Noi sao ke tai khoan nguoi ung; dung so tien len dau; mot giao dich chi noi mot hoa don; gui len may chu kem ma giao dich; bo tick thi go lien ket', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      tkHoan: { tk: [{ ma: 'MB-NHV', ten: 'MB NHV', ngan_hang: 'MB', so_tk: '123', nhan: 'MB · 123' }], doan: 0 },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC A', con_no: 500000, co_the_chi: 500000 },
        { hoa_don: 'HD-2', ncc: 'NCC-2', ten_ncc: 'NCC B', con_no: 300000, co_the_chi: 300000 }], tong: 800000 },
      sepay: function (ts) { return { ngan_hang: 'MB', rows: ts.tai_khoan === 'MB-NHV' ? [
        { ma_giao_dich: 'FT1', ngay: '2026-11-04', so_tien: 300000, noi_dung: 'CK NCC B' },
        { ma_giao_dich: 'FT2', ngay: '2026-11-01', so_tien: 500000, noi_dung: 'CK NCC A' }] : [] }; },
      taoTra: { ma: 'APP-1', tong_tien: 500000 } }));
    var hop = [], tin = [];
    m.g.sheet = function (t, ds, cur, fn) { hop.push({ t: t, ds: ds, fn: fn }); };
    m.g.baoTin = function (t) { tin.push(String(t)); };
    m.g.hsTaoLoai = 'Hoan ung HD';
    m.g.hsTaoNguoiUng = 'NCC-9';
    m.g.hsTaoChon = { 'HD-1': { con_no: 500000, so_tien: 500000, ten_ncc: 'NCC A' } };
    await m.g.scrHoSoTTTao();
    var nut = m.tai.querySelector('[data-hsgd="HD-1"]');
    dung('hoa don da tick co nut Noi sao ke', !!nut && nut.textContent.indexOf('Nối sao kê') >= 0);
    dung('hoa don chua tick khong co nut', !m.tai.querySelector('[data-hsgd="HD-2"]'));
    nut.click();
    for (var i = 0; i < 10; i++) await new Promise(function (r) { setTimeout(r, 0); });
    var hoi = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.sepay_ocb'; });
    bang('doc sao ke dung tai khoan nguoi ung', hoi.map(function (x) { return x.ts.tai_khoan; }).join(','), 'MB-NHV');
    bang('mo bang chon', hop.length, 1);
    bang('dung so tien len dau (sau dong Bo noi)', hop[0].ds[1].value, 'FT2');
    dung('ghi ro dung so tien: ' + hop[0].ds[1].phu, hop[0].ds[1].phu.indexOf('Đúng số tiền') === 0);
    hop[0].fn({ value: 'FT2' });
    await choVeLai(m);
    bang('noi vao hoa don', m.g.hsGdCua['HD-1'].ma_giao_dich, 'FT2');
    var nut2 = m.tai.querySelector('[data-hsgd="HD-1"]');
    dung('nut hien giao dich da noi: ' + nut2.textContent, nut2.textContent.indexOf('500') >= 0 && nut2.textContent.indexOf('MB') >= 0);
    /* Codex PR #545 vòng 8 (AGENTS.md 2b.13): hai nút trên dòng hoá đơn (Nối phiếu nội bộ, Nối sao
       kê), cả khi chưa nối lẫn đã nối, cao ít nhất 44 và chữ ít nhất 13. */
    [nut, nut2, m.tai.querySelector('[data-hsphieu="HD-1"]')].forEach(function (x, i) {
      var c = parseFloat(x.style.fontSize), cao = parseFloat(x.style.minHeight);
      dung('nut ' + i + ' chu ' + x.style.fontSize + ', cao ' + x.style.minHeight, c >= 13 && cao >= 44);
    });
    m.g.hsTaoChon['HD-2'] = { con_no: 300000, so_tien: 300000, ten_ncc: 'NCC B' };
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hsgd="HD-2"]').click();
    for (var j = 0; j < 10; j++) await new Promise(function (r) { setTimeout(r, 0); });
    dung('giao dich da noi o hoa don khac co canh bao', hop[1].ds.filter(function (x) { return x.value === 'FT2'; })[0].phu.indexOf('ĐÃ NỐI Ở HOÁ ĐƠN HD-1') >= 0);
    hop[1].fn({ value: 'FT2' });
    dung('chan noi lan hai: ' + tin.join('|'), tin.some(function (t) { return t.indexOf('đã nối vào hoá đơn HD-1') >= 0; }));
    dung('HD-2 khong bi noi', !m.g.hsGdCua['HD-2']);
    m.g.scrHoSoTTView = async function () {};
    m.tai.getElementById('hsLuu').click();
    for (var k = 0; k < 10; k++) await new Promise(function (r) { setTimeout(r, 0); });
    var tao = m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.tao'; });
    bang('goi lap ho so mot lan', tao.length, 1);
    var ds = JSON.parse(tao[0].ts.hoa_don);
    bang('HD-1 mang ma giao dich', ds.filter(function (x) { return x.hoa_don === 'HD-1'; })[0].ma_giao_dich, 'FT2');
    bang('HD-2 khong mang', ds.filter(function (x) { return x.hoa_don === 'HD-2'; })[0].ma_giao_dich, undefined);
    m.g.hsGdCua = { 'HD-1': { ma_giao_dich: 'FT2' } };
    m.g.hsTaoChon = { 'HD-1': { con_no: 500000, so_tien: 500000 } };
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hstick="HD-1"]').click();
    await choVeLai(m);
    dung('bo tick thi go lien ket', !m.g.hsGdCua['HD-1']);
  });

  await caAsync('v642 Codex #545 vong 1: nguoi ung chua gan tai khoan quy tam ung (danh sach doan) thi khong doc sao ke tai khoan nguoi khac, noi ro can lam gi', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      tkHoan: { tk: [{ ma: 'ACB-KHAC', ngan_hang: 'ACB', nguoi: 'NCC-1', nhan: 'ACB · 9' }], doan: 1 },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC A', con_no: 500000, co_the_chi: 500000 }], tong: 500000 },
      sepay: function () { return { ngan_hang: 'ACB', rows: [{ ma_giao_dich: 'FTK', ngay: '2026-11-01', so_tien: 500000 }] }; } }));
    var tin = [], hop = [];
    m.g.baoTin = function (t) { tin.push(String(t)); };
    m.g.sheet = function (t, ds) { hop.push(ds); };
    m.g.hsTaoLoai = 'Hoan ung HD';
    m.g.hsTaoNguoiUng = 'NCC-9';
    m.g.hsTaoChon = { 'HD-1': { con_no: 500000, so_tien: 500000 } };
    await m.g.scrHoSoTTTao();
    m.tai.querySelector('[data-hsgd="HD-1"]').click();
    for (var i = 0; i < 10; i++) await new Promise(function (r) { setTimeout(r, 0); });
    bang('khong doc sao ke', m.goiApi.filter(function (x) { return x.duong === 'vagabond.ho_so_tt.sepay_ocb'; }).length, 0);
    bang('khong mo bang chon', hop.length, 0);
    dung('noi ro: ' + tin.join('|'), tin.some(function (t) { return t.indexOf('chưa gắn tài khoản') >= 0; }));
  });

  await caAsync('v642 Codex #545 vong 3: mo lai ban nhap ho so hoan ung (co nguoi ung, chua co danh sach tai khoan trong bo nho): may nap lai tai khoan, giu tai khoan da chon va giao dich da noi, Noi sao ke van doc sao ke', async function () {
    var m = dungMan(canhChi({ nccChon: NCC_NO,
      tkHoan: { tk: [{ ma: 'MB-NHV', ngan_hang: 'MB', nguoi: 'NCC-9', nhan: 'MB · 123' }, { ma: 'ACB-NHV', ngan_hang: 'ACB', nguoi: 'NCC-9', nhan: 'ACB · 9' }], doan: 0 },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC A', con_no: 500000, co_the_chi: 500000 }], tong: 500000 },
      sepay: function () { return { ngan_hang: 'MB', rows: [{ ma_giao_dich: 'FT2', ngay: '2026-11-01', so_tien: 500000 }] }; } }));
    var tin = [], hop = [];
    m.g.baoTin = function (t) { tin.push(String(t)); };
    m.g.sheet = function (t, ds) { hop.push(ds); };
    /* Dung dung trang thai ma dong khai ban nhap (48-ban-soan-do.js) dat lai: co nguoi ung, tkCua, tk da chon, giao dich da noi; hsTkDs la bo nho tam KHONG nam trong ban nhap. */
    m.g.hsTaoLoai = 'Hoan ung HD'; m.g.hsTaoNguoiUng = 'NCC-9'; m.g.hsTkCua = 'NCC-9'; m.g.hsTkHoan = 'ACB-NHV'; m.g.hsTkDs = null;
    m.g.hsTaoChon = { 'HD-1': { con_no: 500000, so_tien: 500000 } };
    m.g.hsGdCua = { 'HD-1': { ma_giao_dich: 'FT2', ngay: '2026-11-01', so_tien: 500000, ngan_hang: 'MB' } };
    await m.g.scrHoSoTTTao();
    dung('nap lai danh sach tai khoan', m.goiApi.some(function (x) { return x.duong === 'vagabond.ho_so_tt.ds_tk_hoan_ung'; }));
    bang('giu tai khoan da chon', m.g.hsTkHoan, 'ACB-NHV');
    bang('giu giao dich da noi', (m.g.hsGdCua['HD-1'] || {}).ma_giao_dich, 'FT2');
    m.tai.querySelector('[data-hsgd="HD-1"]').click();
    for (var i = 0; i < 10; i++) await new Promise(function (r) { setTimeout(r, 0); });
    dung('khong bao nham chua co tai khoan: ' + tin.join('|'), !tin.some(function (t) { return t.indexOf('chưa khai tài khoản') >= 0; }));
    dung('doc sao ke tai khoan nguoi ung', m.goiApi.some(function (x) { return x.duong === 'vagabond.ho_so_tt.sepay_ocb'; }) && hop.length === 1);
  });

  await caAsync('APP247: ke toan FIN van thay nut can coc o ca hai man', async function () {
    var m = dungMan(canhChi({ vai: ['Accounts User'], nccChon: NCC_NO,
      supplier: { 'NCC-1': { supplier_name: 'NCC thử' } },
      hoaDon: { rows: [{ hoa_don: 'HD-1', ncc: 'NCC-1', ten_ncc: 'NCC thử',
        con_no: 1000000, co_the_chi: 1000000 }] } }));
    m.g.hsTaoNcc = 'NCC-1'; m.g.hsTaoLoai = 'NCC';
    await m.g.scrHoSoTTTao();
    dung('man APP co nut', !!m.tai.getElementById('hsCanCoc'));
    dung('man APP kế toán không có lời nhắc thừa', !m.tai.getElementById('hsCanCocNhac'));
    m.g.huCpThue = 'Chi phi hop le'; m.g.huNguoi = 'NCC-1'; m.g.huTkChi = '11211 - VGB';
    await m.g.scrChiCongTyTao();
    dung('man chi cong ty co nut', !!m.tai.getElementById('huCanCoc'));
    dung('man chi cong ty kế toán không có lời nhắc thừa', !m.tai.getElementById('huCanCocNhac'));
  });

}

/* Moi ca co han gio. Khong co han thi mot ca treo (vi du hop chon hien ra ma
   khong ai bam) se lam ca tien trinh thoat lang le voi ma 0, tuc la HONG ma
   bao XANH. Da vap dung cai do khi thu lam hong canh danh muc rong. */
var HAN_GIO_MS = 5000;

async function caAsync(ten, ham) {
  try {
    var dongHo;
    await Promise.race([
      ham(),
      new Promise(function (_, hong) {
        dongHo = setTimeout(function () {
          hong(new Error('Ca treo qua ' + HAN_GIO_MS + 'ms. Thuong la dang cho ' +
            'mot lua chon ma khong ai bam, hoac mot loi hua khong bao gio xong.'));
        }, HAN_GIO_MS);
      }),
    ]);
    clearTimeout(dongHo);
    ket.dat++;
  } catch (e) {
    ket.hong++;
    ket.loi.push(ten + '\n         ' + (e && e.stack ? e.stack.split('\n').slice(0,4).join('\n         ') : String(e)));
  }
}

chayHet().then(function () {
  console.log('Bo ca kiem HANH VI man ho so thanh toan');
  ket.loi.forEach(function (d) { console.log('  HONG  ' + d); });
  console.log('');
  console.log(ket.dat + ' ca dat, ' + ket.hong + ' ca hong, tong ' + (ket.dat + ket.hong) + ' ca.');
  process.exit(ket.hong ? 1 : 0);
}, function (e) {
  console.log('VO KHUNG: ' + (e && e.stack ? e.stack : e));
  process.exit(1);
});
