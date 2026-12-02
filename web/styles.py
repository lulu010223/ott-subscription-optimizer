
import streamlit as st


def apply_global_styles():

    st.markdown(
        """
        <style>

        /* =====================================
           1. Design Tokens
        ===================================== */

        :root {
            --ott-primary: #9147FF;
            --ott-primary-hover: #7C35E8;
            --ott-accent: #B68AFF;

            --ott-background: #0E0E14;
            --ott-surface: #191922;
            --ott-border: #2D2D3B;

            --ott-text: #F4F4F8;
            --ott-muted: #A5A5B5;

            --ott-success: #36A269;
            --ott-warning: #E5B454;

            --ott-radius-sm: 8px;
            --ott-radius-md: 12px;
            --ott-radius-lg: 16px;
        }


        /* =====================================
           2. Page Layout
        ===================================== */

        .stApp {
            background-color: var(--ott-background);
            color: var(--ott-text);
        }

        .block-container {
            max-width: 1440px;
            padding-top: 2.5rem;
            padding-bottom: 2.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }


        /* =====================================
           3. Typography
        ===================================== */

        h1, h2, h3 {
            letter-spacing: -0.035em;
            line-height: 1.35;
        }

        h1 {
            font-weight: 750;
        }

        h2, h3 {
            font-weight: 650;
        }

        div[data-testid="stCaptionContainer"] {
            color: var(--ott-muted);
        }


        /* =====================================
           4. Cards and Containers
        ===================================== */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: var(--ott-radius-lg);
        }

        div[data-testid="stVerticalBlockBorderWrapper"]
        > div {
            border-radius: var(--ott-radius-lg);
        }

        div[data-testid="stVerticalBlockBorderWrapper"]
        > div[style*="border"] {
            border-color: var(--ott-border);
        }

        hr {
            border-color: var(--ott-border);
            opacity: 0.7;
        }


        /* =====================================
           5. Content Posters
        ===================================== */

        div[data-testid="stImage"] img {
            border-radius: var(--ott-radius-md);
            aspect-ratio: 2 / 3;
            object-fit: cover;
            width: 100%;

            transition:
                filter 0.2s ease,
                opacity 0.2s ease;
        }

        div[data-testid="stImage"] img:hover {
            filter: brightness(1.08);
        }


        /* =====================================
           6. Buttons
        ===================================== */

        div[data-testid="stButton"] button {
            border-radius: var(--ott-radius-md);
            min-height: 44px;
            font-weight: 600;

            transition:
                background-color 0.18s ease,
                border-color 0.18s ease,
                box-shadow 0.18s ease,
                transform 0.18s ease;
        }

        button[data-testid="stBaseButton-primary"] {
            background-color: var(--ott-primary);
            border-color: var(--ott-primary);
            color: #FFFFFF;
        }

        button[data-testid="stBaseButton-primary"]
        :not(:disabled) {
            color: inherit;
        }

        button[data-testid="stBaseButton-primary"]
        :hover {
            color: #FFFFFF;
        }

        button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {
            background-color: var(--ott-primary-hover);
            border-color: var(--ott-primary-hover);

            box-shadow:
                0 4px 16px rgba(145, 71, 255, 0.22);

            transform: translateY(-1px);
        }

        button[data-testid="stBaseButton-secondary"] {
            border-color: var(--ott-border);
        }

        button[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {
            border-color: var(--ott-accent);
            color: var(--ott-accent);
        }

        div[data-testid="stButton"] button:disabled {
            opacity: 0.45;
            cursor: not-allowed;
            box-shadow: none;
        }

        div[data-testid="stButton"] button:focus-visible {
            outline: 2px solid var(--ott-accent);
            outline-offset: 3px;
        }


        /* =====================================
           7. Input Components
        ===================================== */

        div[data-testid="stTextInput"] input {
            min-height: 44px;
        }

        div[data-testid="stTextInput"]
        div[data-baseweb="input"] {
            border-radius: var(--ott-radius-md);
        }

        div[data-testid="stTextInput"]
        div[data-baseweb="input"]:focus-within {
            border-color: var(--ott-primary);
        }

        div[data-testid="stPills"] button {
            border-radius: 999px;
            transition: background-color 0.18s ease;
        }


        /* =====================================
           8. Metrics and Progress
        ===================================== */

        div[data-testid="stMetricValue"] {
            font-weight: 700;
            letter-spacing: -0.04em;
        }

        div[data-testid="stProgress"]
        div[role="progressbar"] {
            border-radius: 999px;
        }


        /* =====================================
           9. Alerts
        ===================================== */

        div[data-testid="stAlert"] {
            border-radius: var(--ott-radius-md);
        }


        /* =====================================
           10. Responsive Layout
        ===================================== */

        @media (max-width: 768px) {

            .block-container {
                padding-top: 1.5rem;
                padding-bottom: 1.5rem;
                padding-left: 1rem;
                padding-right: 1rem;
            }

            h1 {
                font-size: 1.8rem !important;
            }

            h2 {
                font-size: 1.4rem !important;
            }

            h3 {
                font-size: 1.15rem !important;
            }
        }


        /* =====================================
           11. Accessibility
        ===================================== */

        @media (prefers-reduced-motion: reduce) {

            div[data-testid="stButton"] button,
            div[data-testid="stImage"] img,
            div[data-testid="stPills"] button {
                transition: none !important;
                transform: none !important;
            }
        }

        
        /* ==========================================
        선호 장르 및 구독 조건
        ========================================== */

        .st-key-subscription_form
        [data-testid="stHorizontalBlock"] {
            align-items: stretch;
        }

        .st-key-subscription_form
        [data-testid="stColumn"] {
            display: flex;
            flex-direction: column;
        }

        .st-key-subscription_form
        [data-testid="stColumn"] > div {
            flex: 1;
        }

        .st-key-genre_section,
        .st-key-subscription_section {
            height: 100%;
            min-height: 270px;
        }

        /* 카드 내부 여백 */

        .st-key-genre_section
        [data-testid="stVerticalBlock"],
        .st-key-subscription_section
        [data-testid="stVerticalBlock"] {
            gap: 0.5rem;
        }

        /* 장르 선택 버튼 */

        .st-key-genre_section
        [data-testid="stButtonGroup"]
        [role="group"] {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 7px;
            width: 100%;
        }

        .st-key-genre_section
        [data-testid="stButtonGroup"] button {
            width: 100%;
            min-height: 36px;
            padding: 5px 4px;
            border-radius: 8px;
            font-size: 12px;
            white-space: normal;
        }

        /* 예산 설정 영역 */

        .st-key-budget_section {
            background: var(--ott-surface, #191922);
            border: 1px solid var(--ott-border, #2D2D3B);
            border-radius: 10px;
            padding: 12px;
        }

        .st-key-budget_section
        [data-testid="stVerticalBlock"] {
            gap: 0.2rem;
        }

        .budget-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
            font-weight: 600;
        }

        .budget-heading strong {
            color: var(--ott-accent, #B68AFF);
            font-size: 18px;
            font-weight: 700;
        }

        .budget-range {
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: var(--ott-muted, #A5A5B5);
        }

        .st-key-subscription_section hr {
            margin: 0.4rem 0;
        }

        /* 작은 화면 대응 */

        @media (max-width: 768px) {

            .st-key-genre_section,
            .st-key-subscription_section {
                height: auto;
                min-height: 0;
            }

            .st-key-genre_section
            [data-testid="stButtonGroup"]
            [role="group"] {
                grid-template-columns: repeat(3, minmax(0, 1fr));
            }
        }

        
        /* ==========================================
        12. Compact UI
        ========================================== */

        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 1.8rem;
            padding-left: 1.5rem;
            padding-right: 1.5rem;
        }

        h1 {
            font-size: 2rem !important;
        }

        h2 {
            font-size: 1.5rem !important;
        }

        h3 {
            font-size: 1.1rem !important;
        }

        div[data-testid="stCaptionContainer"] p {
            font-size: 12px;
            line-height: 1.45;
        }

        div[data-testid="stButton"] button {
            min-height: 38px;
            padding: 5px 12px;
        }

        div[data-testid="stButton"] button p {
            font-size: 14px;
        }

        div[data-testid="stTextInput"] input {
            min-height: 36px;
            font-size: 13px;
        }


        /* ==========================================
        13. Content Search
        ========================================== */

        .st-key-content_search_section
        [data-testid="stVerticalBlock"] {
            gap: 0.5rem;
        }

        .st-key-content_search_section hr {
            margin: 0.5rem 0;
        }

        .st-key-content_search_section
        [data-testid="stSegmentedControl"] button {
            min-height: 32px;
            padding: 4px 18px;
            font-size: 13px;
        }


        /* ==========================================
        14. Content Poster Cards
        ========================================== */

        .st-key-content_poster_grid
        [data-testid="stHorizontalBlock"] {
            gap: 0.65rem;
            align-items: flex-start;
        }

        .st-key-content_poster_grid
        [data-testid="stVerticalBlock"] {
            gap: 0.35rem;
        }

        .st-key-content_poster_grid
        [data-testid="stImage"] img {
            aspect-ratio: 2 / 3;
            object-fit: cover;
            border-radius: 8px;
            width: 100%;
        }

        .poster-placeholder {
            aspect-ratio: 2 / 3;
            width: 100%;
            background: var(--ott-surface);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--ott-muted);
            font-size: 12px;
        }

        /* 제목을 항상 두 줄 높이로 유지 */

        .content-title {
            font-size: 13px;
            font-weight: 600;
            line-height: 18px;

            height: 36px;
            min-height: 36px;
            max-height: 36px;

            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;

            overflow: hidden;
            overflow-wrap: anywhere;

            color: var(--ott-text);
        }

        .content-metadata {
            font-size: 11px;
            line-height: 16px;
            height: 16px;
            color: var(--ott-muted);
            margin-top: 3px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        /* 선택 버튼 높이 통일 */

        .st-key-content_poster_grid
        [data-testid="stButton"] button {
            height: 36px;
            min-height: 36px;
            padding: 4px 6px;
            border-radius: 8px;
            margin-top: 10px;
        }

        .st-key-content_poster_grid
        [data-testid="stButton"] button p {
            font-size: 12px;
        }


        /* ==========================================
        15. Selected Content Tags
        ========================================== */

        .selection-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 6px;
            font-size: 14px;
            line-height: 1.4;
        }

        .selection-heading strong {
            font-weight: 600;
        }

        .selection-complete {
            color: var(--ott-success);
            font-size: 12px;
        }

        .selection-pending {
            color: var(--ott-muted);
            font-size: 12px;
        }

        .st-key-selected_content_tags
        [data-testid="stButton"] button {
            background: #24242F;
            border: 1px solid transparent;
            border-radius: 8px;
            min-height: 28px;
            padding: 3px 9px;
            max-width: 100%;
        }

        .st-key-selected_content_tags
        [data-testid="stButton"] button p {
            font-size: 12px;
            font-weight: 500;
            overflow-wrap: anywhere;
        }

        .st-key-selected_content_tags
        [data-testid="stButton"] button:hover {
            border-color: var(--ott-accent);
            background: var(--ott-surface);
        }


        /* ==========================================
        16. Genre and Subscription Cards
        ========================================== */

        .st-key-genre_section,
        .st-key-subscription_section {
            min-height: 270px;
        }

        .st-key-genre_section
        [data-testid="stButtonGroup"] button {
            min-height: 38px;
            padding: 6px 4px;
            font-size: 13px;
        }

        .st-key-budget_section {
            padding: 8px 10px;
        }

        .st-key-budget_section
        [data-testid="stVerticalBlock"] {
            gap: 0.1rem;
        }

        .budget-heading strong {
            font-size: 17px;
        }

        .st-key-subscription_section hr {
            margin: 0.25rem 0;
        }


        /* ==========================================
        17. Compact Responsive Layout
        ========================================== */

        @media (max-width: 768px) {

            .block-container {
                padding: 1.5rem 1rem;
            }

            h1 {
                font-size: 1.6rem !important;
            }

            h2 {
                font-size: 1.3rem !important;
            }

            h3 {
                font-size: 1rem !important;
            }

            .st-key-content_poster_grid
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
            }

            .st-key-content_poster_grid
            [data-testid="stColumn"] {
                flex: 0 0 calc(50% - 0.65rem) !important;
                width: calc(50% - 0.65rem) !important;
                min-width: 0 !important;
            }

            .st-key-genre_section,
            .st-key-subscription_section {
                height: auto;
                min-height: 0;
            }
        }


        /* ==========================================
        18. Layout Alignment Fix
        ========================================== */

        /* 콘텐츠 카드 내부 여백 확보 */

        .st-key-content_poster_grid
        [data-testid="stVerticalBlock"] {
            gap: 8px !important;
        }

        .content-title {
            font-size: 13px;
            line-height: 18px;
            height: 36px;
            min-height: 36px;
            max-height: 36px;
        }

        .content-metadata {
            font-size: 11px;
            line-height: 18px;
            height: auto;
            min-height: 18px;
            margin-top: 4px;
            margin-bottom: 6px;
        }

        .st-key-content_poster_grid
        [data-testid="stButton"] {
            margin-top: 4px;
        }


        /* 선택한 콘텐츠 영역 */

        .st-key-selected_contents_section
        [data-testid="stVerticalBlock"] {
            gap: 10px !important;
        }

        .selection-heading {
            min-height: 22px;
            line-height: 22px;
            margin-bottom: 6px;
        }

        .st-key-selected_content_tags {
            margin-top: 4px;
            margin-bottom: 4px;
        }

        .st-key-selected_content_tags
        [data-testid="stButton"] button {
            min-height: 30px;
            padding: 4px 10px;
        }


        /* 장르 버튼 균일한 그리드 배치 */

        .st-key-genre_section
        [data-testid="stButtonGroup"] {
            width: 100%;
        }

        .st-key-genre_section
        [data-testid="stButtonGroup"] [role="group"],
        .st-key-genre_section
        [data-testid="stButtonGroup"] div:has(> button) {
            display: grid !important;
            grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
            gap: 8px !important;
            width: 100% !important;
        }

        .st-key-genre_section
        [data-testid="stButtonGroup"] button {
            width: 100% !important;
            min-width: 0 !important;
            height: 38px !important;
            min-height: 38px !important;
            padding: 4px 6px !important;
            border-radius: 8px;
            font-size: 13px;
            white-space: normal;
            justify-content: center;
        }

        .st-key-genre_section
        [data-testid="stButtonGroup"] button p {
            font-size: 13px;
            line-height: 1.2;
            text-align: center;
        }


        /* 예산 설정 영역 */

        .st-key-budget_section {
            padding: 12px 14px !important;
            box-sizing: border-box;
        }

        .st-key-budget_section
        [data-testid="stVerticalBlock"] {
            gap: 8px !important;
        }

        .budget-heading {
            min-height: 22px;
            margin-bottom: 6px;
        }

        .st-key-budget_section
        [data-testid="stSlider"] {
            padding-top: 10px;
            padding-bottom: 6px;
        }

        .budget-range {
            line-height: 18px;
            min-height: 18px;
            margin-top: 4px;
            margin-bottom: 2px;
        }


        /* 하단 두 카드 높이 및 여백 */

        .st-key-subscription_form
        [data-testid="stHorizontalBlock"] {
            align-items: stretch !important;
        }

        .st-key-genre_section,
        .st-key-subscription_section {
            min-height: 300px;
            height: 100%;
            box-sizing: border-box;
        }

        .st-key-genre_section
        [data-testid="stVerticalBlock"],
        .st-key-subscription_section
        [data-testid="stVerticalBlock"] {
            gap: 10px;
        }

        .st-key-subscription_section hr {
            margin: 8px 0;
        }


        /* 모바일 대응 */

        @media (max-width: 768px) {

            .st-key-genre_section,
            .st-key-subscription_section {
                min-height: 0;
                height: auto;
            }

            .st-key-genre_section
            [data-testid="stButtonGroup"] [role="group"],
            .st-key-genre_section
            [data-testid="stButtonGroup"] div:has(> button) {
                grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            }
        }


        /* ==========================================
        19. Typography and Budget Refinement
        ========================================== */

        /* 전체 제목 및 설명 */

        h1 {
            font-size: 34px !important;
        }

        h2 {
            font-size: 25px !important;
        }

        h3 {
            font-size: 19px !important;
        }

        div[data-testid="stCaptionContainer"] p {
            font-size: 13px;
            line-height: 1.5;
        }

        /* 검색창 */

        div[data-testid="stTextInput"] input {
            font-size: 14px;
        }

        /* 콘텐츠 카드 */

        .content-title {
            font-size: 14px;
            line-height: 20px;
            height: 40px;
            min-height: 40px;
            max-height: 40px;
        }

        .content-metadata {
            font-size: 12px;
            line-height: 18px;
            min-height: 18px;
            padding-bottom: 10px;
        }

        .st-key-content_poster_grid
        [data-testid="stButton"] button p {
            font-size: 13px;
        }

        /* 선택한 콘텐츠 */

        .selection-heading {
            font-size: 15px;
            line-height: 24px;
            min-height: 24px;
            padding-bottom: 5px;
            padding-top: 5px;
        }

        .selection-complete,
        .selection-pending {
            font-size: 13px;
        }

        .st-key-selected_content_tags
        [data-testid="stButton"] button p {
            font-size: 13px;
        }

        /* 콘텐츠 유형 필터 */

        .st-key-content_search_section
        [data-testid="stSegmentedControl"] button p {
            font-size: 14px;
        }

        /* 장르 선택 버튼 */

        .st-key-genre_section
        [data-testid="stButtonGroup"] button,
        .st-key-genre_section
        [data-testid="stButtonGroup"] button p {
            font-size: 14px;
            line-height: 1.3;
        }

        /* 예산 설정 영역 */

        .budget-heading {
            font-size: 15px;
            line-height: 24px;
            min-height: 24px;
        }

        .budget-heading strong {
            font-size: 18px;
        }

        .st-key-budget_section {
            padding: 12px 14px 16px !important;
        }

        .st-key-budget_section
        [data-testid="stSlider"] {
            padding-top: 8px;
            padding-bottom: 4px;
        }

        /* 모바일 대응 */

        @media (max-width: 768px) {

            h1 {
                font-size: 27px !important;
            }

            h2 {
                font-size: 22px !important;
            }

            h3 {
                font-size: 17px !important;
            }

            .st-key-genre_section
            [data-testid="stButtonGroup"] button,
            .st-key-genre_section
            [data-testid="stButtonGroup"] button p {
                font-size: 12px;
            }
        }


        /* ==========================================
        20. Header and Step Indicator
        ========================================== */

        .ott-header {
            display: grid;
            grid-template-columns:
                minmax(0, 1fr)
                minmax(280px, 1.15fr)
                minmax(0, 1fr);

            align-items: center;
            column-gap: 20px;

            width: 100%;
            padding: 4px 0 16px;
            margin-bottom: 4px;

            border-bottom: 1px solid var(--ott-border);
            box-sizing: border-box;
        }


        /* 서비스 로고 */

        .ott-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            min-width: 0;
        }

        .ott-brand-icon {
            width: 32px;
            height: 32px;
            flex-shrink: 0;
            color: var(--ott-primary);
        }

        .ott-brand-text {
            display: flex;
            flex-direction: column;
            gap: 2px;
            min-width: 0;
        }

        .ott-brand-name {
            font-size: 23px;
            font-weight: 750;
            line-height: 1.2;
            letter-spacing: -0.6px;
            color: var(--ott-text);
        }

        .ott-brand-caption {
            font-size: 11px;
            line-height: 1.5;
            color: var(--ott-muted);
        }


        /* 진행 단계 */

        .ott-stepper {
            display: flex;
            align-items: flex-start;
            justify-content: center;

            width: 100%;
            max-width: 380px;
            margin: 0 auto;
        }

        .ott-step {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 6px;

            flex: 0 0 64px;
        }

        .ott-step-circle {
            display: flex;
            align-items: center;
            justify-content: center;

            width: 30px;
            height: 30px;
            border-radius: 50%;

            background: var(--ott-surface);
            border: 1px solid var(--ott-border);

            font-size: 13px;
            font-weight: 600;
            line-height: 1;

            color: var(--ott-muted);
            box-sizing: border-box;
        }

        .ott-step-label {
            font-size: 12px;
            line-height: 1.4;
            font-weight: 500;
            white-space: nowrap;
            color: var(--ott-muted);
        }


        /* 현재 진행 단계 */

        .ott-step.active .ott-step-circle {
            background: var(--ott-primary);
            border-color: var(--ott-primary);
            color: #FFFFFF;

            box-shadow:
                0 0 12px rgba(145, 71, 255, 0.25);
        }

        .ott-step.active .ott-step-label {
            color: var(--ott-accent);
            font-weight: 700;
        }


        /* 완료된 단계 */

        .ott-step.completed .ott-step-circle {
            background: var(--ott-primary);
            border-color: var(--ott-primary);
            color: #FFFFFF;
        }

        .ott-step.completed .ott-step-label {
            color: var(--ott-accent);
        }


        /* 단계 연결선 */

        .ott-step-line {
            flex: 1;
            min-width: 12px;
            height: 2px;

            margin-top: 14px;
            border-radius: 999px;

            background: var(--ott-border);
        }

        .ott-step-line.completed {
            background: var(--ott-primary);
        }


        /* 취향 입력 페이지 제목 */

        .ott-preference-hero {
            text-align: center;
            padding: 10px 0 14px;
        }

        .ott-preference-hero h1 {
            margin: 0 !important;
            padding: 0 !important;

            font-size: 34px !important;
            line-height: 1.35;
            font-weight: 750;
        }

        .ott-preference-hero h1 span {
            color: var(--ott-primary);
        }

        .ott-preference-hero p {
            margin: 6px 0 0 !important;

            font-size: 15px;
            line-height: 1.5;
            color: var(--ott-muted);
        }


        /* 태블릿 및 모바일 대응 */

        @media (max-width: 900px) {

            .ott-header {
                grid-template-columns: 1fr;
                row-gap: 18px;
                padding-bottom: 14px;
            }

            .ott-header-spacer {
                display: none;
            }

            .ott-brand {
                justify-content: center;
            }

            .ott-stepper {
                max-width: 340px;
            }
        }

        @media (max-width: 768px) {

            .ott-brand-name {
                font-size: 21px;
            }

            .ott-brand-icon {
                width: 28px;
                height: 28px;
            }

            .ott-preference-hero {
                padding: 6px 0 10px;
            }

            .ott-preference-hero h1 {
                font-size: 27px !important;
            }

            .ott-preference-hero p {
                font-size: 13px;
            }
        }

        
        
        /* ==========================================
           21. Recommendation Result Layout
        ========================================== */

        .ott-result-eyebrow {
            margin-top: 4px !important;
            font-size: 12px !important;
        }

        .ott-result-title {
            font-size: 30px !important;
            line-height: 1.35;
            padding-top: 8px !important;
            padding-bottom: 8px !important;
        }

        /* 메인 추천 카드 */

        .st-key-main_recommendation {
            background: #191622;
            border-radius: 12px;
        }

        .st-key-main_recommendation
        [data-testid="stVerticalBlock"] {
            gap: 8px;
        }

        .st-key-main_recommendation
        [data-testid="stExpander"] {
            margin-top: 4px;
        }

        /* 핵심 분석 지표 */

        .result-metric-card {
            display: flex;
            flex-direction: column;
            gap: 7px;

            min-height: 132px;
            height: 100%;
            padding: 14px 16px;

            border: 1px solid var(--ott-border);
            border-radius: 12px;
            box-sizing: border-box;
        }

        .result-metric-label {
            font-size: 14px;
            font-weight: 600;
            line-height: 20px;
        }

        .result-metric-value {
            font-size: clamp(21px, 2vw, 28px);
            font-weight: 750;
            line-height: 1.3;
            color: var(--ott-accent);
            overflow-wrap: anywhere;
        }

        .result-metric-track {
            height: 6px;
            background: #302D3C;
            border-radius: 999px;
            overflow: hidden;
        }

        .result-metric-fill {
            height: 100%;
            background: var(--ott-primary);
            border-radius: 999px;
        }

        .result-metric-spacer {
            height: 6px;
        }

        .result-metric-description {
            font-size: 12px;
            line-height: 18px;
            color: var(--ott-muted);
        }

        /* 추천 콘텐츠 */

        .st-key-recommended_contents_section
        [data-testid="stHorizontalBlock"] {
            gap: 12px;
            align-items: flex-start;
        }

        .st-key-recommended_contents_section
        [data-testid="stImage"] img {
            aspect-ratio: 2 / 3;
            object-fit: cover;
            border-radius: 8px;
        }

        .st-key-recommended_contents_section
        [data-testid="stColumn"] {
            min-width: 0;
        }

        .result-content-info {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .result-content-title {
            font-size: 14px;
            font-weight: 650;
            line-height: 20px;
            height: 40px;

            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;

            overflow: hidden;
            overflow-wrap: anywhere;
        }

        .result-content-meta,
        .result-content-genre {
            font-size: 12px;
            line-height: 18px;
            color: var(--ott-muted);
        }

        .result-content-provider {
            font-size: 12px;
            font-weight: 600;
            line-height: 18px;
            color: var(--ott-accent);
        }

        .result-content-meta,
        .result-content-genre,
        .result-content-provider {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        /* 대안 추천 카드 */

        [class*="st-key-alternative_"]
        [data-testid="stMetricValue"] {
            font-size: 25px;
            line-height: 1.3;
        }

        [class*="st-key-alternative_"]
        [data-testid="stVerticalBlock"] {
            gap: 8px;
        }

        [class*="st-key-alternative_"] hr {
            margin: 6px 0;
        }

        /* 작은 화면 대응 */

        @media (max-width: 768px) {

            .ott-result-title {
                font-size: 25px !important;
            }

            .st-key-summary_metrics
            [data-testid="stHorizontalBlock"],
            .st-key-recommended_contents_section
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
            }

            .st-key-summary_metrics
            [data-testid="stColumn"],
            .st-key-recommended_contents_section
            [data-testid="stColumn"] {
                flex: 0 0 calc(50% - 8px) !important;
                width: calc(50% - 8px) !important;
                min-width: 0 !important;
            }

            .result-metric-card {
                padding: 12px;
            }
        }


        
        /* ==========================================
           22. Recommendation Card Refinement
        ========================================== */

        /* OTT 브랜드 표시 */

        .ott-provider-row {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
            margin: 4px 0 8px;
        }

        .ott-provider-badge {
            flex: 1 1 75px;
            min-width: 0;
            padding: 9px 12px;
            background: #080810;
            border-radius: 8px;
            font-size: 20px;
            font-weight: 800;
            line-height: 1.5;
            text-align: center;
            overflow-wrap: anywhere;
        }

        .ott-provider-plus {
            color: var(--ott-primary);
            font-size: 16px;
            font-weight: 700;
        }

        /* 균형형 추천 */

        .st-key-main_recommendation {
            background: transparent;
        }

        .ott-main-heading {
            color: var(--ott-accent);
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .ott-main-price-label {
            color: var(--ott-muted);
            font-size: 13px;
            line-height: 20px;
        }

        .ott-main-price {
            color: var(--ott-accent);
            font-size: 30px;
            font-weight: 800;
            line-height: 1.35;
        }

        .ott-main-price-meta {
            color: var(--ott-muted);
            font-size: 12px;
            line-height: 1.6;
            margin-top: 4px;
        }

        /* 구독 상품 상세 리스트 */

        .ott-plan-list {
            margin-top: 8px;
            padding-top: 12px;
            border-top: 1px solid var(--ott-border);
        }

        .ott-plan-heading {
            font-size: 14px;
            font-weight: 650;
            color: var(--ott-text);
            margin-bottom: 5px;
        }

        .ott-plan-row {
            display: grid;
            grid-template-columns: minmax(0, 1fr) auto;
            align-items: start;
            gap: 12px;
            padding: 10px 0;
        }

        .ott-plan-row + .ott-plan-row {
            border-top: 1px solid var(--ott-border);
        }

        .ott-plan-name {
            font-size: 14px;
            font-weight: 650;
            line-height: 1.5;
            overflow-wrap: anywhere;
        }

        .ott-plan-price {
            font-size: 15px;
            font-weight: 700;
            line-height: 1.5;
            white-space: nowrap;
            text-align: right;
        }

        .ott-plan-meta,
        .ott-plan-included {
            font-size: 12px;
            color: var(--ott-muted);
            line-height: 1.5;
            margin-top: 3px;
            overflow-wrap: anywhere;
        }

        /* 장르 분석 */

        .st-key-genre_analysis_card
        [data-testid="stVerticalBlock"] {
            gap: 8px;
        }

        .ott-genre-legend {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .ott-legend-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            font-size: 12px;
            line-height: 1.4;
        }

        .ott-legend-name {
            display: flex;
            align-items: center;
            gap: 6px;
            min-width: 0;
            overflow-wrap: anywhere;
        }

        .ott-legend-dot {
            display: inline-block;
            width: 9px;
            height: 9px;
            flex-shrink: 0;
            border-radius: 3px;
        }

        .ott-legend-value {
            color: #D6C4F5;
            font-weight: 600;
            white-space: nowrap;
        }

        /* 메인 추천 카드 배경 강조 */

        [data-testid="stColumn"]:has(
            .st-key-main_recommendation
        ) {
            background: #191622;
            border-radius: 12px;
        }

        /* 작은 화면 대응 */

        @media (max-width: 768px) {

            .ott-provider-badge {
                font-size: 17px;
                padding: 8px;
            }

            .ott-main-price {
                font-size: 26px;
            }

            .ott-plan-name {
                font-size: 13px;
            }

            .ott-plan-price {
                font-size: 14px;
            }

            .ott-plan-row {
                gap: 8px;
            }
        }

        
        /* ==========================================
           23. Detailed Analysis Page
        ========================================== */

        /* 페이지 제목 */

        .ott-analysis-hero {
            text-align: center;
            padding: 10px 0 16px;
        }

        .ott-analysis-hero h1 {
            margin: 0 !important;
            padding: 0 !important;
            font-size: 30px !important;
            font-weight: 750;
            line-height: 1.4;
            letter-spacing: -0.035em;
        }

        .ott-analysis-hero h1 span {
            color: var(--ott-primary);
        }

        .ott-analysis-hero p {
            margin: 8px 0 0 !important;
            color: var(--ott-muted);
            font-size: 14px;
            line-height: 1.5;
        }


        /* AI 분석 리포트 헤더 */

        .ott-ai-report-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
            padding: 4px 0 8px;
        }

        .ott-ai-report-title {
            font-size: 20px;
            font-weight: 700;
            color: var(--ott-text);
            line-height: 1.4;
        }

        .ott-ai-sparkle {
            color: var(--ott-accent);
            font-size: 23px;
            margin-right: 4px;
        }

        .ott-ai-model-label {
            background: rgba(145, 71, 255, 0.10);
            color: var(--ott-accent);
            border: 1px solid rgba(145, 71, 255, 0.20);
            border-radius: 8px;
            padding: 5px 10px;
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
        }


        /* AI 분석 영역 내부 여백 */

        .st-key-ai_report_section
        [data-testid="stVerticalBlock"] {
            gap: 12px;
        }


        /* 분석 카드 */

        .ott-analysis-card {
            background: var(--ott-surface);
            border: 1px solid var(--ott-border);
            border-radius: var(--ott-radius-md);
            padding: 18px 20px;
            height: 100%;
            box-sizing: border-box;
        }

        .ott-analysis-card-featured {
            background: #191622;
            border-color: rgba(145, 71, 255, 0.35);
        }


        /* 상단 분석 카드 높이 정렬 */

        .st-key-ai_analysis_top
        [data-testid="stHorizontalBlock"] {
            align-items: stretch;
        }

        .st-key-ai_analysis_top
        [data-testid="stColumn"] {
            display: flex;
            flex-direction: column;
            min-width: 0;
        }

        .st-key-ai_analysis_top
        [data-testid="stColumn"] > div {
            flex: 1;
        }

        .st-key-ai_analysis_top
        [data-testid="stVerticalBlock"],
        .st-key-ai_analysis_top
        [data-testid="stElementContainer"],
        .st-key-ai_analysis_top
        [data-testid="stHtml"] {
            height: 100%;
        }


        /* 분석 카드 제목 */

        .ott-analysis-card-heading {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 14px;
        }

        .ott-analysis-number {
            display: inline-flex;
            justify-content: center;
            align-items: center;

            width: 30px;
            height: 30px;
            flex-shrink: 0;

            border-radius: 50%;
            background: var(--ott-primary);
            color: #FFFFFF;

            font-size: 12px;
            font-weight: 700;
        }

        .ott-analysis-card-title {
            font-size: 16px;
            font-weight: 650;
            line-height: 1.5;
            color: var(--ott-text);
        }


        /* AI 분석 본문 */

        .ott-analysis-card-content {
            color: var(--ott-text);
            font-size: 14px;
            line-height: 1.9;
            font-weight: 400;

            white-space: pre-wrap;
            overflow-wrap: anywhere;
            word-break: keep-all;
        }


        /* AI 분석 유의사항 */

        .ott-ai-disclaimer {
            color: var(--ott-muted);
            font-size: 12px;
            line-height: 1.6;
            padding: 2px 0 8px;
        }


        /* 추천 조합 비교 영역 */

        .st-key-detailed_comparison_section {
            background: var(--ott-surface);
            border-radius: var(--ott-radius-md);
        }

        .st-key-detailed_comparison_section
        [data-testid="stVerticalBlock"] {
            gap: 10px;
        }

        .st-key-detailed_comparison_section h2,
        .st-key-detailed_comparison_section h3 {
            padding-top: 4px !important;
            padding-bottom: 6px !important;
        }


        /* 모바일 대응 */

        @media (max-width: 768px) {

            .ott-analysis-hero {
                padding: 6px 0 12px;
            }

            .ott-analysis-hero h1 {
                font-size: 24px !important;
            }

            .ott-analysis-hero p {
                font-size: 13px;
            }

            .ott-ai-report-title {
                font-size: 17px;
            }

            .ott-ai-model-label {
                font-size: 11px;
            }

            .ott-analysis-card {
                padding: 14px 16px;
                height: auto;
            }

            .ott-analysis-card-title {
                font-size: 15px;
            }

            .ott-analysis-card-content {
                font-size: 13px;
                line-height: 1.8;
            }

            .st-key-ai_analysis_top
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
            }

            .st-key-ai_analysis_top
            [data-testid="stColumn"] {
                flex: 1 1 100% !important;
                width: 100% !important;
                min-width: 0 !important;
            }

            .st-key-ai_analysis_top
            [data-testid="stVerticalBlock"],
            .st-key-ai_analysis_top
            [data-testid="stElementContainer"],
            .st-key-ai_analysis_top
            [data-testid="stHtml"] {
                height: auto;
            }
        }

                /* ==========================================
           24. Comparison Charts
        ========================================== */

        .st-key-comparison_cost_section,
        .st-key-comparison_coverage_section {
            background: var(--ott-surface);
            border-radius: var(--ott-radius-md);
        }

        .st-key-comparison_cost_section
        [data-testid="stVerticalBlock"],
        .st-key-comparison_coverage_section
        [data-testid="stVerticalBlock"] {
            gap: 4px;
        }

        .st-key-comparison_cost_section
        [data-testid="stMarkdownContainer"] p,
        .st-key-comparison_coverage_section
        [data-testid="stMarkdownContainer"] p {
            margin-bottom: 0 !important;
        }

        .st-key-comparison_cost_section
        [data-testid="stPlotlyChart"],
        .st-key-comparison_coverage_section
        [data-testid="stPlotlyChart"] {
            margin-top: 0 !important;
            margin-bottom: 0 !important;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
