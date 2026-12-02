
import html

import streamlit as st


# ==========================================
# OTT 브랜드 컬러
# ==========================================

PROVIDER_COLORS = {
    "Netflix": "#E50914",
    "TVING": "#FF153C",
    "Wavve": "#326BFF",
    "Watcha": "#FF3D71",
    "Disney+": "#6699FF",
}


# ==========================================
# 구독 상품명 한글 매핑
# ==========================================

PLAN_NAME_KO = {
    "Ad-supported Standard": "광고형 스탠다드",
    "Basic": "베이직",
    "Standard": "스탠다드",
    "Premium": "프리미엄",
    "Slim": "슬림",
}

BUNDLE_NAME_KO = {
    "TVING × Wavve Double Ad-supported Standard": (
        "TVING × Wavve 더블",
        "광고형 스탠다드",
    ),
    "TVING × Wavve Double Slim": (
        "TVING × Wavve 더블",
        "슬림",
    ),
    "TVING × Wavve Double Basic": (
        "TVING × Wavve 더블",
        "베이직",
    ),
    "TVING × Wavve Double Standard": (
        "TVING × Wavve 더블",
        "스탠다드",
    ),
    "TVING × Wavve Double Premium": (
        "TVING × Wavve 더블",
        "프리미엄",
    ),
    "Disney+ × TVING Bundle": (
        "Disney+ × TVING",
        "스탠다드",
    ),
    "Disney+ × TVING × Wavve Bundle": (
        "Disney+ × TVING × Wavve",
        "스탠다드",
    ),
}


def get_plan_name_ko(plan_name):
    return PLAN_NAME_KO.get(plan_name, plan_name)


# ==========================================
# OTT 브랜드 카드
# ==========================================


def render_provider_badges(providers):

    badges = []

    for provider in sorted(providers):

        color = PROVIDER_COLORS.get(
            provider, "#B68AFF"
        )

        badges.append(
            f'<div class="ott-provider-badge" '
            f'style="color:{color}">'
            f'{html.escape(provider)}</div>'
        )

    separator = (
        '<span class="ott-provider-plus">+</span>'
    )

    st.html(
        '<div class="ott-provider-row">'
        + separator.join(badges)
        + '</div>'
    )


# ==========================================
# 구독 상품 상세 정보
# ==========================================


def render_plan_details(rec):

    plans = rec.candidate.candidate.details
    rows = []

    for plan in plans:

        features = []

        if plan.is_bundle:

            name, tier = BUNDLE_NAME_KO.get(
                plan.plan_name,
                (plan.plan_name, ""),
            )

            if tier:
                features.append(tier)

            features.append("결합 상품")

        else:

            name = plan.provider

            features.append(
                get_plan_name_ko(plan.plan_name)
            )

            features.append("단독 상품")

        if plan.simultaneous_streams is not None:
            features.append(
                f"동시 시청 {plan.simultaneous_streams}대"
            )

        if plan.max_quality:
            features.append(
                f"최대 화질 {plan.max_quality}"
            )

        included_html = ""

        if plan.is_bundle and plan.included_plans:

            included = " + ".join(
                f"{item.provider} "
                f"{get_plan_name_ko(item.plan_name)}"
                for item in plan.included_plans
            )

            included_html = (
                '<div class="ott-plan-included">'
                f'{html.escape(included)}</div>'
            )

        rows.append(
            '<div class="ott-plan-row">'
                '<div class="ott-plan-info">'
                    '<div class="ott-plan-name">'
                    f'{html.escape(name)}</div>'
                    '<div class="ott-plan-meta">'
                    f'{html.escape(" · ".join(features))}'
                    '</div>'
                    f'{included_html}'
                '</div>'
                '<div class="ott-plan-price">'
                f'{plan.price:,}원</div>'
            '</div>'
        )

    st.html(
        '<div class="ott-plan-list">'
        '<div class="ott-plan-heading">'
        '구독 상품 상세 정보</div>'
        + "".join(rows)
        + '</div>'
    )


# ==========================================
# 균형형 메인 추천 카드
# ==========================================


def render_main_recommendation(rec, budget):

    with st.container(key="main_recommendation"):

        st.html(
            '<div class="ott-main-heading">'
            '♛ 균형형 추천 조합</div>'
        )

        provider_col, _, price_col = st.columns(
            [3, 0.5, 2],
            gap="medium",
        )

        with provider_col:

            render_provider_badges(rec.providers)

            st.caption(
                "비용과 취향 충족도의 균형을 "
                "고려한 추천 조합입니다."
            )

        with price_col:

            ad_label = (
                "광고 포함 요금제"
                if rec.has_ads
                else "광고 없는 요금제"
            )

            st.html(
                '<div class="ott-main-price-label">'
                '월 예상 구독료</div>'
                '<div class="ott-main-price">'
                f'{rec.total_price:,}원</div>'
                '<div class="ott-main-price-meta">'
                f'<br>{ad_label}</div>'
            )

        render_plan_details(rec)


# ==========================================
# 핵심 분석 지표
# ==========================================


def render_summary_metrics(rec, budget):

    budget_usage = rec.total_price / budget if budget else 0
    remaining_budget = budget - rec.total_price
    remaining_ratio = remaining_budget / budget if budget else 0

    metrics = [
        (
            "취향 충족도",
            f"{rec.preference_coverage:.2%}",
            float(rec.preference_coverage),
            "취향 관련 콘텐츠의 가중 충족 비율",
        ),
        (
            "예산 사용률",
            f"{budget_usage:.1%}",
            float(budget_usage),
            f"설정 예산 {budget:,}원",
        ),
        (
            "이용 가능 OTT",
            f"{len(rec.providers)}개",
            None,
            " · ".join(sorted(rec.providers)),
        ),
        (
            "월 예산 잔액",
            f"{remaining_budget:,}원",
            None,
            f"설정 예산의 {remaining_ratio:.1%}",
        ),
    ]

    with st.container(key="summary_metrics"):
        columns = st.columns(4)

        for index, (label, value, ratio, description) in enumerate(metrics):

            progress = (
                f'<div class="result-metric-track">'
                f'<div class="result-metric-fill" '
                f'style="width:{min(100, max(0, ratio * 100))}%">'
                f'</div></div>'
                if ratio is not None
                else '<div class="result-metric-spacer"></div>'
            )

            with columns[index]:
                st.html(
                    f'<div class="result-metric-card">'
                    f'<div class="result-metric-label">{html.escape(label)}</div>'
                    f'<div class="result-metric-value">{html.escape(value)}</div>'
                    f'{progress}'
                    f'<div class="result-metric-description">'
                    f'{html.escape(description)}</div>'
                    f'</div>'
                )


# ==========================================
# 대안 추천 카드
# ==========================================


def render_alternative_card(label, rec, balanced):

    same_candidate = (
        rec.candidate == balanced.candidate
    )

    with st.container(key=f"alternative_{label}"):

        st.subheader(label)

        render_provider_badges(rec.providers)

        price_col, coverage_col = st.columns(2)

        with price_col:

            st.metric(
                "월 구독료",
                f"{rec.total_price:,}원",
            )

        with coverage_col:

            st.metric(
                "취향 충족도",
                f"{rec.preference_coverage:.2%}",
            )

        st.progress(
            float(rec.preference_coverage)
        )

        st.caption(
            "광고 포함 요금제"
            if rec.has_ads
            else "광고 없는 요금제"
        )

        render_plan_details(rec)

        if same_candidate:

            st.caption(
                "※ 균형형 추천과 동일한 조합입니다."
            )
