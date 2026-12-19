import streamlit as st
import math
import re

st.set_page_config(page_title="마진율 계산기", layout="centered")

st.markdown("""
    <style>
    .block-container {
        padding-top: 0.3rem !important;
        padding-bottom: 0.4rem !important;
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
    }

    div[data-testid="stVerticalBlock"] > div {
        padding-bottom: 0.02rem !important;
        margin-bottom: 0.02rem !important;
    }

    hr {
        margin-top: 0.2rem !important;
        margin-bottom: 0.2rem !important;
    }

    h1, h2, h3, h4, h5 {
        margin-top: 0.02rem !important;
        margin-bottom: 0.05rem !important;
    }

    .stCaption {
        margin-top: 0px !important;
        margin-bottom: 0px !important;
        padding-top: 0px !important;
        padding-bottom: 2px !important;
        font-size: 11px !important;
    }

    div[data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 2px !important;
        margin-bottom: 0.02rem !important;
        margin-top: 0px !important;
    }

    div[data-testid="column"] {
        flex: 1 1 0% !important;
        min-width: 0 !important;
        padding-left: 1px !important;
        padding-right: 1px !important;
    }

    div[data-testid="column"] button {
        padding: 4px 1px !important;
        font-size: 9.5px !important;
        width: 100% !important;
        height: 48px !important;
        border-radius: 8px !important;
        white-space: nowrap !important;
    }

    div[data-testid="stRadio"] > label {
        display: none;
    }

    /* 핵심 입력창 공통: 연한 회색 박스 */
    input[aria-label*="매입가격"],
    input[aria-label*="판매가격"],
    input[aria-label*="최종 순수익"],
    input[aria-label*="ROI"] {
        background-color: #f1f5f9 !important;
        border: 1.5px solid #cbd5e1 !important;
        font-weight: 900 !important;
        font-size: 16px !important;
        letter-spacing: -0.2px !important;
        box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.04) !important;
    }

    input[aria-label*="매입가격"] {
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
    }

    input[aria-label*="판매가격"] {
        color: #2563eb !important;
        -webkit-text-fill-color: #2563eb !important;
    }

    input[aria-label*="최종 순수익"] {
        color: #16a34a !important;
        -webkit-text-fill-color: #16a34a !important;
    }

    input[aria-label*="ROI"] {
        color: #dc2626 !important;
        -webkit-text-fill-color: #dc2626 !important;
    }

    input[aria-label*="매입가격"]:focus,
    input[aria-label*="판매가격"]:focus,
    input[aria-label*="최종 순수익"]:focus,
    input[aria-label*="ROI"]:focus {
        background-color: #e2e8f0 !important;
        border: 2px solid #94a3b8 !important;
        box-shadow: 0 0 0 2px rgba(148, 163, 184, 0.20) !important;
    }

    /* 5,000원 버튼 */
    div.st-key-profit_5000 button {
        background-color: #fef3c7 !important;
        color: #92400e !important;
        border: 1px solid #fcd34d !important;
        font-weight: 900 !important;
    }

    div.st-key-profit_5000 button:hover {
        background-color: #fde68a !important;
    }

    /* 10,000원 버튼 */
    div.st-key-profit_10000 button {
        background-color: #dbeafe !important;
        color: #1e40af !important;
        border: 1px solid #93c5fd !important;
        font-weight: 900 !important;
    }

    div.st-key-profit_10000 button:hover {
        background-color: #bfdbfe !important;
    }

    /* 30% 버튼 */
    div.st-key-roi_30 button {
        background-color: #dcfce7 !important;
        color: #166534 !important;
        border: 1px solid #86efac !important;
        font-weight: 900 !important;
    }

    div.st-key-roi_30 button:hover {
        background-color: #bbf7d0 !important;
    }

    /* 50% 버튼 */
    div.st-key-roi_50 button {
        background-color: #fee2e2 !important;
        color: #991b1b !important;
        border: 1px solid #fca5a5 !important;
        font-weight: 900 !important;
    }

    div.st-key-roi_50 button:hover {
        background-color: #fecaca !important;
    }
    </style>
""", unsafe_allow_html=True)

platform_db = {
    "스마트스토어": {"cat": 3.63, "link": 3.0, "ship": 3.63},
    "쿠팡": {"cat": 11.88, "link": 0.0, "ship": 3.3},
    "11번가": {"cat": 13.0, "link": 2.0, "ship": 3.3},
    "G마켓": {"cat": 13.0, "link": 2.0, "ship": 3.3},
    "옥션": {"cat": 13.0, "link": 2.0, "ship": 3.3},
    "토스쇼핑": {"cat": 8.8, "link": 3.3, "ship": 3.3},
    "롯데ON": {"cat": None, "link": 0.0, "ship": None},
    "기타 마켓": {"cat": 11.0, "link": 2.0, "ship": 3.3}
}

# 토스쇼핑 표준 요율 (VAT 별도). 앱 수수료 칸에는 VAT 포함 값을 사용.
TOSS_PAYMENT_RATES = {
    "일반": 3.00,
    "중소3": 2.40,
    "중소2": 2.15,
    "중소1": 1.90,
    "영세": 1.60,
}
TOSS_SETTLEMENT_URL = "https://shopping-docs.toss.im/shopping-operations/order/settlement"
TOSS_PAYMENT_URL = "https://shopping-docs.toss.im/shopping-operations/shop/undefined"
LOTTE_GUIDE_URL = (
    "https://doc-pub.lotteon.com/sellerguide/attach/"
    "P6A2ECB55AFA12784E30E58A65EB0E4B4EA5F2CCD867441E3A422890C711293FF/file#page=1"
)

def _restore_lotte_fees():
    for key in ("cat_rate", "link_rate", "ship_rate"):
        st.session_state[key] = st.session_state.get(
            f"saved_lotte_{key}",
            {"cat_rate": None, "link_rate": 0.0, "ship_rate": None}[key],
        )

def save_lotte_fees():
    for key in ("cat_rate", "link_rate", "ship_rate"):
        st.session_state[f"saved_lotte_{key}"] = st.session_state[key]

def sync_toss_fees():
    grade = st.session_state.get("toss_grade", "일반")
    st.session_state.toss_saved_grade = grade
    rate = round(TOSS_PAYMENT_RATES[grade] * 1.1, 3)
    st.session_state.cat_rate = 8.8
    st.session_state.link_rate = rate
    st.session_state.ship_rate = rate

def sync_platform_fees():
    platform = st.session_state.selected_platform
    if platform == "토스쇼핑":
        st.session_state.toss_grade = st.session_state.get("toss_saved_grade", "일반")
        sync_toss_fees()
    elif platform == "롯데ON":
        _restore_lotte_fees()
    else:
        d = platform_db[platform]
        st.session_state.cat_rate = d["cat"]
        st.session_state.link_rate = d["link"]
        st.session_state.ship_rate = d["ship"]
    st.session_state.last_trigger = "price"

if "selected_platform" not in st.session_state:
    st.session_state.selected_platform = "쿠팡"
if "cat_rate" not in st.session_state:
    st.session_state.cat_rate = platform_db[st.session_state.selected_platform]["cat"]
if "link_rate" not in st.session_state:
    st.session_state.link_rate = platform_db[st.session_state.selected_platform]["link"]
if "ship_rate" not in st.session_state:
    st.session_state.ship_rate = platform_db[st.session_state.selected_platform]["ship"]

if "ui_sell_price" not in st.session_state:
    st.session_state.ui_sell_price = "0"
if "ui_net_profit" not in st.session_state:
    st.session_state.ui_net_profit = "0"
if "ui_margin_rate" not in st.session_state:
    st.session_state.ui_margin_rate = 0.0
if "last_trigger" not in st.session_state:
    st.session_state.last_trigger = "price"

if "ui_customer_shipping" not in st.session_state:
    st.session_state.ui_customer_shipping = "0"
if "ui_order_qty" not in st.session_state:
    st.session_state.ui_order_qty = 1
if "ui_buy_price" not in st.session_state:
    st.session_state.ui_buy_price = "0"
if "ui_buy_shipping" not in st.session_state:
    st.session_state.ui_buy_shipping = "3,000"
if "ui_other_cost" not in st.session_state:
    st.session_state.ui_other_cost = "500"
if "ui_seller_shipping" not in st.session_state:
    st.session_state.ui_seller_shipping = "0"
if "ui_ad_cost" not in st.session_state:
    st.session_state.ui_ad_cost = "0"
if "prev_mode" not in st.session_state:
    st.session_state.prev_mode = "📦 사입 구조"

def parse_money(value):
    cleaned = re.sub(r"[^0-9\\-]", "", str(value))
    try:
        return int(cleaned)
    except:
        return 0

def handle_price_change():
    val = parse_money(st.session_state.ui_sell_price)
    st.session_state.ui_sell_price = f"{val:,}"
    st.session_state.last_trigger = "price"

def handle_profit_change():
    val = parse_money(st.session_state.ui_net_profit)
    st.session_state.ui_net_profit = f"{val:,}"
    st.session_state.last_trigger = "profit"

def handle_margin_change():
    st.session_state.last_trigger = "margin"

def format_generic(key):
    val = parse_money(st.session_state[key])
    st.session_state[key] = f"{val:,}"

def set_profit_target(value):
    st.session_state.ui_net_profit = f"{value:,}"
    st.session_state.last_trigger = "profit"

def set_roi_target(value):
    st.session_state.ui_margin_rate = float(value)
    st.session_state.last_trigger = "margin"

st.title("📊 마진율 계산기")

top_container = st.container()

with top_container:
    col_head1, col_head2 = st.columns([1.3, 1])
    with col_head1:
        st.markdown("### 🏆 실시간 결과")
    with col_head2:
        st.selectbox(
            "쇼핑몰 선택",
            list(platform_db.keys()),
            key="selected_platform",
            label_visibility="collapsed",
            on_change=sync_platform_fees
        )

st.markdown("---")
col_mode1, col_mode2 = st.columns([1, 1.3])
with col_mode1:
    st.markdown("##### 📋 운영 형태 선택")
with col_mode2:
    mode = st.radio(
        "운영 형태 선택 라디오",
        ["📦 사입 구조", "🚚 위탁 구조"],
        horizontal=True,
        label_visibility="collapsed"
    )

if mode != st.session_state.prev_mode:
    if mode == "📦 사입 구조":
        st.session_state.ui_buy_shipping = "3,000"
        st.session_state.ui_other_cost = "500"
        st.session_state.last_trigger = "price"
    else:
        st.session_state.ui_buy_shipping = "0"
        st.session_state.ui_other_cost = "0"
        st.session_state.ui_margin_rate = 30.0
        st.session_state.last_trigger = "margin"
    st.session_state.prev_mode = mode
    st.rerun()

st.subheader("💰 배송비 및 기타 지출 설정")
st.caption("아래 금액은 모두 주문 1건 기준이에요. 매입운송비는 이 주문에 배분할 금액을 입력하세요.")
st.text_input("고객배송비 (원)", key="ui_customer_shipping", on_change=format_generic, args=("ui_customer_shipping",))
st.text_input("매입운송비 (원)", key="ui_buy_shipping", on_change=format_generic, args=("ui_buy_shipping",))
st.text_input("기타(포장, 사은품) (원)", key="ui_other_cost", on_change=format_generic, args=("ui_other_cost",))
st.text_input("판매자 택배비 (원)", key="ui_seller_shipping", on_change=format_generic, args=("ui_seller_shipping",))
st.text_input("광고비 (원)", key="ui_ad_cost", on_change=format_generic, args=("ui_ad_cost",))

st.markdown("---")
platform = st.session_state.selected_platform
if platform != "롯데ON":
    st.subheader("🛒 수수료 세부 설정")

if platform == "토스쇼핑":
    st.selectbox("토스페이 가맹점 등급", list(TOSS_PAYMENT_RATES), key="toss_grade", on_change=sync_toss_fees)
    product_rate = st.session_state.cat_rate
    payment_rate = st.session_state.link_rate
    shipping_rate = st.session_state.ship_rate
    st.write(
        f"부가세 포함 · 상품 판매 {product_rate:g}% + 결제 {payment_rate:g}%"
        f" = 상품 합계 **{product_rate + payment_rate:.3f}%** · 배송비 {shipping_rate:g}%"
    )
    st.caption(
        "일반 주문의 표준 요율이에요. 판매자 부담 쿠폰이 있다면 판매가격에 쿠폰 차감 후 금액을 넣으세요. "
        "광고 성과 주문의 판매 수수료 면제와 별도 계약 요율은 이 프리셋에 반영하지 않아요."
    )
    st.caption(f"[토스쇼핑 정산 가이드]({TOSS_SETTLEMENT_URL}) · [토스페이 결제 요율]({TOSS_PAYMENT_URL})")

elif platform == "롯데ON":
    with top_container:
        st.markdown("##### 롯데ON 수수료 (부가세 포함)")
        st.caption(
            "쇼핑몰 공통 고정 요율은 넣지 않았어요. "
            "스토어센터 → 상품등록 → 표준카테고리 → 판매수수료에서 적용 요율을 확인하세요. "
            "아래에는 부가세 포함 실공제율을 입력하고, 기본 수수료에 포함된 항목은 중복 입력하지 마세요."
        )
        st.caption(f"[롯데ON 공식 상품등록 가이드]({LOTTE_GUIDE_URL})")
        col_fee1, col_fee2, col_fee3 = st.columns(3)
        with col_fee1:
            st.number_input("판매 수수료 (%)", min_value=0.0, max_value=99.99, step=0.01, format="%.3f",
                            value=None, key="cat_rate", placeholder="요율 입력", on_change=save_lotte_fees)
        with col_fee2:
            st.number_input("추가 수수료 (%)", min_value=0.0, max_value=99.99, step=0.01, format="%.3f",
                            key="link_rate", on_change=save_lotte_fees)
        with col_fee3:
            st.number_input("배송비 수수료 (%)", min_value=0.0, max_value=100.0, step=0.01, format="%.3f",
                            value=None, key="ship_rate", placeholder="없으면 0", on_change=save_lotte_fees)
else:
    col_fee1, col_fee2, col_fee3 = st.columns(3)
    with col_fee1:
        st.number_input("카테고리 (%)", step=0.1, key="cat_rate")
    with col_fee2:
        st.number_input("연동 (%)", step=0.1, key="link_rate")
    with col_fee3:
        st.number_input("배송비 (%)", step=0.1, key="ship_rate")

vat_rate = st.number_input("부가세율 (%)", value=10, step=1)

customer_shipping = parse_money(st.session_state.get("ui_customer_shipping", "0"))
unit_buy_price = parse_money(st.session_state.get("ui_buy_price", "0"))
order_qty = int(st.session_state.ui_order_qty)
order_product_cost = unit_buy_price * order_qty
buy_shipping = parse_money(st.session_state.get("ui_buy_shipping", "0"))
other_cost = parse_money(st.session_state.get("ui_other_cost", "0"))
seller_shipping = parse_money(st.session_state.get("ui_seller_shipping", "0"))
ad_cost = parse_money(st.session_state.get("ui_ad_cost", "0"))

fee_notice = ""
if platform == "롯데ON":
    if st.session_state.cat_rate is None:
        fee_notice = "판매 수수료율을 입력하면 결과가 표시돼요."
    elif customer_shipping != 0 and st.session_state.ship_rate is None:
        fee_notice = "유료배송이면 배송비 수수료율도 입력하세요. 수수료가 없다면 0을 입력하세요."
    elif st.session_state.cat_rate + (st.session_state.link_rate or 0.0) >= 100:
        fee_notice = "판매 수수료와 추가 수수료는 합계가 100% 미만이어야 해요."

fees_ready = not fee_notice
base_fee_rate = st.session_state.cat_rate or 0.0
additional_fee_rate = st.session_state.link_rate or 0.0
product_fee_rate = base_fee_rate + additional_fee_rate
shipping_fee_rate = st.session_state.ship_rate or 0.0
order_other_cost = buy_shipping + other_cost + seller_shipping + ad_cost
total_cost = order_product_cost + order_other_cost

def fee_breakdown(sell_price):
    return (
        sell_price * base_fee_rate / 100,
        sell_price * additional_fee_rate / 100,
        customer_shipping * shipping_fee_rate / 100,
    )

def calc_forward_metrics(sell_price):
    total_sales = sell_price + customer_shipping
    platform_fee = sum(fee_breakdown(sell_price))
    settlement_amount = total_sales - platform_fee
    pre_vat = settlement_amount - total_cost
    est_vat = (pre_vat / (1 + vat_rate / 100) * (vat_rate / 100)) if pre_vat > 0 else 0
    net_profit = int(round(pre_vat - est_vat))
    margin_rate = (net_profit / total_cost * 100) if total_cost > 0 else 0.0
    return net_profit, margin_rate, settlement_amount, est_vat

def price_from_profit(target_profit):
    pre_vat = target_profit * (1 + vat_rate / 100) if target_profit > 0 else target_profit
    target_settlement = pre_vat + total_cost
    fee_denom = 1 - product_fee_rate / 100

    if fee_denom > 0:
        price = math.ceil(
            (target_settlement - customer_shipping * (1 - shipping_fee_rate / 100)) / fee_denom
        )
        return max(0, price)

    return 0

with top_container:
    unit_col, qty_col = st.columns([2, 1])
    with unit_col:
        st.text_input(
            "📦 개당 매입가격 (원)",
            key="ui_buy_price",
            on_change=format_generic,
            args=("ui_buy_price",)
        )
    with qty_col:
        st.number_input("주문 수량 (개)", min_value=1, step=1, key="ui_order_qty")
    st.caption("같은 상품을 한 주문으로 보내는 기준이에요. 상품 원가만 수량을 곱하고, 배송비와 기타비용은 주문당 한 번 반영해요.")

    st.caption("💵 주문당 목표 순수익 원터치 설정")

    profit_rows = [
        range(1000, 10001, 1000),
        range(11000, 20001, 1000),
        range(21000, 30001, 1000)
    ]

    for row in profit_rows:
        cols = st.columns(10)
        for idx, value in enumerate(row):
            with cols[idx]:
                st.button(
                    f"{value:,}",
                    key=f"profit_{value}",
                    on_click=set_profit_target,
                    args=(value,),
                    disabled=not fees_ready
                )

    st.caption("📈 목표 ROI(원가대비 수익률) 설정")

    roi_cols = st.columns(10)
    for idx, pct in enumerate(range(10, 110, 10)):
        with roi_cols[idx]:
            st.button(
                f"{pct}%",
                key=f"roi_{pct}",
                on_click=set_roi_target,
                args=(pct,),
                disabled=not fees_ready
            )

    if fees_ready:
        if total_cost <= 0 and st.session_state.last_trigger == "margin":
            st.warning("⚠️ 매입가격 또는 원가를 먼저 입력해야 목표 ROI 계산이 가능합니다!")
            st.session_state["ui_margin_rate"] = 0.0
            st.session_state.last_trigger = "price"

        if st.session_state.last_trigger == "price":
            sell_price = parse_money(st.session_state.ui_sell_price)
            net_profit, margin_rate, settlement_amount, est_vat = calc_forward_metrics(sell_price)
            st.session_state["ui_net_profit"] = f"{net_profit:,}"
            st.session_state["ui_margin_rate"] = float(margin_rate)

        elif st.session_state.last_trigger == "profit":
            target_profit = parse_money(st.session_state.ui_net_profit)
            sell_price = price_from_profit(target_profit)
            net_profit, margin_rate, settlement_amount, est_vat = calc_forward_metrics(sell_price)
            st.session_state["ui_sell_price"] = f"{sell_price:,}"
            st.session_state["ui_net_profit"] = f"{net_profit:,}"
            st.session_state["ui_margin_rate"] = float(margin_rate)

        elif st.session_state.last_trigger == "margin":
            target_margin_rate = st.session_state["ui_margin_rate"]
            target_profit = int(total_cost * (target_margin_rate / 100))
            sell_price = price_from_profit(target_profit)
            net_profit, margin_rate, settlement_amount, est_vat = calc_forward_metrics(sell_price)
            st.session_state["ui_sell_price"] = f"{sell_price:,}"
            st.session_state["ui_net_profit"] = f"{net_profit:,}"
            st.session_state["ui_margin_rate"] = float(margin_rate)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.text_input("💰 주문 판매가격 (원)", key="ui_sell_price", on_change=handle_price_change,
                      help="수량 전체의 판매가 합계예요. 고객 배송비는 아래에서 따로 입력하세요.")
    if fees_ready:
        with col2:
            st.text_input("💸 주문 최종 순수익 (추정, 원)", key="ui_net_profit", on_change=handle_profit_change)
        with col3:
            st.number_input("📈 ROI (원가 대비, %)", key="ui_margin_rate", step=1.0, on_change=handle_margin_change,
                            help="주문 순수익 ÷ 주문 총비용. 직접 입력하면 목표 ROI에 맞는 주문 판매가격을 계산해요.")
        order_revenue = sell_price + customer_shipping
        sales_margin = f"{net_profit / order_revenue * 100:.2f}%" if order_revenue > 0 else "계산 전"
        st.markdown(f"**개당 순수익 {net_profit / order_qty:,.2f}원** · **매출 마진율 {sales_margin}**")
        st.caption("매출 마진율 = 주문 순수익 ÷ 주문 매출(고객 배송비 포함)")
    else:
        # Preserve the last values when calculated widgets are not rendered.
        for key in ("ui_net_profit", "ui_margin_rate"):
            st.session_state[key] = st.session_state[key]
        with col2:
            st.caption("주문 최종 순수익 · 계산 대기")
        with col3:
            st.caption("ROI · 계산 대기")
        st.info(fee_notice)

    st.markdown("---")

if fees_ready:
    with st.expander("🔍 상세 정산 데이터 확인"):
        current_sell_price = parse_money(st.session_state.ui_sell_price)
        actual_profit, actual_roi, actual_settlement, actual_vat = calc_forward_metrics(current_sell_price)
        base_fee, additional_fee, shipping_fee = fee_breakdown(current_sell_price)
        extra_fee_label = {
            "토스쇼핑": "상품 결제 수수료",
            "롯데ON": "추가 수수료",
        }.get(platform, "연동 수수료")

        st.write(f"• 현재 적용된 구조: {mode} / {order_qty:,}개 주문")
        st.write(f"• 상품 판매금액: {current_sell_price:,}원 / 고객 배송비: {customer_shipping:,}원")
        st.write(f"• 상품 판매 수수료 ({base_fee_rate:g}%): {base_fee:,.2f}원")
        st.write(f"• {extra_fee_label} ({additional_fee_rate:g}%): {additional_fee:,.2f}원")
        st.write(f"• 배송비 수수료 ({shipping_fee_rate:g}%): {shipping_fee:,.2f}원")
        st.write(f"• 총 수수료: {base_fee + additional_fee + shipping_fee:,.2f}원")
        st.write(f"• 플랫폼 정산금액 (공제 후): {actual_settlement:,.2f}원")
        st.write(f"• 상품 원가: {unit_buy_price:,}원 × {order_qty:,}개 = {order_product_cost:,}원")
        st.write(f"• 주문당 기타비용 합계(배송·포장·광고 등): {order_other_cost:,}원")
        st.write(f"• 주문 총비용: {total_cost:,}원")
        st.write(f"• 부가세 단순 추정치: {actual_vat:,.2f}원")
        st.write(f"• 주문 전체 순수익 (추정): {actual_profit:,}원")
        st.caption("부가세는 기존 간이 계산을 유지한 참고값이에요. 실제 신고·납부액이 아니에요.")
