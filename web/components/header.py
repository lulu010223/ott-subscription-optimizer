
import streamlit as st


def render_header(current_step=1):

    steps = [
        "취향 입력",
        "추천 결과",
        "상세 분석",
    ]

    step_elements = []

    for index, label in enumerate(steps, start=1):

        if index < current_step:
            status = "completed"
            indicator = "✓"

        elif index == current_step:
            status = "active"
            indicator = str(index)

        else:
            status = "pending"
            indicator = str(index)

        current_attr = (
            'aria-current="step"'
            if index == current_step
            else ""
        )

        step_elements.append(
            f'<div class="ott-step {status}" '
            f'{current_attr}>'
            f'<div class="ott-step-circle">'
            f'{indicator}</div>'
            f'<div class="ott-step-label">'
            f'{label}</div>'
            f'</div>'
        )

        if index < len(steps):

            line_status = (
                "completed"
                if index < current_step
                else "pending"
            )

            step_elements.append(
                f'<div class="ott-step-line '
                f'{line_status}"></div>'
            )

    steps_html = "".join(step_elements)

    st.html(
        f"""
        <div class="ott-header">

            <div class="ott-brand">

                <svg
                    class="ott-brand-icon"
                    viewBox="0 0 36 36"
                    fill="none"
                    aria-hidden="true"
                >
                    <path
                        d="M9 5 Q6 3 5 8
                           L3 29 Q3 33 8 30
                           L30 18 Q34 16 29 13 Z"
                        stroke="currentColor"
                        stroke-width="4"
                        stroke-linejoin="round"
                    />
                </svg>

                <div class="ott-brand-text">
                    <div class="ott-brand-name">
                        OTT Picker
                    </div>
                    <div class="ott-brand-caption">
                        당신의 취향에, 가장 합리적인 선택을
                    </div>
                </div>

            </div>

            <div
                class="ott-stepper"
                aria-label="추천 진행 단계"
            >
                {steps_html}
            </div>

            <div class="ott-header-spacer"></div>

        </div>
        """
    )
