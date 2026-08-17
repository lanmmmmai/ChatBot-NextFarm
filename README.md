# ChatBot NextFarm

Chatbot cho nen tang nong nghiep thong minh NextFarm. Xem [SPEC.md](SPEC.md) de
biet boi canh va pham vi; xem [docs/SPEC-review.md](docs/SPEC-review.md) de biet
nhung cho SPEC.md lech so voi de bai goc (PDF).

## Hai bai toan chinh

- **Bai toan A** — chong bot tra loi sai / bia dat: RAG tren kho tri thuc nong hoc
  tieng Viet, co trich dan nguon, co co che "khong biet thi noi khong biet".
- **Bai toan B** — noi chatbot vao du lieu IoT thoi gian thuc cua tung vuon,
  kem phan quyen va luong xac nhan cho lenh dieu khien thiet bi.

## Trang thai

| Phan | Trang thai |
|---|---|
| Crawler tai lieu ky thuat canh tac (Bai toan A, buoc 1) | Dang lam — nhanh `feature/data-crawler` |
| Chunking + embedding + vector DB | Chua bat dau |
| Tang tich hop du lieu IoT (Bai toan B) | Chua bat dau — chua co API that, se dung mock |
| Bo eval do do chinh xac / ty le bia | Chua bat dau |

## Cau truc

```
crawler/        Thu thap tai lieu ky thuat canh tac tu nguon nha nuoc
docs/           Tai lieu de bai va ghi chu doi chieu
SPEC.md         Tom tat de bai NextFarm
```
