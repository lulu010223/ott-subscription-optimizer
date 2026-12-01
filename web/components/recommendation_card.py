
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
# OTT 브랜드 카드
# ==========================================


def render_provider_badges(providers):

    badges = []

    for provider in sorted(providers):

        color = PROVIDER_COLORS.get(
            provider, "#B68AFF"
        )

        safe_name = html.escape(provider)

        badges.append(
            f'<div style="'
            f'background:#080810;'
            f'border:1px solid #353343;'
            f'border-radius:10px;'
            f'padding:18px 24px;'
            f'color:{color};'
            f'font-size:26px;'
            f'font-weight:800;'
            f'text-align:center;'
            f'flex:1;'
            f'">{safe_name}</div>'
        )

    separator = (
        '<span style="'
        'color:#9147FF;'
        'font-size:24px;'
        'font-weight:700;'
        '">+</span>'
    )

    html_content = (
        '<div style="'
        'display:flex;'
        'align-items:center;'
        'flex-wrap:wrap;'
        'gap:12px;'
        'margin:12px 0;'
        '">'
        + separator.join(badges)
        + '</div>'
    )

    st.html(html_content)


# ==========================================
# 구독 상품 상세 정보
# ==========================================

def render_plan_details(rec):

    plans = rec.candidate.candidate.details

    for plan in plans:

        with st.container(border=True):

            name_col, price_col = st.columns(
                [3, 1]
            )

            with name_col:

                if plan.is_bundle:

                    st.markdown(
                        f"**{plan.plan_name}**"
                    )

                    st.caption("결합 구독 상품")

                else:

                    st.markdown(
                        f"**{plan.provider} · "
                        f"{plan.plan_name}**"
                    )

                st.caption(
                    "광고 포함"
                    if plan.ads
                    else "광고 없음"
                )

            with price_col:

                st.markdown(
                    f"**{plan.price:,}원**"
                )

            if plan.is_bundle:

                for included in plan.included_plans:

                    st.caption(
                        f"· {included.provider} — "
                        f"{included.plan_name}"
                    )

            features = []

            if plan.simultaneous_streams is not None:

                features.append(
                    f"동시 시청 "
                    f"{plan.simultaneous_streams}대"
                )

            if plan.max_quality:

                features.append(
                    f"최대 화질 {plan.max_quality}"
                )

            if features:

                st.caption(" · ".join(features))


# ==========================================
# 균형형 메인 추천 카드
# ==========================================

def render_main_recommendation(rec, budget):

    with st.container(border=True):

        st.markdown(
            """
            <div style="
                color:#B68AFF;
                font-weight:700;
                font-size:18px;
            ">
                ♛ 균형형 추천 조합
            </div>
            """,
            unsafe_allow_html=True,
        )

        provider_col, price_col = st.columns(
            [3, 2]
        )

        with provider_col:

            render_provider_badges(
                rec.providers
            )

            st.caption(
                "비용과 취향 충족도의 균형을 "
                "고려한 추천 조합입니다."
            )

        with price_col:

            st.caption("월 예상 구독료")

            st.markdown(
                f"""
                <div style="
                    color:#B68AFF;
                    font-size:38px;
                    font-weight:800;
                ">
                    {rec.total_price:,}원
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.caption(
                f"월 예산 잔액 "
                f"{budget - rec.total_price:,}원"
            )

            st.caption(
                "광고 포함 요금제"
                if rec.has_ads
                else "광고 없는 요금제"
            )

        st.divider()

        st.markdown("**추천 구독 상품 상세 정보**")

        render_plan_details(rec)


# ==========================================
# 핵심 분석 지표
# ==========================================

def render_summary_metrics(rec, budget):

    # 핵심 지표 계산

    budget_usage = (
        rec.total_price / budget
        if budget > 0
        else 0.0
    )

    remaining_budget = (
        budget - rec.total_price
    )

    remaining_ratio = (
        remaining_budget / budget
        if budget > 0
        else 0.0
    )

    columns = st.columns(4)

    # 1. 취향 충족도

    with columns[0]:

        with st.container(border=True):

            st.metric(
                "취향 충족도",
                f"{rec.preference_coverage:.2%}",
                help=(
                    "취향 관련 콘텐츠의 가중치 중 "
                    "추천 OTT 조합에서 시청 가능한 "
                    "콘텐츠의 가중치 비율입니다."
                ),
            )

            st.progress(
                float(rec.preference_coverage)
            )

            st.caption(
                "취향 관련 콘텐츠 충족도"
            )

    # 2. 예산 사용률

    with columns[1]:

        with st.container(border=True):

            st.metric(
                "예산 사용률",
                f"{budget_usage:.1%}",
            )

            st.progress(
                min(
                    1.0,
                    max(0.0, float(budget_usage))
                )
            )

            st.caption(
                f"설정 예산 {budget:,}원"
            )

    # 3. 이용 가능 OTT

    with columns[2]:

        with st.container(border=True):

            st.metric(
                "이용 가능 OTT",
                f"{len(rec.providers)}개",
            )

            st.caption(
                " · ".join(sorted(rec.providers))
            )

    # 4. 월 예산 잔액

    with columns[3]:

        with st.container(border=True):

            st.metric(
                "월 예산 잔액",
                f"{remaining_budget:,}원",
            )

            st.caption(
                f"설정 예산의 {remaining_ratio:.1%}"
            )


# ==========================================
# 대안 추천 카드
# ==========================================

def render_alternative_card(
    label,
    rec,
    balanced,
):

    marginal = rec.marginal_analysis

    same_candidate = (
        rec.candidate == balanced.candidate
    )

    with st.container(border=True):

        st.subheader(label)

        render_provider_badges(rec.providers)

        st.metric(
            "월 구독료",
            f"{rec.total_price:,}원",
        )

        st.metric(
            "취향 충족도",
            f"{rec.preference_coverage:.2%}",
        )

        st.progress(
            float(rec.preference_coverage)
        )

        st.caption(
            "광고 포함"
            if rec.has_ads
            else "광고 없음"
        )

        st.divider()

        if same_candidate:

            st.info(
                "균형형 추천과 동일한 조합입니다."
            )

        else:

            st.caption("균형형 대비 변화량")

            cost_col, coverage_col = st.columns(2)

            with cost_col:

                st.metric(
                    "월 비용 변화",
                    f"{marginal.marginal_cost:+,}원",
                )

            with coverage_col:

                st.metric(
                    "취향 충족도 변화",
                    f"{marginal.marginal_coverage_pp:+.2f}%p",
                )

            if marginal.marginal_efficiency is not None:

                st.caption(
                    "추가 1,000원당 취향 충족도 변화: "
                    f"{marginal.marginal_efficiency:.2f}%p"
                )

        with st.expander("구독 상품 상세 보기"):

            render_plan_details(rec)
