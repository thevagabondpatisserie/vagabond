/* Dữ liệu giả dùng chung cho ca hành vi và ảnh 390px, không đọc site thật. */
'use strict';
function tao(n) {
  const cau={phien_ban:1,da_soan:1,giam_doc:true,trang_thai:'Đề xuất, chưa áp dụng',chu:'Quyền hiện tại của mọi người giữ nguyên.',chua_thu:'Chưa thu được: các ô trong đề xuất chưa có cửa máy chủ để thu quyền. Bản này chỉ xem trước, chưa áp dụng.',
    cap:[{ma:'nhan_vien',ten:'Nhân viên'},{ma:'ql_bo_phan',ten:'Quản lý bộ phận'},{ma:'ql_diem',ten:'Quản lý điểm bán'},{ma:'ql_nhan_su',ten:'Quản lý nhân sự'}],
    bo_phan:[{ma:'Bếp thử',ten:'Bếp thử'},{ma:'Quầy thử',ten:'Quầy thử'}],
    phan_he:[{ma:'SX',ten:'Sản xuất'},{ma:'BH',ten:'Bán hàng'},{ma:'MKT',ten:'Marketing'},{ma:'TC',ten:'Tài chính'},{ma:'NS',ten:'Nhân sự'}],
    o:[{ma:'KIT',ten:'Bảng bếp hôm nay',phan_he:'SX'},{ma:'POS',ten:'Bán tại quầy',phan_he:'BH'},{ma:'CRMCD',ten:'Chiến dịch',phan_he:'MKT'},{ma:'BRIEF',ten:'Brief thiết kế',phan_he:'MKT',theo_nguoi:true},{ma:'TCTQ',ten:'Tổng quan tài chính',phan_he:'TC',theo_nguoi:true,bao_ve:true},{ma:'NSCC',ten:'Chấm công',phan_he:'NS',chung:true}],
    dong:[{bo_phan:'Bếp thử',cap:'nhan_vien',ma_o:'KIT'}]};
  const nguoi=Array.from({length:n},(_,i)=>({user:'b1-'+i+'@example.invalid',ten:'Nhân viên thử '+String(i+1).padStart(2,'0'),bo_phan:i%3===0?'':'Bếp thử',chua_bo_phan:i%3===0,them:i%3===1?['POS']:[],bot:i%3===2?['CRMCD']:[],cho_xem:i%3===1?1:0}));
  const nv=nguoi.map((x,i)=>({k:'HSTHU'+i,ho_ten:x.ten,bo_phan:x.bo_phan,ten_bo_phan:x.bo_phan,ho_so:'HSTHU'+i,nhan_vien:'NVTHU'+i,nhom:'chinh_thuc',ngay_vao:'2026-12-01',chu:'Chính thức',xem_ho_so:1}));
  const p={user:'b1-0@example.invalid',ten:'Nhân viên thử 01',bo_phan:'Bếp thử',cap:'nhan_vien',phien_ban:1,da_soan:1,sua_duoc:true,tu_sua:false,kiem_nhiem:[],ngoai_le:[{ma_o:'POS',cach:'Thêm',ly_do:'Giữ như hiện nay',ten_nguoi_cap:'Người phụ trách thử',luc_cap:'2026-12-28 08:00:00',may_soan:1,cho_xem:1}]};
  const du_lieu={
    'vagabond.quyen_bo_phan.xem':{message:cau},
    'vagabond.quyen_bo_phan.xem_truoc':{message:{phien_ban:1,da_soan:1,nguoi}},
    'vagabond.quyen_bo_phan.xem_nguoi':{message:p},
    'vagabond.quyen_bo_phan.soan_de_xuat':{message:{phien_ban:1,da_soan:1}},
    'vagabond.quyen_bo_phan.luu_bo_phan':{message:{phien_ban:2,da_soan:1}},
    'vagabond.quyen_bo_phan.luu_nguoi':{message:{phien_ban:2,da_soan:1}},
    'vagabond.bao_cao_ns.cai_dat_tong_quan':{message:{tinh:{}}},
    'vagabond.thu_viec.nhan_vien':{message:{dong:nv,hom_nay:'2026-12-28',chuyen_ho_so:0}},
    'vagabond.cham_cong.ds_nguoi':{message:[]},
    'vagabond.bo_phan_ns.ds':{message:{bo_phan:[{ma:'Bếp thử',ten:'Bếp thử',dung:1,chuc_danh:[]}],nguoi:[]}},
    'vagabond.cham_cong.cai_dat_xem':{message:{cd:{bo_phan:{},ca:[],diem:[],quyen:{}},ds_bo_phan:[{ma:'Bếp thử',ten:'Bếp thử'}],ban:'2026-12-28'}}};
  for (const [cu, moi] of [
    ['vagabond.quyen_bo_phan.xem', 'vagabond.quyen_bo_phan.xem_nscdc'],
    ['vagabond.quyen_bo_phan.xem', 'vagabond.quyen_bo_phan.xem_nsnv'],
    ['vagabond.quyen_bo_phan.xem_nguoi', 'vagabond.quyen_bo_phan.xem_nguoi_nsnv'],
    ['vagabond.cham_cong.ds_nguoi', 'vagabond.cham_cong.ds_nguoi_nscdc'],
    ['vagabond.cham_cong.ds_nguoi', 'vagabond.cham_cong.ds_nguoi_nsq'],
    ['vagabond.cham_cong.cai_dat_xem', 'vagabond.cham_cong.cai_dat_xem_nsq'],
    ['vagabond.bo_phan_ns.ds', 'vagabond.bo_phan_ns.ds_nscdc']
  ]) du_lieu[moi] = du_lieu[cu];
  return {cau,nguoi,nv,p,du_lieu};
}
module.exports={tao};
