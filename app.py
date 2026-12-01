
import os
from datetime import datetime, date, timedelta, time
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="MunchMate",
    page_icon="munchmate_logo.png",
    layout="wide"
)

ORDERS_FILE = "orders.csv"
INDIA_TZ = ZoneInfo("Asia/Kolkata")

OPEN_TIME = time(7, 30)
CLOSE_TIME = time(23, 30)

COLUMNS = [
    "OrderID",
    "StudentName",
    "ClassSection",
    "RollNo",
    "Items",
    "TotalAmount",
    "PaymentMethod",
    "PaymentStatus",
    "DeliveryStatus",
    "OrderDateTime",
    "OrderForDate",
    "PaymentDueDate"
]


# --------------------------------------------------
# MUNCHMATE NUTRITIONAL INFORMATION
# Estimated values per serving (preliminary)
# --------------------------------------------------

NUTRITION_INFO = {
    "Classic Veg Burrito": {
        "serving": "220 g", "calories": 380, "protein": 7,
        "carbs": 44, "fat": 20, "sugar": 7
    },
    "Paneer Burrito": {
        "serving": "245 g", "calories": 545, "protein": 19,
        "carbs": 42, "fat": 34, "sugar": 6
    },
    "Classic Veg Sandwich": {
        "serving": "150 g", "calories": 250, "protein": 8,
        "carbs": 32, "fat": 11, "sugar": 5
    },
    "Cheese Sandwich": {
        "serving": "157 g", "calories": 430, "protein": 17,
        "carbs": 29, "fat": 30, "sugar": 4
    },
    "Chocolate Cake Pop": {
        "serving": "90–95 g", "calories": 320, "protein": 4,
        "carbs": 38, "fat": 17, "sugar": 25
    },
    "Vanilla Cake Pop": {
        "serving": "90–95 g", "calories": 315, "protein": 4,
        "carbs": 41, "fat": 16, "sugar": 27
    },
    "Orange Juice": {
        "serving": "200–250 ml", "calories": 130, "protein": 2,
        "carbs": 31, "fat": 0.3, "sugar": 26
    },
    "Watermelon Juice": {
        "serving": "220–250 ml", "calories": 95, "protein": 2,
        "carbs": 23, "fat": 0.3, "sugar": 20
    }
}


# --------------------------------------------------
# DATE AND ORDERING FUNCTIONS
# --------------------------------------------------

def current_india_time():
    return datetime.now(INDIA_TZ)


def ordering_is_open():
    current_time = current_india_time().time()

    return OPEN_TIME <= current_time <= CLOSE_TIME


def next_delivery_date():
    return current_india_time().date() + timedelta(days=1)


def payment_reminder(order):
    due_date = str(order.get("PaymentDueDate", "")).strip()

    if not due_date:
        due_date = "tomorrow"

    return (
        "📢 PARENT PAYMENT REMINDER\n\n"
        "Your child has placed a breakfast pre-order and "
        "will receive the food as scheduled, even if payment "
        "is still pending.\n\n"
        f"Please complete the pending payment by {due_date}."
    )


def show_nutrition_button(item_name):
    """Display a toggleable estimated nutrition panel for one menu item."""
    button_key = "nutrition_" + item_name.replace(" ", "_")
    display_key = "show_" + button_key

    if display_key not in st.session_state:
        st.session_state[display_key] = False

    if st.button(
        "ℹ️ Nutrition Information",
        key=button_key,
        use_container_width=True
    ):
        st.session_state[display_key] = not st.session_state[display_key]

    if st.session_state[display_key]:
        nutrition = NUTRITION_INFO[item_name]

        with st.container(border=True):
            st.markdown(f"#### 🥗 {item_name}")
            st.caption(
                f"Estimated values per serving ({nutrition['serving']})"
            )
            st.metric("🔥 Calories", f"{nutrition['calories']} kcal")

            col1, col2 = st.columns(2)
            col1.metric("Protein", f"{nutrition['protein']} g")
            col2.metric("Carbohydrates", f"{nutrition['carbs']} g")

            col3, col4 = st.columns(2)
            col3.metric("Total Fat", f"{nutrition['fat']} g")
            col4.metric("Total Sugar", f"{nutrition['sugar']} g")

            st.caption(
                "These are preliminary recipe-based estimates, not "
                "laboratory-tested values. Actual values may vary with "
                "ingredient brands, recipes and preparation."
            )


# --------------------------------------------------
# ORDER STORAGE FUNCTIONS
# --------------------------------------------------

def load_orders():

    if os.path.exists(ORDERS_FILE):

        try:
            df = pd.read_csv(
                ORDERS_FILE,
                dtype={
                    "RollNo": str,
                    "OrderID": str
                }
            )

        except pd.errors.EmptyDataError:
            df = pd.DataFrame(columns=COLUMNS)

        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""

        df = df[COLUMNS].fillna("")

        df["RollNo"] = df["RollNo"].astype(str)
        df["OrderID"] = df["OrderID"].astype(str)

        df["TotalAmount"] = pd.to_numeric(
            df["TotalAmount"],
            errors="coerce"
        ).fillna(0)

        return df

    return pd.DataFrame(columns=COLUMNS)


def save_orders(df):

    df = df.copy()

    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""

    df = df[COLUMNS]

    df.to_csv(ORDERS_FILE, index=False)


def next_order_id(df):

    if df.empty:
        return "MM0001"

    nums = []

    for oid in df["OrderID"].dropna().astype(str):

        if oid.startswith("MM") and oid[2:].isdigit():
            nums.append(int(oid[2:]))

    nxt = max(nums) + 1 if nums else len(df) + 1

    return f"MM{nxt:04d}"


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "home"

if "student_details_done" not in st.session_state:
    st.session_state.student_details_done = False

if "student_profile" not in st.session_state:
    st.session_state.student_profile = None

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if st.session_state.page == "home":

    logo_col1, logo_col2, logo_col3 = st.columns([1, 2, 1])
    with logo_col2:
        # Keep the logo compact and centered on the home page.
        st.image("munchmate_logo.png", width=300)

    st.title("MunchMate")

    st.subheader(
        "Fresh, affordable vegetarian breakfast for students"
    )

    st.write("Choose your role")

    col1, col2 = st.columns(2)

    with col1:

        if st.button("🎓 Student", use_container_width=True):

            st.session_state.page = "student"
            st.session_state.student_details_done = False
            st.session_state.student_profile = None

            st.rerun()

    with col2:

        if st.button("🔒 Admin", use_container_width=True):

            st.session_state.page = "admin"

            st.rerun()


# --------------------------------------------------
# STUDENT PAGE
# --------------------------------------------------

elif st.session_state.page == "student":

    if st.button("← Back to Home"):

        st.session_state.page = "home"
        st.session_state.student_details_done = False
        st.session_state.student_profile = None

        st.rerun()

    st.title("🎓 Student Portal")

    tab_order, tab_status = st.tabs([
        "🛒 Place Order",
        "🔎 Check Order Status"
    ])

    # ----------------------------------------------
    # PLACE ORDER
    # ----------------------------------------------

    with tab_order:

        st.subheader("📅 Next-Day Breakfast Pre-Order")

        current_time = current_india_time()
        delivery_date = next_delivery_date()

        st.info(
            f"Orders placed now are for {delivery_date.strftime('%d-%m-%Y')}."
        )

        st.write(
            "**Ordering hours: 7:30 AM – 11:30 PM**"
        )

        if ordering_is_open():

            st.success("🟢 Ordering is currently OPEN.")

        else:

            st.error("🔴 Ordering is currently CLOSED.")

            st.write(
                "Please come back between 7:30 AM and 11:30 PM "
                "to place your order for the next day."
            )

        st.markdown("---")

        if ordering_is_open():

            st.subheader("Student Details")

            name = st.text_input("Student Name")

            class_name = st.selectbox(
                "Class",
                ["6", "7", "8", "9", "10", "11", "12"]
            )

            section = st.selectbox(
                "Section",
                ["A", "B", "C", "D"]
            )

            roll_no = st.text_input("Roll Number")

            if st.button("Continue"):

                if not name.strip() or not roll_no.strip():

                    st.warning(
                        "Please enter both Student Name and Roll Number."
                    )

                else:

                    st.session_state.student_profile = {
                        "name": name.strip(),
                        "class_section": f"{class_name}-{section}",
                        "roll_no": roll_no.strip()
                    }

                    st.session_state.student_details_done = True

                    st.rerun()

            # --------------------------------------
            # BREAKFAST MENU
            # --------------------------------------

            if st.session_state.student_details_done:

                profile = st.session_state.student_profile

                st.success(f"Welcome {profile['name']}!")

                st.subheader("🍽️ Breakfast Menu")

                burrito_classic = st.number_input(
                    "🌯 Classic Veg Burrito (₹45)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Classic Veg Burrito")

                burrito_paneer = st.number_input(
                    "🌯 Paneer Burrito (₹55)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Paneer Burrito")

                sandwich_classic = st.number_input(
                    "🥪 Classic Veg Sandwich (₹25)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Classic Veg Sandwich")

                sandwich_cheese = st.number_input(
                    "🥪 Cheese Sandwich (₹35)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Cheese Sandwich")

                cake_choco = st.number_input(
                    "🍰 Chocolate Cake Pop (₹20)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Chocolate Cake Pop")

                cake_vanilla = st.number_input(
                    "🍰 Vanilla Cake Pop (₹20)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Vanilla Cake Pop")

                juice_orange = st.number_input(
                    "🥤 Orange Juice (₹25)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Orange Juice")

                juice_watermelon = st.number_input(
                    "🥤 Watermelon Juice (₹25)",
                    min_value=0,
                    value=0,
                    step=1
                )
                show_nutrition_button("Watermelon Juice")

                menu_counts = {
                    "Classic Veg Burrito": (burrito_classic, 45),
                    "Paneer Burrito": (burrito_paneer, 55),
                    "Classic Veg Sandwich": (sandwich_classic, 25),
                    "Cheese Sandwich": (sandwich_cheese, 35),
                    "Chocolate Cake Pop": (cake_choco, 20),
                    "Vanilla Cake Pop": (cake_vanilla, 20),
                    "Orange Juice": (juice_orange, 25),
                    "Watermelon Juice": (juice_watermelon, 25)
                }

                total = sum(
                    qty * price
                    for qty, price in menu_counts.values()
                )

                items_summary = ", ".join(
                    f"{item} x{qty}"
                    for item, (qty, _) in menu_counts.items()
                    if qty > 0
                )

                st.markdown("---")

                st.subheader(f"💰 Total Amount: ₹{total}")

                st.info("💵 Payment Method: Cash Only")

                st.caption(
                    "You will receive your pre-ordered food even if "
                    "payment is pending. Please pay by the due date."
                )

                if st.button("✅ Place Order"):

                    # Check the time again when the button is clicked
                    if not ordering_is_open():

                        st.error(
                            "Ordering has closed. Please try again "
                            "tomorrow after 7:30 AM."
                        )

                    elif total == 0:

                        st.error(
                            "Please select at least one item."
                        )

                    else:

                        orders_df = load_orders()

                        order_id = next_order_id(orders_df)

                        order_now = current_india_time()

                        order_delivery_date = (
                            order_now.date() + timedelta(days=1)
                        )

                        new_row = pd.DataFrame([{
                            "OrderID": order_id,
                            "StudentName": profile["name"],
                            "ClassSection": profile["class_section"],
                            "RollNo": profile["roll_no"],
                            "Items": items_summary,
                            "TotalAmount": total,
                            "PaymentMethod": "Cash",
                            "PaymentStatus": "PAYMENT PENDING",
                            "DeliveryStatus": "PENDING",
                            "OrderDateTime": order_now.strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            "OrderForDate": order_delivery_date.isoformat(),
                            "PaymentDueDate": order_delivery_date.strftime(
                                "%d-%m-%Y"
                            )
                        }])

                        updated_df = pd.concat(
                            [orders_df, new_row],
                            ignore_index=True
                        )

                        save_orders(updated_df)

                        st.success(
                            f"🎉 Order Placed Successfully! "
                            f"Order ID: {order_id}"
                        )

                        st.write(
                            f"**Breakfast Date:** "
                            f"{order_delivery_date.strftime('%d-%m-%Y')}"
                        )

                        st.write(f"**Items:** {items_summary}")
                        st.write(f"**Total Amount:** ₹{total}")
                        st.write("**Payment Method:** Cash")

                        st.warning("⏳ PAYMENT PENDING")

                        st.success(
                            "🍽️ Your pre-ordered food will be provided "
                            "even if payment is pending."
                        )

                        st.info(
                            "📢 PARENT PAYMENT REMINDER\n\n"
                            "Your child has placed a breakfast pre-order. "
                            "The food will be provided as scheduled. "
                            "Please complete the pending payment by "
                            f"{order_delivery_date.strftime('%d-%m-%Y')}."
                        )

                        st.write(
                            f"**Your Order ID: {order_id}**"
                        )

                        st.caption(
                            "Keep your Order ID and Roll Number safe "
                            "to check your order status."
                        )

        # Ordering closed message is shown above.
        # Existing orders can still be checked in the other tab.

    # ----------------------------------------------
    # CHECK ORDER STATUS
    # ----------------------------------------------

    with tab_status:

        st.subheader("🔎 Check Your Order & Payment Status")

        st.write(
            "Enter both details to view your order."
        )

        lookup_id = st.text_input(
            "Enter Your Order ID",
            key="student_lookup_id"
        )

        lookup_roll = st.text_input(
            "Enter Your Roll Number",
            key="student_lookup_roll"
        )

        if st.button("🔍 Check My Order"):

            if not lookup_id.strip() or not lookup_roll.strip():

                st.warning(
                    "Please enter both Order ID and Roll Number."
                )

            else:

                orders_df = load_orders()

                order_match = (
                    orders_df["OrderID"]
                    .astype(str)
                    .str.strip()
                    .str.casefold()
                    == lookup_id.strip().casefold()
                )

                roll_match = (
                    orders_df["RollNo"]
                    .astype(str)
                    .str.strip()
                    .str.casefold()
                    == lookup_roll.strip().casefold()
                )

                matches = orders_df[order_match & roll_match]

                if matches.empty:

                    st.error("No matching order found.")

                else:

                    order = matches.iloc[-1]

                    st.success("✅ Order Found!")

                    st.write(f"**Order ID:** {order['OrderID']}")
                    st.write(f"**Student Name:** {order['StudentName']}")
                    st.write(f"**Class:** {order['ClassSection']}")
                    st.write(f"**Breakfast Date:** {order['OrderForDate']}")
                    st.write(f"**Items:** {order['Items']}")
                    st.write(
                        f"**Total Amount:** ₹{int(order['TotalAmount'])}"
                    )

                    st.markdown("---")

                    st.subheader("💵 Payment Status")

                    if order["PaymentStatus"] == "PAID":

                        st.success("✅ PAID")

                    else:

                        st.warning("⏳ PAYMENT PENDING")

                        st.info(payment_reminder(order))

                    st.subheader("📦 Delivery Status")

                    if order["DeliveryStatus"] == "DELIVERED":

                        st.success("✅ DELIVERED")

                    else:

                        st.info("🕒 PENDING")


# --------------------------------------------------
# ADMIN PAGE
# --------------------------------------------------

elif st.session_state.page == "admin":

    if st.button("← Back to Home"):

        st.session_state.page = "home"

        st.rerun()

    st.title("🔒 Admin Portal")

    # ----------------------------------------------
    # ADMIN LOGIN
    # ----------------------------------------------

    if not st.session_state.admin_logged_in:

        st.subheader("Admin Login")

        password = st.text_input(
            "Enter Passcode",
            type="password"
        )

        secret = st.text_input(
            "Enter Secret Code",
            type="password"
        )

        if st.button("Login"):

            try:

                admin_config = st.secrets.get("admin", {})

                admin_pass = admin_config.get("passcode")
                admin_secret = admin_config.get("secret_code")

            except Exception:

                admin_pass = None
                admin_secret = None

            if not admin_pass or not admin_secret:

                st.error(
                    "Admin credentials are not configured. "
                    "Please add them in Streamlit Secrets."
                )

            elif password == admin_pass and secret == admin_secret:

                st.session_state.admin_logged_in = True

                st.rerun()

            else:

                st.error("❌ Invalid Credentials")

    # ----------------------------------------------
    # ADMIN DASHBOARD
    # ----------------------------------------------

    else:

        if st.button("Logout"):

            st.session_state.admin_logged_in = False

            st.rerun()

        st.success("✅ Access Granted")

        st.subheader("📊 Admin Dashboard")

        orders_df = load_orders()

        total_orders = len(orders_df)

        paid_revenue = orders_df.loc[
            orders_df["PaymentStatus"] == "PAID",
            "TotalAmount"
        ].sum()

        pending_cash = orders_df.loc[
            orders_df["PaymentStatus"] == "PAYMENT PENDING",
            "TotalAmount"
        ].sum()

        delivered_orders = (
            orders_df["DeliveryStatus"] == "DELIVERED"
        ).sum()

        pending_deliveries = (
            orders_df["DeliveryStatus"] == "PENDING"
        ).sum()

        # ------------------------------------------
        # DASHBOARD METRICS
        # ------------------------------------------

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Orders", str(total_orders))

        c2.metric(
            "Collected Revenue (PAID)",
            f"₹{int(paid_revenue)}"
        )

        c3.metric(
            "Pending Cash",
            f"₹{int(pending_cash)}"
        )

        c4, c5 = st.columns(2)

        c4.metric(
            "Delivered Orders",
            str(delivered_orders)
        )

        c5.metric(
            "Pending Deliveries",
            str(pending_deliveries)
        )

        # ------------------------------------------
        # ALL ORDERS
        # ------------------------------------------

        st.markdown("---")

        st.subheader("📋 All Orders")

        if orders_df.empty:

            st.info("No orders placed yet.")

        else:

            st.dataframe(
                orders_df,
                use_container_width=True,
                hide_index=True
            )

        # ------------------------------------------
        # CASH PAYMENT VERIFICATION
        # ------------------------------------------

        st.markdown("---")

        st.subheader("💵 Cash Payment Verification")

        pending_df = orders_df[
            orders_df["PaymentStatus"] == "PAYMENT PENDING"
        ]

        if pending_df.empty:

            st.success(
                "🎉 All orders are paid! No pending cash payments."
            )

        else:

            pending_options = (
                pending_df["OrderID"].astype(str).tolist()
            )

            pending_lookup = pending_df.set_index("OrderID")

            selected_payment = st.selectbox(
                "Select Pending Cash Order",
                pending_options,
                format_func=lambda oid: (
                    f"{oid} | "
                    f"{pending_lookup.loc[oid, 'StudentName']} | "
                    f"Due: ₹{int(pending_lookup.loc[oid, 'TotalAmount'])}"
                ),
                key="payment_order_select"
            )

            if st.button("✅ Mark As Paid"):

                orders_df.loc[
                    orders_df["OrderID"].astype(str) == selected_payment,
                    "PaymentStatus"
                ] = "PAID"

                save_orders(orders_df)

                st.success(
                    f"✅ Order {selected_payment} marked as PAID!"
                )

                st.rerun()

        # ------------------------------------------
        # DELIVERY MANAGEMENT
        # ------------------------------------------

        st.markdown("---")

        st.subheader("📦 Delivery Management")

        delivery_df = orders_df[
            orders_df["DeliveryStatus"] == "PENDING"
        ]

        if delivery_df.empty:

            st.success("🎉 All orders have been delivered!")

        else:

            delivery_options = (
                delivery_df["OrderID"].astype(str).tolist()
            )

            delivery_lookup = delivery_df.set_index("OrderID")

            selected_delivery = st.selectbox(
                "Select Order to Mark as Delivered",
                delivery_options,
                format_func=lambda oid: (
                    f"{oid} | "
                    f"{delivery_lookup.loc[oid, 'StudentName']} | "
                    f"{delivery_lookup.loc[oid, 'ClassSection']}"
                ),
                key="delivery_order_select"
            )

            if st.button("🚚 Mark As Delivered"):

                orders_df.loc[
                    orders_df["OrderID"].astype(str) == selected_delivery,
                    "DeliveryStatus"
                ] = "DELIVERED"

                save_orders(orders_df)

                st.success(
                    f"✅ Order {selected_delivery} marked as DELIVERED!"
                )

                st.rerun()

        # ------------------------------------------
        # MONTHLY REPORTS
        # ------------------------------------------

        st.markdown("---")

        st.title("📊 Monthly Sales & Order Reports")

        st.write(
            "View and download the monthly order report. "
            "Reports are available even when only one order "
            "has been placed."
        )

        report_df = orders_df.copy()

        report_df["ParsedOrderDate"] = pd.to_datetime(
            report_df["OrderDateTime"],
            errors="coerce"
        )

        valid_dates = report_df[
            report_df["ParsedOrderDate"].notna()
        ]

        current_month = current_india_time().strftime("%Y-%m")

        available_months = sorted(
            valid_dates["ParsedOrderDate"]
            .dt.strftime("%Y-%m")
            .unique()
            .tolist(),
            reverse=True
        )

        if current_month not in available_months:
            available_months.insert(0, current_month)

        selected_month = st.selectbox(
            "Select Report Month",
            available_months,
            format_func=lambda value: datetime.strptime(
                value, "%Y-%m"
            ).strftime("%B %Y"),
            key="monthly_report_select"
        )

        monthly_report = valid_dates[
            valid_dates["ParsedOrderDate"]
            .dt.strftime("%Y-%m")
            == selected_month
        ].copy()

        st.markdown("---")

        if monthly_report.empty:

            st.info(
                "No dated orders are available for this month yet. "
                "The report will appear as soon as an order is placed."
            )

        else:

            monthly_total_orders = len(monthly_report)

            monthly_sales = monthly_report[
                "TotalAmount"
            ].sum()

            monthly_paid = monthly_report.loc[
                monthly_report["PaymentStatus"] == "PAID",
                "TotalAmount"
            ].sum()

            monthly_pending = monthly_report.loc[
                monthly_report["PaymentStatus"] == "PAYMENT PENDING",
                "TotalAmount"
            ].sum()

            monthly_delivered = (
                monthly_report["DeliveryStatus"] == "DELIVERED"
            ).sum()

            monthly_pending_delivery = (
                monthly_report["DeliveryStatus"] == "PENDING"
            ).sum()

            st.subheader("📈 Monthly Summary")

            r1, r2, r3 = st.columns(3)

            r1.metric(
                "Total Orders",
                str(monthly_total_orders)
            )

            r2.metric(
                "Total Sales",
                f"₹{int(monthly_sales)}"
            )

            r3.metric(
                "Amount Collected",
                f"₹{int(monthly_paid)}"
            )

            r4, r5, r6 = st.columns(3)

            r4.metric(
                "Pending Cash",
                f"₹{int(monthly_pending)}"
            )

            r5.metric(
                "Delivered Orders",
                str(monthly_delivered)
            )

            r6.metric(
                "Pending Deliveries",
                str(monthly_pending_delivery)
            )

            st.markdown("---")

            st.subheader("📋 Monthly Order Details")

            display_columns = [
                "OrderID",
                "StudentName",
                "ClassSection",
                "RollNo",
                "Items",
                "TotalAmount",
                "PaymentMethod",
                "PaymentStatus",
                "DeliveryStatus",
                "OrderDateTime",
                "OrderForDate",
                "PaymentDueDate"
            ]

            monthly_display = monthly_report[
                display_columns
            ].copy()

            st.dataframe(
                monthly_display,
                use_container_width=True,
                hide_index=True
            )

            month_label = datetime.strptime(
                selected_month, "%Y-%m"
            ).strftime("%B_%Y")

            csv_data = monthly_display.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Download Monthly Report (Excel/CSV)",
                data=csv_data,
                file_name=f"MunchMate_Report_{month_label}.csv",
                mime="text/csv",
                use_container_width=True
            )
