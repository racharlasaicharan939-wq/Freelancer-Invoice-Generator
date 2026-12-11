
import streamlit as st
from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle
)
from reportlab.lib.units import mm

st.set_page_config(
    page_title="Freelancer Invoice Generator",
    page_icon="🧾",
    layout="wide"
)

st.title("🧾 Freelancer Invoice Generator")
st.write("Create professional invoices quickly and easily.")

st.sidebar.header("Invoice Details")

invoice_no = st.sidebar.text_input(
    "Invoice Number", "INV-001"
)

invoice_date = st.sidebar.date_input(
    "Invoice Date", date.today()
)

due_date = st.sidebar.date_input(
    "Due Date", date.today()
)

st.header("Freelancer Information")

col1, col2 = st.columns(2)

with col1:
    freelancer = st.text_input("Freelancer Name")
    freelancer_email = st.text_input("Freelancer Email")

with col2:
    freelancer_phone = st.text_input("Phone Number")
    freelancer_address = st.text_area("Freelancer Address")

st.divider()

st.header("Client Information")

col1, col2 = st.columns(2)

with col1:
    client = st.text_input("Client Name")
    client_email = st.text_input("Client Email")

with col2:
    client_address = st.text_area("Client Address")

st.divider()

st.header("Services / Products")

count = st.number_input(
    "Number of Items",
    min_value=1,
    max_value=15,
    value=2
)

items = []

for i in range(int(count)):

    st.subheader(f"Item {i + 1}")

    col1, col2, col3 = st.columns(3)

    with col1:
        name = st.text_input(
            "Description",
            key=f"name{i}"
        )

    with col2:
        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1,
            key=f"qty{i}"
        )

    with col3:
        price = st.number_input(
            "Price (₹)",
            min_value=0.0,
            value=500.0,
            key=f"price{i}"
        )

    amount = quantity * price

    items.append({
        "name": name or f"Item {i+1}",
        "quantity": quantity,
        "price": price,
        "amount": amount
    })

st.divider()

st.header("Payment Calculation")

col1, col2 = st.columns(2)

with col1:
    tax = st.number_input(
        "GST / Tax (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0
    )

with col2:
    discount = st.number_input(
        "Discount (₹)",
        min_value=0.0,
        value=0.0
    )

subtotal = sum(item["amount"] for item in items)

tax_amount = subtotal * tax / 100

total = max(0, subtotal + tax_amount - discount)

col1, col2, col3 = st.columns(3)

col1.metric("Subtotal", f"₹{subtotal:,.2f}")
col2.metric("Tax", f"₹{tax_amount:,.2f}")
col3.metric("Total Amount", f"₹{total:,.2f}")

notes = st.text_area("Additional Notes")

st.divider()


def generate_invoice():

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    story = []

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#14566B"),
        alignment=TA_CENTER,
        fontSize=24
    )

    story.append(
        Paragraph("INVOICE", title_style)
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            f"<b>Invoice Number:</b> {invoice_no}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Invoice Date:</b> {invoice_date}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Due Date:</b> {due_date}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            f"<b>Freelancer:</b> {freelancer}<br/>"
            f"Email: {freelancer_email}<br/>"
            f"Phone: {freelancer_phone}<br/>"
            f"Address: {freelancer_address}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            f"<b>Bill To:</b> {client}<br/>"
            f"Email: {client_email}<br/>"
            f"Address: {client_address}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    data = [
        ["Description", "Quantity", "Price", "Amount"]
    ]

    for item in items:

        data.append([
            item["name"],
            str(item["quantity"]),
            f'₹{item["price"]:,.2f}',
            f'₹{item["amount"]:,.2f}'
        ])

    table = Table(
        data,
        colWidths=[75*mm, 25*mm, 35*mm, 35*mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#14566B")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("GRID", (0, 0), (-1, -1),
             0.5, colors.grey),

            ("ALIGN", (1, 1), (-1, -1), "CENTER"),

            ("PADDING", (0, 0), (-1, -1), 8),

            ("BACKGROUND", (0, 1), (-1, -1),
             colors.whitesmoke)
        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"<b>Subtotal:</b> ₹{subtotal:,.2f}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Tax:</b> ₹{tax_amount:,.2f}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Discount:</b> ₹{discount:,.2f}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Grand Total: ₹{total:,.2f}</b>",
            styles["Heading2"]
        )
    )

    if notes:
        story.append(Spacer(1, 15))
        story.append(
            Paragraph(
                f"<b>Notes:</b> {notes}",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Thank you for your business!",
            styles["Normal"]
        )
    )

    pdf.build(story)

    buffer.seek(0)

    return buffer.getvalue()


if st.button("Generate Invoice PDF", type="primary"):

    if not freelancer.strip():
        st.error("Please enter freelancer name.")

    elif not client.strip():
        st.error("Please enter client name.")

    else:

        pdf_file = generate_invoice()

        st.success("Invoice generated successfully!")

        st.download_button(
            label="Download Invoice PDF",
            data=pdf_file,
            file_name=f"{invoice_no}.pdf",
            mime="application/pdf"
        )
