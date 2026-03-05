# Sales-Dashboard-Pro

실무형 예시 구조로 분리한 수출입 대시보드 프로젝트입니다.

## 구성
- `generate_data.py`: 마스터/거래원장 CSV 생성
- `app.py`: Streamlit 대시보드 (요약/분석/원장 탭)
- `data/`: 생성 데이터 저장 폴더

## 실행 방법
```bash
cd "c:\Users\dhalf\OneDrive\바탕 화면\오미란\Sales-Dashboard-Pro"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python generate_data.py
streamlit run app.py
```

## 데이터 파일
- `data/item_master.csv`
- `data/country_master.csv`
- `data/transactions.csv`
