import streamlit as st

from models import Order
from services import OrderService
from review_assistant import AIReviewAssistant
from gemini_client import GeminiClient
from models import AuditRecord


st.set_page_config(
    page_title="Games Workshop Anti-Scalping Prototype",
    layout="wide",
)

st.title("AI-Assisted Anti-Scalping Purchase Protection Prototype")
st.caption(
    "Course prototype using synthetic data. "
    "The risk score supports review; it does not prove scalping."
)

if "service" not in st.session_state:
    st.session_state.service = OrderService()

if "current_result" not in st.session_state:
    st.session_state.current_result = None

if "current_order" not in st.session_state:
    st.session_state.current_order = None


with st.sidebar:
    st.header("Synthetic Order")

    order_id = st.text_input("Order ID", "ORD-100")
    customer_id = st.text_input("Customer ID", "CUST-100")
    product_id = st.text_input("Product ID", "GW-LAUNCH-BOX")

    quantity = st.number_input("Quantity", min_value=1, value=1)
    st.caption("Purchase limit is retrieved from the approved synthetic policy source when available.")
    purchase_limit = 1
    recent_attempts = st.number_input(
        "Recent Purchase Attempts",
        min_value=0,
        value=0,
    )
    similar_order_count = st.number_input(
        "Similar Order Count",
        min_value=0,
        value=0,
    )
    checkout_seconds = st.number_input(
        "Checkout Time (seconds)",
        min_value=0.0,
        value=20.0,
        step=1.0,
    )

    analyze = st.button("Analyze Order", type="primary")


if analyze:
    try:
        order = Order(
            order_id=order_id,
            customer_id=customer_id,
            product_id=product_id,
            quantity=int(quantity),
            purchase_limit=int(purchase_limit),
            recent_attempts=int(recent_attempts),
            similar_order_count=int(similar_order_count),
            checkout_seconds=float(checkout_seconds),
        )
        result = st.session_state.service.analyze_order(order)

        st.session_state.current_order = order
        st.session_state.current_result = result
        st.session_state.pop("review_brief", None)
    except ValueError as exc:
        st.session_state.current_result = None
        st.session_state.pop("review_brief", None)
        st.error(str(exc))


result = st.session_state.current_result

if result is None:
    st.info("Enter a synthetic order and select **Analyze Order**.")
else:
    left, right = st.columns(2)

    with left:
        st.subheader("Analysis Result")
        st.metric("Risk Score", result.score if result.grounded else "Not evaluated")
        st.write(f"**Original analysis:** {result.status}")
        st.write(f"**Current status:** {st.session_state.service.current_status(result.order_id)}")
        st.write(result.explanation)

        if result.grounded:
            st.write(
                f"**Policy Source:** {result.policy_source_id} — "
                f"{result.policy_source_title} (v{result.policy_version})"
            )
        else:
            st.warning(
                "No approved policy source was found. The system abstained from "
                "inventing a rule and routed the order to human review."
            )

        rows = []
        for indicator in result.indicators:
            rows.append(
                {
                    "Indicator": indicator.name,
                    "Triggered": indicator.triggered,
                    "Weight": indicator.weight,
                    "Contribution": (
                        indicator.weight if indicator.triggered else 0.0
                    ),
                    "Explanation": indicator.explanation,
                }
            )

        st.dataframe(rows, use_container_width=True)

    with right:
        st.subheader("Human Review")

        if not result.review_required:
            st.success("No human review is required for this synthetic result.")
        elif result.order_id in st.session_state.service.decisions:
            decision = st.session_state.service.decisions[result.order_id]
            st.info(f"Recorded review: {decision.new_status}. {decision.comment}")
            if decision.new_status == "ESCALATED":
                st.caption("Pending external follow-up; no further action in this prototype.")
        else:
            st.caption("Simulated reviewer identity; not authentication.")
            action = st.selectbox(
                "Reviewer Action",
                ["APPROVE", "CORRECT", "REJECT", "ESCALATE"],
            )
            reviewer = st.text_input(
                "Reviewer",
                "Authorized Reviewer",
            )
            comment = st.text_area("Reviewer Comment")

            if st.button("Record Review Decision"):
                try:
                    decision = st.session_state.service.review_order(
                        result=result,
                        action=action,
                        comment=comment,
                        reviewer=reviewer,
                    )
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

    st.subheader("Evidence-based Review Brief")
    st.caption("Optional read-only assistant. It cannot change the score, status, or reviewer decision.")
    use_gemini = st.checkbox("Use Gemini (send synthetic evidence only)", value=False)
    if st.button("Prepare Review Brief"):
        assistant = AIReviewAssistant(GeminiClient() if use_gemini else None)
        brief = assistant.create_brief(result)
        st.session_state.review_brief = brief
        st.session_state.service.audit_log.append(AuditRecord(
            result.order_id, "REVIEW_BRIEF", st.session_state.service.current_status(result.order_id),
            f"brief_status={brief.status}; source={brief.source}"
        ))
    if "review_brief" in st.session_state:
        brief = st.session_state.review_brief
        st.write(f"**Brief status:** {brief.status}")
        st.text(brief.text)

    st.subheader("Audit History")
    audit_rows = [
        {
            "Time": r.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Event": r.event,
            "Status": r.status,
            "Details": r.details,
        }
        for r in st.session_state.service.get_audit_records(result.order_id)
    ]
    st.dataframe(audit_rows, use_container_width=True)
