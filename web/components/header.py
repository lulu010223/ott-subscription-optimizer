import streamlit as st


def render_header(current_step=1):

    st.title("▷ OTT Picker")
    st.caption("당신의 취향에, 가장 합리적인 선택을")

    st.divider()

    steps = [
        "① 취향 입력",
        "② 추천 결과",
        "③ 상세 분석",
    ]

    step_elements = []

    for index, label in enumerate(steps, start=1):

        color = (
            "#9147FF"
            if index == current_step
            else "#777787"
        )

        weight = (
            "bold"
            if index == current_step
            else "normal"
        )

        step_elements.append(
            f'<span style="color:{color}; '
            f'font-weight:{weight};">{label}</span>'
        )

    step_html = " &nbsp; ───── &nbsp; ".join(
        step_elements
    )

    st.markdown(
        f"""
        <div style="text-align:center; margin-bottom:24px;">
            {step_html}
        </div>
        """,
        unsafe_allow_html=True,
    )