
# 🎬 OTT Picker

사용자 취향 기반 최적 OTT 구독 조합 추천 서비스

[서비스 바로가기](https://ott-picker-z6l7otz7wa-du.a.run.app)

## 📌 Project Overview

OTT Picker는 사용자의 콘텐츠 취향과 월 구독 예산을 기반으로 최적의 OTT 구독 조합을 추천하는 의사결정 지원 시스템입니다.

여러 OTT 플랫폼의 콘텐츠 제공 현황과 구독 요금제를 분석하고, 콘텐츠 임베딩 기반 취향 분석 및 다목적 최적화 알고리즘을 활용하여 비용 대비 효율적인 구독 조합을 제공합니다.

## ✨ Key Features

- **사용자 취향 분석**: 선호 콘텐츠 및 장르 기반 사용자 취향 벡터 생성
- **맞춤형 구독 추천**: 월 예산, 광고 허용 여부, 결합 상품을 고려한 OTT 조합 추천
- **다목적 최적화**: 구독 비용과 취향 충족률을 고려한 3가지 유형의 추천
  - 절약형: 비용 절감 중심
  - 균형형: 비용과 취향 충족률의 균형
  - 취향 극대화형: 취향 충족률 최대화
- **데이터 시각화**: 추천 조합별 비용, 취향 충족률 및 장르 분포 비교
- **AI 분석 리포트**: Gemini 기반 사용자 취향 분석, 추천 근거 및 구독 전략 제공

## 🛠 Tech Stack

| Category | Technologies |
| --- | --- |
| Language | Python |
| Web Framework | Streamlit |
| Data Analysis | NumPy, Pandas, PyArrow |
| Visualization | Plotly |
| Data Source | TMDB API |
| Database & Storage | BigQuery, Cloud Storage |
| AI | Vertex AI, Gemini 3.1 Flash-Lite |
| Infrastructure | Google Cloud Run |
| Build & Deployment | Docker, Cloud Build, Artifact Registry |
| Testing | Pytest |
| Version Control | Git, GitHub |

## 🏗 System Architecture

```mermaid
flowchart TD
    A[TMDB API] --> B[Data Collection & Preprocessing]
    B --> C[Cloud Storage]
    C --> D[(BigQuery)]
    D --> E[Recommendation Engine]
    F[User Preference & Budget] --> G[Streamlit Web App]
    G --> E
    E --> H[OTT Recommendation]
    H --> G
    G <--> I[Vertex AI - Gemini]
    J[Cloud Build] --> K[Artifact Registry]
    K --> L[Cloud Run]
    L --- G
```

## 🧠 Recommendation Algorithm

1. **User Preference Modeling**  
   선택 콘텐츠의 장르 및 키워드 빈도를 기반으로 가중치를 계산하고, Weighted Centroid 방식으로 사용자 취향 벡터를 생성합니다.

2. **Content Similarity Analysis**  
   Cosine Similarity를 활용하여 사용자 취향 벡터와 콘텐츠 임베딩 간 유사도를 계산합니다.

3. **Preference Scoring**  
   유사도 상위 10%(P90)의 콘텐츠를 추출하고 취향 점수를 산정합니다.

4. **Candidate Generation & Evaluation**  
   사용자의 예산 및 구독 조건을 충족하는 OTT 조합을 생성하고, 구독 비용과 가중 취향 충족률을 계산합니다.

5. **Multi-objective Optimization**  
   Pareto Optimization과 Ideal Point 기법을 활용하여 비용과 취향 충족률을 고려한 추천 결과를 도출합니다.

## 📊 Dataset & Results

| Item | Result |
| --- | ---: |
| 분석 콘텐츠 | 33,859개 |
| 콘텐츠 임베딩 차원 | 768 |
| OTT 플랫폼 | 5개 |
| 개별 구독 상품 | 16개 |
| 결합 구독 상품 | 7개 |
| 선택 가능 장르 | 16개 |
| 민감도 분석 실험 | 45건 |
| 실험 내 후보 조합 평가 | 10,485건 |


## 📂 Project Structure

```text
ott-subscription-optimizer/
├── app.py
├── web/                  # 웹 서비스 및 UI
│   ├── components/
│   ├── views/
│   └── services/
├── recommendation/       # 추천 알고리즘
├── experiments/          # 추천 성능 및 민감도 분석
├── .streamlit/           # Streamlit 설정
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── requirements-data.txt
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12
- Google Cloud SDK
- BigQuery 및 Vertex AI 접근 권한

### Installation

```bash
git clone https://github.com/lulu010223/ott-subscription-optimizer.git
cd ott-subscription-optimizer

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### Google Cloud Authentication

```bash
gcloud auth application-default login
```

### Run Application

```bash
streamlit run app.py
```

### Run Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

로컬 실행 시 프로젝트에서 사용하는 BigQuery 데이터셋 및 Vertex AI에 대한 접근 권한이 필요합니다.

## 🎥 Supported OTT Platforms

- Netflix
- Disney+
- TVING
- Wavve
- Watcha


