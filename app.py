
import os
import pandas as pd
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="MunchMate",
    page_icon="🍽️",
    layout="wide"
)

ORDERS_FILE = "orders.csv"

COLUMNS = [
    "OrderID",
    "StudentName",
    "ClassSection",
    "RollNo",
    "Items",
    "TotalAmount",
    "PaymentMethod",
    "PaymentStatus",
    "DeliveryStatus"
]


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

    st.title("🍽️ MunchMate")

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

        # ------------------------------------------
        # BREAKFAST MENU
        # ------------------------------------------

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

            burrito_paneer = st.number_input(
                "🌯 Paneer Burrito (₹55)",
                min_value=0,
                value=0,
                step=1
            )

            sandwich_classic = st.number_input(
                "🥪 Classic Veg Sandwich (₹25)",
                min_value=0,
                value=0,
                step=1
            )

            sandwich_cheese = st.number_input(
                "🥪 Cheese Sandwich (₹35)",
                min_value=0,
                value=0,
                step=1
            )

            cake_choco = st.number_input(
                "🍰 Chocolate Cake Pop (₹20)",
                min_value=0,
                value=0,
                step=1
            )

            cake_vanilla = st.number_input(
                "🍰 Vanilla Cake Pop (₹20)",
                min_value=0,
                value=0,
                step=1
            )

            juice_orange = st.number_input(
                "🥤 Orange Juice (₹25)",
                min_value=0,
                value=0,
                step=1
            )

            juice_watermelon = st.number_input(
                "🥤 Watermelon Juice (₹25)",
                min_value=0,
                value=0,
                step=1
            )

            # ITEM QUANTITIES AND PRICES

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

            if st.button("✅ Place Order"):

                if total == 0:

                    st.error(
                        "Please select at least one item before placing an order."
                    )

                else:

                    orders_df = load_orders()

                    order_id = next_order_id(orders_df)

                    new_row = pd.DataFrame([{
                        "OrderID": order_id,
                        "StudentName": profile["name"],
                        "ClassSection": profile["class_section"],
                        "RollNo": profile["roll_no"],
                        "Items": items_summary,
                        "TotalAmount": total,
                        "PaymentMethod": "Cash",
                        "PaymentStatus": "PAYMENT PENDING",
                        "DeliveryStatus": "PENDING"
                    }])

                    updated_df = pd.concat(
                        [orders_df, new_row],
                        ignore_index=True
                    )

                    save_orders(updated_df)

                    st.success(
                        f"🎉 Order Placed Successfully! Your Order ID is {order_id}"
                    )

                    st.write(f"**Student:** {profile['name']}")
                    st.write(f"**Class:** {profile['class_section']}")
                    st.write(f"**Items:** {items_summary}")
                    st.write(f"**Total Amount:** ₹{total}")
                    st.write("**Payment Method:** Cash")

                    st.warning("⏳ PAYMENT PENDING")

                    st.write(
                        "Please bring the cash amount or pay at the counter."
                    )

                    st.info(
                        f"Your Order ID: **{order_id}**"
                    )

                    st.write(
                        "Keep your Order ID safe. You will need it "
                        "along with your Roll Number to check your order."
                    )

    # ----------------------------------------------
    # CHECK ORDER STATUS - PRIVATE LOOKUP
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

                    order = matches.iloc[0]

                    st.success("✅ Order Found!")

                    st.write(f"**Order ID:** {order['OrderID']}")
                    st.write(f"**Student Name:** {order['StudentName']}")
                    st.write(f"**Class:** {order['ClassSection']}")
                    st.write(f"**Items:** {order['Items']}")
                    st.write(
                        f"**Total Amount:** ₹{int(order['TotalAmount'])}"
                    )

                    st.markdown("---")

                    st.write("### 💵 Payment Status")

                    if order["PaymentStatus"] == "PAID":

                        st.success("✅ PAID")

                    else:

                        st.warning("⏳ PAYMENT PENDING")

                    st.write("### 📦 Delivery Status")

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

        c1.metric(
            "Total Orders",
            str(total_orders)
        )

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

            pending_options = pending_df["OrderID"].astype(str).tolist()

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
        # DELIVERY STATUS MANAGEMENT
        # ------------------------------------------

        st.markdown("---")

        st.subheader("📦 Delivery Management")

        delivery_df = orders_df[
            orders_df["DeliveryStatus"] == "PENDING"
        ]

        if delivery_df.empty:

            st.success(
                "🎉 All orders have been delivered!"
            )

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

