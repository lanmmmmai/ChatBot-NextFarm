# Doi chieu SPEC.md voi de bai goc (De-bai-Chatbot-NextFarm.pdf)

Ghi lai de tranh hieu sai pham vi. Ban PDF goc co 4 trang, de ngay 31/07/2026,
gui cho "doi ky thuat / AI cua doi tac".

## 1. De bai goc la ban chao thau, khong phai ban dac ta de code

Muc 6 cua PDF ("Cau hoi cu the mong doi tac tra loi") hoi 6 cau: doi manh o hang
muc nao, de xuat kien truc tong the, hinh thuc hop tac (tu van / PoC / tron goi),
uoc luong thoi gian va nguon luc cho PoC, uoc luong chi phi van hanh hang thang,
va NextFarm can chuan bi san nhung gi.

**Muc 6 nay khong co trong SPEC.md.** Doc SPEC.md se tuong nhiem vu la di code ngay.

## 2. Cac diem lech khac

| Noi dung | PDF goc | SPEC.md |
|---|---|---|
| Da co RAG / kho tri thuc chua | `[can dien]` — NextFarm chua tra loi | Khang dinh "Chua co" |
| Model LLM dang dung | `[can dien]` | Bo |
| Luong hoi thoai moi thang | `[can dien]` | Bo |
| Chi phi API hien tai | `[can dien]` | Bo |
| Nghiem thu cau hoi nong hoc (chuyen gia NextFarm cham >= `[can dien]`%) | Co | Bo |
| Muc 7 "Goi y diem bat dau khi code" | **Khong co trong PDF** | Duoc them vao |
| Van cham phan (Denso) | Co ten cu the | Chi ghi "van cham phan" |

Diem dang luu y nhat: **tinh trang RAG hien tai la an so**, khong phai "chua co".
Kien truc chong bia cua Bai toan A phu thuoc vao viec NextFarm da co san gi.

## 3. Nhung thong tin con thieu, can hoi NextFarm

Tra loi cau 6 cua PDF ("NextFarm can chuan bi san nhung gi"):

- Tai lieu API cua IoT Service va IAM Service (swagger / postman)
- Token va moi truong staging de thu nghiem (khong dung production)
- Du lieu mau cho ca 7 nhom du lieu o muc 4 cua PDF
- Co che anh xa tai khoan Zalo OA <-> tai khoan NextFarm hien dang lam the nao
- Model LLM dang dung va chi phi hien tai, de co moc so sanh
- Nguong do tre trung binh coi la dat (PDF con de trong)
- Nguong % cham diem cua chuyen gia nong nghiep (PDF con de trong)
- Danh sach quy tac an toan o tang firmware ma chatbot khong duoc di vong qua
