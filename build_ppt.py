import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(__file__)
DIAG_DIR = os.path.join(BASE_DIR, "diagrams")
OUT_PPT = os.path.join(BASE_DIR, "Smart_Warehouse_Logistics_DBMS_Project.pptx")

# Color Palette
NAVY = RGBColor(15, 23, 42)        # #0F172A
DARK_BLUE = RGBColor(30, 58, 138)  # #1E3A8A
BLUE = RGBColor(37, 99, 235)       # #2563EB
LIGHT_BLUE = RGBColor(239, 246, 255)
TEAL = RGBColor(13, 148, 136)      # #0D9488
LIGHT_TEAL = RGBColor(240, 253, 250)
AMBER = RGBColor(217, 119, 6)      # #D97706
LIGHT_AMBER = RGBColor(254, 243, 199)
PURPLE = RGBColor(124, 58, 237)    # #7C3AED
LIGHT_PURPLE = RGBColor(245, 243, 255)
RED = RGBColor(220, 38, 38)
LIGHT_RED = RGBColor(254, 242, 242)
GREEN = RGBColor(22, 163, 74)
LIGHT_GREEN = RGBColor(240, 253, 244)
CHARCOAL = RGBColor(30, 41, 59)
SLATE = RGBColor(100, 116, 139)
BORDER = RGBColor(203, 213, 225)
CARD_BG = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)

FONT_MAIN = "Calibri"
FONT_CODE = "Consolas"


def new_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_blank_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def add_rect(slide, x, y, w, h, fill=None, line=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.04
        except Exception:
            pass
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text_box(slide, x, y, w, h, text="", font_size=12, bold=False, color=CHARCOAL,
                 align=PP_ALIGN.LEFT, font_name=FONT_MAIN, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, font_size=11.5, color=CHARCOAL, space_after=5):
    """items: list of str or (bold_prefix, rest_text)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            prefix, rest = item
            r0 = p.add_run()
            r0.text = "• " + prefix + " "
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, title, items=None, header_color=BLUE, bg=CARD_BG,
             title_size=13.5, body_size=11, space_after=4):
    add_rect(slide, x, y, w, h, fill=bg, line=BORDER, line_pt=0.9, rounded=True)
    add_rect(slide, x, y, w, 0.38, fill=header_color, line=None, rounded=False)
    add_text_box(slide, x + 0.12, y + 0.04, w - 0.24, 0.32, title,
                 font_size=title_size, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    if items:
        add_bullets(slide, x + 0.1, y + 0.44, w - 0.2, h - 0.5, items,
                    font_size=body_size, space_after=space_after)


def add_header(slide, phase_label, title, subtitle, slide_num, total_slides=20, phase_color=BLUE):
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, fill=phase_color)
    # Phase pill
    pill = add_rect(slide, 0.55, 0.24, 2.35, 0.30, fill=phase_color, rounded=True)
    add_text_box(slide, 0.55, 0.24, 2.35, 0.30, phase_label.upper(),
                 font_size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Title & Subtitle
    add_text_box(slide, 0.55, 0.58, 12.2, 0.48, title, font_size=23, bold=True, color=NAVY)
    add_text_box(slide, 0.55, 1.03, 12.2, 0.30, subtitle, font_size=11.5, bold=False, color=SLATE)
    # Thin divider
    add_rect(slide, 0.55, 1.35, 12.23, 0.02, fill=BORDER)
    # Footer
    add_rect(slide, 0.55, 7.12, 12.23, 0.015, fill=BORDER)
    add_text_box(slide, 0.55, 7.16, 8.5, 0.26,
                 "Smart Warehouse & Logistics Management System  |  Yashika (2510993665, Sec G8)",
                 font_size=9, color=SLATE)
    add_text_box(slide, 11.4, 7.16, 1.38, 0.26, f"Slide {slide_num} / {total_slides}",
                 font_size=9, bold=True, color=SLATE, align=PP_ALIGN.RIGHT)


def add_styled_table(slide, x, y, w, h, headers, rows, col_widths=None,
                     hdr_color=NAVY, font_size=9.5, row_height=None):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table

    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = hdr_color
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Data rows
    for r_idx, row in enumerate(rows):
        bg = WHITE if r_idx % 2 == 0 else CARD_BG
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size - 0.3)
            r.font.bold = (c_idx == 0)
            r.font.color.rgb = NAVY if c_idx == 0 else CHARCOAL

    if row_height:
        for row_obj in tbl.rows:
            row_obj.height = Inches(row_height)
    return tbl_shape


# ---------------------------------------------------------
# SLIDE BUILDERS (20 SLIDES)
# ---------------------------------------------------------

def slide_01_title(prs):
    s = add_blank_slide(prs)
    add_rect(s, 0, 0, 13.333, 7.5, fill=NAVY)
    add_rect(s, 0, 0, 0.22, 7.5, fill=BLUE)
    add_rect(s, 0.22, 0, 0.08, 7.5, fill=TEAL)

    # Top tag
    add_rect(s, 0.9, 1.0, 4.3, 0.38, fill=DARK_BLUE, line=BLUE, line_pt=1.0, rounded=True)
    add_text_box(s, 0.9, 1.0, 4.3, 0.38, "DATABASE MANAGEMENT SYSTEMS PROJECT",
                 font_size=11, bold=True, color=RGBColor(147, 197, 253), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Main Title
    add_text_box(s, 0.9, 1.65, 11.4, 1.5,
                 "Smart Warehouse & Logistics\nManagement System",
                 font_size=40, bold=True, color=WHITE)
    add_text_box(s, 0.9, 3.25, 10.8, 0.55,
                 "End-to-End Database Design: Case Study, ER Modelling, BCNF Normalization & MySQL Stored Programs",
                 font_size=16, color=RGBColor(203, 213, 225))

    # Student metadata cards
    meta = [
        ("STUDENT NAME", "Yashika"),
        ("ROLL NUMBER", "2510993665"),
        ("SECTION", "G8"),
        ("SUBMISSION DATE", "16 October 2026"),
    ]
    for i, (k, v) in enumerate(meta):
        x = 0.9 + i * 2.95
        add_rect(s, x, 4.25, 2.7, 1.05, fill=RGBColor(30, 41, 59), line=RGBColor(51, 65, 85), line_pt=1.0, rounded=True)
        add_text_box(s, x + 0.16, 4.37, 2.4, 0.25, k, font_size=9.5, bold=True, color=RGBColor(148, 163, 184))
        add_text_box(s, x + 0.16, 4.68, 2.4, 0.45, v, font_size=16, bold=True, color=WHITE)

    # 4-Phase roadmap strip
    phases = [
        ("Phase 1", "Case Study & Rules", BLUE),
        ("Phase 2", "ER & Relational Schema", TEAL),
        ("Phase 3", "1NF–BCNF & SQL", AMBER),
        ("Phase 4", "Stored Programs (MySQL 8.0)", PURPLE),
    ]
    for i, (p_num, p_desc, col) in enumerate(phases):
        x = 0.9 + i * 2.95
        add_rect(s, x, 5.75, 2.7, 0.95, fill=RGBColor(15, 23, 42), line=col, line_pt=1.6, rounded=True)
        add_rect(s, x, 5.75, 2.7, 0.30, fill=col)
        add_text_box(s, x + 0.1, 5.75, 2.5, 0.30, p_num.upper(), font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text_box(s, x + 0.1, 6.12, 2.5, 0.48, p_desc, font_size=11.5, bold=True, color=RGBColor(226, 232, 240), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def slide_02_overview(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 1: Case Study", "System Overview & End-to-End Logistics Chain",
               "Complete lifecycle from supplier replenishment to last-mile customer delivery", 2, phase_color=BLUE)

    # KPI Strip
    kpis = [
        ("13", "ER Entities (11 Strong, 2 Weak)", BLUE),
        ("13", "Relationships (R1 to R13)", TEAL),
        ("24", "Validated Business Rules", AMBER),
        ("15", "BCNF Relational Tables", DARK_BLUE),
        ("8", "MySQL Stored Programs", PURPLE),
    ]
    for i, (num, lbl, col) in enumerate(kpis):
        x = 0.55 + i * 2.48
        add_rect(s, x, 1.52, 2.32, 0.95, fill=CARD_BG, line=col, line_pt=1.4, rounded=True)
        add_text_box(s, x + 0.1, 1.58, 2.12, 0.48, num, font_size=24, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_text_box(s, x + 0.08, 2.08, 2.16, 0.34, lbl, font_size=9.5, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    # Supply Chain Flow Strip
    add_text_box(s, 0.55, 2.65, 12.2, 0.32, "End-to-End Operational Flow", font_size=14, bold=True, color=NAVY)
    chain = ["Supplier", "Warehouse", "Inventory", "Order", "Shipment", "Vehicle & Driver", "Customer"]
    for i, node in enumerate(chain):
        x = 0.55 + i * 1.78
        col = BLUE if i % 2 == 0 else TEAL
        add_rect(s, x, 3.04, 1.52, 0.62, fill=col, rounded=True)
        add_text_box(s, x, 3.04, 1.52, 0.62, node, font_size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if i < len(chain) - 1:
            add_text_box(s, x + 1.52, 3.08, 0.26, 0.52, "→", font_size=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Lower 2 Cards
    add_card(s, 0.55, 3.92, 6.0, 2.98, "Core System Purpose & Major Activities", [
        ("Receiving & Stocking:", "Record goods supplied by vendors and track multi-warehouse inventory with full stock-movement history."),
        ("Reorder Monitoring:", "Detect low-stock items against Reorder_Level and generate reorder alerts."),
        ("Order Allocation:", "Process customer orders with one or more Order Items and allocate available stock."),
        ("Shipment & Dispatch:", "Pack allocated orders into 1:1 shipments after validating load weight vs. vehicle capacity."),
        ("Last-Mile Tracking:", "Assign one Vehicle and one Driver per delivery; track status end-to-end and measure performance."),
    ], header_color=BLUE, body_size=10.5)

    add_card(s, 6.78, 3.92, 6.0, 2.98, "System Stakeholders & Key User Roles", [
        ("Suppliers:", "Provide products to company warehouses with recorded supply price, date, and quantity."),
        ("Warehouse Staff:", "Managers, Inventory Clerks, and Dispatch Coordinators operating inside a single warehouse."),
        ("Inventory & Dispatch Coordinators:", "Monitor reorder alerts, allocate stock, build shipments, and dispatch vehicles."),
        ("Drivers:", "Execute last-mile deliveries assigned to available fleet vehicles."),
        ("Customers:", "Register accounts (with multiple phone numbers), place orders, and receive deliveries."),
    ], header_color=TEAL, body_size=10.5)


def slide_03_scope_refs_reviews(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 1: Case Study", "Scope Boundaries, Real-World References & Peer Reviews",
               "Functional benchmarking and iterative design refinements from peer feedback", 3, phase_color=BLUE)

    # Column 1: Scope Included vs Excluded
    add_card(s, 0.55, 1.52, 3.9, 2.65, "Scope Included", [
        "Supplier–product supply records & pricing",
        "Multi-warehouse inventory & reorder alerts",
        "Full stock-movement audit (Received, Ordered, Damaged, Returned)",
        "Customer order & order-item management",
        "Weight-vs-capacity shipment validation",
        "Vehicle/driver assignment & delivery metrics",
    ], header_color=TEAL, bg=LIGHT_TEAL, body_size=10.0, space_after=3)

    add_card(s, 0.55, 4.32, 3.9, 2.58, "Scope Excluded (Separate Systems)", [
        "Staff and driver payroll & HR records",
        "Vehicle maintenance and servicing schedules",
        "Supplier invoicing and accounts payable",
        "Customer payment and billing processing",
    ], header_color=SLATE, bg=CARD_BG, body_size=10.2, space_after=5)

    # Column 2: Real-World Functional References
    add_card(s, 4.68, 1.52, 4.05, 5.38, "Real-World Functional References", [
        ("System 1: Amazon Seller Central (FBA)", "sell.amazon.in (functional patterns only):"),
        "Inventory dashboard showing stock per product per fulfilment centre with low-stock/reorder alerts.",
        "Shipment-creation workflow grouping allocated order items prior to dispatch.",
        "Clear order-status progression (Unshipped → Shipped → Delivered).",
        ("System 2: Delivery Logistics Platform", "delivery.com (functional patterns only):"),
        "Shipment status timeline (Pickup → In Transit → Out for Delivery → Delivered).",
        "Dedicated vehicle and driver assignment for last-mile delivery runs.",
        "Delivery-performance reporting such as on-time delivery percentage.",
    ], header_color=BLUE, bg=LIGHT_BLUE, body_size=10.2, space_after=4)

    # Column 3: Peer Reviews
    add_card(s, 8.95, 1.52, 3.83, 2.65, "Peer Review 1 — Angel Bhandari", [
        ("Strength:", "Clear end-to-end flow from supplier to warehouse, order, shipment, and delivery."),
        ("Feedback:", "Clarify M:N Supplier–Product attributes & add non-negative stock constraints."),
        ("Action Taken:", "Added Supply_Price, Supply_Date, Quantity_Supplied & stock CHECK constraints."),
    ], header_color=AMBER, bg=LIGHT_AMBER, body_size=10.0, space_after=4)

    add_card(s, 8.95, 4.32, 3.83, 2.58, "Peer Review 2 — Mokshika Bajaj", [
        ("Strength:", "Complete logistics lifecycle coverage with sufficient entities for a robust ER model."),
        ("Feedback:", "Validate vehicle capacity before assignment & restrict shipment/delivery status values."),
        ("Action Taken:", "Added weight ≤ Max_Load_Capacity rule & strict domain CHECK lists."),
    ], header_color=AMBER, bg=LIGHT_AMBER, body_size=10.0, space_after=4)


def slide_04_entities_rules(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 1: Case Study", "Identified Entities, Special Attributes & Business Rules",
               "13 entities, attribute classifications, and 24 core domain business rules", 4, phase_color=BLUE)

    # Top table of 13 entities grouped
    headers = ["Domain Group", "Entity Name", "Type", "Key / Partial Key", "Key Attributes & Constraints"]
    rows = [
        ["Supply", "Supplier, Product", "Strong (2)", "Supplier_ID, Product_ID", "Unique Email; Unique (Product_Name, Category); Price/Weight > 0"],
        ["Facility", "Warehouse, Warehouse_Staff", "Strong (2)", "Warehouse_ID, Staff_ID", "Location {City, State}; Max_Storage_Capacity > 0; Designation enum"],
        ["Inventory", "Inventory", "Strong (1)", "Inventory_ID", "Unique (Product_ID, Warehouse_ID); Qty ≥ 0; Derived Qty & Reorder_Status"],
        ["Inventory", "Inventory_Transaction", "Weak (1)", "Transaction_ID (partial)", "Owner: Inventory; Type enum; Signed Quantity_Changed"],
        ["Customer", "Customer, Customer_Order", "Strong (2)", "Customer_ID, Order_ID", "Multivalued Phone_Numbers; Unique Email; Derived Total_Amount"],
        ["Order", "Order_Item", "Weak (1)", "Order_Item_ID (partial)", "Owner: Customer_Order; Quantity_Ordered > 0; Price captured at order"],
        ["Logistics", "Shipment, Vehicle, Driver, Delivery", "Strong (4)", "Shipment/Vehicle/Driver/Delivery_ID", "1:1 Order↔Shipment↔Delivery; Load ≤ Capacity; Delivery_Time > Dispatch"],
    ]
    add_styled_table(s, 0.55, 1.50, 12.23, 2.85, headers, rows,
                     col_widths=[1.25, 2.85, 1.15, 2.35, 4.63], hdr_color=NAVY, font_size=9.5)

    # Bottom 2 cards: Special Attributes + Business Rules Highlights
    add_card(s, 0.55, 4.55, 5.4, 2.38, "ER Attribute & Entity Classifications", [
        ("Weak Entities (2):", "Inventory_Transaction (owner: Inventory) & Order_Item (owner: Customer_Order)."),
        ("Composite Attributes:", "Warehouse.Location (City, State); Customer_Name, Driver_Name, Staff_Name (First, Last)."),
        ("Multivalued Attribute:", "Customer.Phone_Numbers (decomposed into CUSTOMER_PHONE)."),
        ("Derived Attributes:", "Quantity_On_Hand, Reorder_Status, Total_Amount, Shipment.Total_Weight."),
    ], header_color=TEAL, body_size=10.0, space_after=4)

    add_card(s, 6.18, 4.55, 6.6, 2.38, "Key Business Rules (24 Rules Enforced)", [
        ("Stock & Capacity (R6–R8):", "Quantity_On_Hand ≥ 0; warehouse total ≤ Max_Storage_Capacity; Reorder Required when below Reorder_Level."),
        ("Order & Shipment (R13–R19):", "Every order has ≥ 1 item; shipment created only once allocated; Total_Weight ≤ Vehicle.Max_Load_Capacity."),
        ("Scheduling & Domains (R20–R24):", "No overlapping deliveries for any vehicle or driver; strict domain lists for all 6 status/type columns."),
    ], header_color=DARK_BLUE, body_size=10.0, space_after=4)


def slide_05_er_relationships_matrix(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 2: ER Modelling", "Entity-Relationship Matrix (Relationships R1 to R13)",
               "Complete structural constraints (min, max) and participation specifications", 5, phase_color=TEAL)

    headers = ["ID", "Entity A", "Relationship", "Entity B", "Cardinality", "Constraints (A | B)", "Participation & Notes"]
    rows = [
        ["R1", "Supplier", "SUPPLIES", "Product", "M : N", "(0,N) | (0,N)", "Partial | Partial; attrs: Supply_Price, Supply_Date, Qty"],
        ["R2", "Warehouse", "EMPLOYS", "Warehouse_Staff", "1 : N", "(0,N) | (1,1)", "Partial | Total; staff belongs to 1 warehouse"],
        ["R3", "Warehouse", "STORES", "Inventory", "1 : N", "(0,N) | (1,1)", "Partial | Total; inventory held at 1 warehouse"],
        ["R4", "Product", "IS STOCKED AS", "Inventory", "1 : N", "(0,N) | (1,1)", "Partial | Total; at most 1 inventory per product-warehouse"],
        ["R5", "Inventory", "RECORDS", "Inventory_Transaction", "1 : N", "(0,N) | (1,1)", "Partial | Total; IDENTIFYING (weak entity)"],
        ["R6", "Customer", "PLACES", "Customer_Order", "1 : N", "(0,N) | (1,1)", "Partial | Total; every order placed by 1 customer"],
        ["R7", "Customer_Order", "CONTAINS", "Order_Item", "1 : N", "(1,N) | (1,1)", "Total | Total; IDENTIFYING (weak entity, ≥1 item)"],
        ["R8", "Product", "IS ORDERED AS", "Order_Item", "1 : N", "(0,N) | (1,1)", "Partial | Total; every order item references 1 product"],
        ["R9", "Customer_Order", "GENERATES", "Shipment", "1 : 1", "(0,1) | (1,1)", "Partial | Total; created once all items allocated"],
        ["R10", "Warehouse", "DISPATCHES", "Shipment", "1 : N", "(0,N) | (1,1)", "Partial | Total; shipment dispatched from 1 warehouse"],
        ["R11", "Shipment", "IS FULFILLED BY", "Delivery", "1 : 1", "(1,1) | (1,1)", "Total | Total; 1-to-1 shipment-to-delivery execution"],
        ["R12", "Vehicle", "USED FOR", "Delivery", "1 : N", "(0,N) | (1,1)", "Partial | Total; capacity must cover shipment weight"],
        ["R13", "Driver", "ASSIGNED TO", "Delivery", "1 : N", "(0,N) | (1,1)", "Partial | Total; no overlapping active deliveries"],
    ]
    add_styled_table(s, 0.55, 1.48, 12.23, 5.45, headers, rows,
                     col_widths=[0.55, 1.65, 1.65, 2.0, 1.05, 1.45, 3.88], hdr_color=TEAL, font_size=9.2)


def slide_06_er_part1(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 2: ER Modelling", "ER Diagram — Supply, Warehouse & Inventory (R1–R5)",
               "Supplier replenishment, warehouse staffing, multi-warehouse stock, and weak-entity transaction log", 6, phase_color=TEAL)

    s.shapes.add_picture(os.path.join(DIAG_DIR, "er_part1.png"), Inches(0.5), Inches(1.48), width=Inches(8.55))

    add_card(s, 9.2, 1.52, 3.58, 5.38, "Key Design Highlights (R1–R5)", [
        ("R1 SUPPLIES (M:N):", "Records Supply_Price, Supply_Date & Quantity_Supplied for each vendor-product batch."),
        ("R2 EMPLOYS (1:N):", "Composite Staff_Name & Location; every staff member is mandatory at 1 warehouse."),
        ("R3 & R4 (1:N):", "INVENTORY bridges Product & Warehouse with unique (Product_ID, Warehouse_ID)."),
        ("Derived Stock Fields:", "Quantity_On_Hand & Reorder_Status computed from transactions."),
        ("R5 RECORDS (Identifying):", "INVENTORY_TRANSACTION is existence-dependent on INVENTORY with partial key Transaction_ID."),
    ], header_color=TEAL, body_size=10.2, space_after=6)


def slide_07_er_part2(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 2: ER Modelling", "ER Diagram — Orders, Shipments & Delivery (R6–R13)",
               "Customer ordering, weak order items, 1:1 shipment/delivery pipeline, and fleet assignment", 7, phase_color=TEAL)

    s.shapes.add_picture(os.path.join(DIAG_DIR, "er_part2.png"), Inches(0.5), Inches(1.48), width=Inches(8.55))

    add_card(s, 9.2, 1.52, 3.58, 5.38, "Key Design Highlights (R6–R13)", [
        ("R6 PLACES (1:N):", "Customer has multivalued Phone_Numbers & composite Customer_Name."),
        ("R7 CONTAINS (1:N, Total):", "Mandatory on both sides: every order must have ≥ 1 ORDER_ITEM (partial key Order_Item_ID)."),
        ("R9 GENERATES (1:1):", "An order generates at most 1 shipment (0,1); every shipment serves 1 order (1,1)."),
        ("R11 IS FULFILLED BY (1:1):", "Mutual total participation (1,1) between SHIPMENT and DELIVERY."),
        ("R12 & R13 (1:N):", "Each delivery uses 1 Vehicle (capacity checked) & 1 Driver."),
    ], header_color=BLUE, body_size=10.2, space_after=6)


def slide_08_er_to_relational(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 2: Relational Schema", "ER-to-Relational Conversion & 15-Table Architecture",
               "Systematic mapping rules transforming the ER model into 15 MySQL tables", 8, phase_color=TEAL)

    add_card(s, 0.55, 1.50, 4.15, 5.42, "7 Mapping Rules Applied", [
        ("1. Strong Entities (11):", "Each becomes a table; key attribute becomes PRIMARY KEY."),
        ("2. Weak Entities (2):", "PK = Owner PK + Partial Key; ON DELETE CASCADE on owner FK."),
        ("3. 1:N Relationships:", "1-side PK added as FK on the N-side table."),
        ("4. 1:1 Relationships:", "FK placed on total-participation side & marked UNIQUE (SHIPMENT.Order_ID, DELIVERY.Shipment_ID)."),
        ("5. M:N Relationship (R1):", "Mapped to SUPPLIER_PRODUCT with relationship attributes."),
        ("6. Multivalued & Composite:", "Phone_Numbers → CUSTOMER_PHONE; composite names/locations split into atomic columns."),
        ("7. Derived Attributes:", "Retained as columns (Quantity_On_Hand, Reorder_Status, Total_Amount, Total_Weight) for schema parity."),
    ], header_color=NAVY, body_size=9.7, space_after=4)

    s.shapes.add_picture(os.path.join(DIAG_DIR, "schema_15_tables.png"), Inches(4.85), Inches(1.50), width=Inches(7.95))


def slide_09_tables_summary(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 2: Relational Schema", "Complete Relational Schema Specification (Tables 1–15)",
               "Primary keys, foreign keys, and declarative SQL CHECK/UNIQUE constraints", 9, phase_color=TEAL)

    headers = ["#", "Table Name", "Primary Key", "Foreign Keys", "Key Constraints & Checks"]
    rows = [
        ["1", "SUPPLIER", "Supplier_ID", "—", "Email NOT NULL UNIQUE"],
        ["2", "PRODUCT", "Product_ID", "—", "UNIQUE(Product_Name, Category); Price > 0; Weight > 0; Reorder_Level ≥ 0"],
        ["3", "WAREHOUSE", "Warehouse_ID", "—", "Warehouse_Name UNIQUE; Max_Storage_Capacity > 0; City & State NOT NULL"],
        ["4", "WAREHOUSE_STAFF", "Staff_ID", "Warehouse_ID → WAREHOUSE", "Designation IN ('Manager', 'Inventory Clerk', 'Dispatch Coordinator')"],
        ["5", "INVENTORY", "Inventory_ID", "Product_ID, Warehouse_ID", "UNIQUE(Product_ID, Warehouse_ID); Qty ≥ 0; Reorder_Status enum"],
        ["6", "INVENTORY_TRANSACTION", "(Inventory_ID, Transaction_ID)", "Inventory_ID (CASCADE)", "Type IN ('Received','Ordered','Damaged','Returned'); Signed Qty check"],
        ["7", "CUSTOMER", "Customer_ID", "—", "Email NOT NULL UNIQUE; Registration_Date DEFAULT CURRENT_DATE"],
        ["8", "CUSTOMER_PHONE", "(Customer_ID, Phone_Number)", "Customer_ID (CASCADE)", "Stores multivalued phone numbers atomically"],
        ["9", "CUSTOMER_ORDER", "Order_ID", "Customer_ID → CUSTOMER", "Order_Status IN ('Placed','Allocated','Shipped','Delivered','Cancelled'); Total ≥ 0"],
        ["10", "ORDER_ITEM", "(Order_ID, Order_Item_ID)", "Order_ID (CASCADE), Product_ID", "Quantity_Ordered > 0; Unit_Price_At_Order > 0"],
        ["11", "SUPPLIER_PRODUCT", "(Supplier_ID, Product_ID, Supply_Date)", "Supplier_ID, Product_ID", "Supply_Price > 0; Quantity_Supplied > 0"],
        ["12", "SHIPMENT", "Shipment_ID", "Order_ID [UQ], Warehouse_ID", "Status IN ('Prepared','Packed','Dispatched'); Total_Weight ≥ 0"],
        ["13", "VEHICLE", "Vehicle_ID", "—", "Vehicle_Number UNIQUE; Max_Load_Capacity > 0; Status enum"],
        ["14", "DRIVER", "Driver_ID", "—", "License_Number UNIQUE; Status IN ('Available','On Trip','Off Duty')"],
        ["15", "DELIVERY", "Delivery_ID", "Shipment_ID [UQ], Vehicle_ID, Driver_ID", "Delivery_Status enum; Delivery_Time IS NULL OR Delivery_Time > Dispatch_Time"],
    ]
    add_styled_table(s, 0.55, 1.46, 12.23, 5.52, headers, rows,
                     col_widths=[0.42, 2.3, 2.55, 2.55, 4.41], hdr_color=NAVY, font_size=8.7)


def slide_10_universal_and_fds(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 3: Normalization", "Universal Relation & Functional Dependencies (FD1–FD15)",
               "Conceptual UNIVERSAL_LOGISTICS_RELATION (U) and rule-derived dependencies", 10, phase_color=AMBER)

    add_card(s, 0.55, 1.48, 12.23, 1.25, "Conceptual Universal Relation: UNIVERSAL_LOGISTICS_RELATION (U)", [
        ("Purpose:", "Combines all 58 entity & relationship attributes into one conceptual relation for formal dependency analysis and normalization (never implemented physically)."),
        ("Includes:", "Supplier, Product, Warehouse, Staff, Inventory, Transaction, Customer (+ Phone), Order, Order_Item, Supply attrs, Shipment, Vehicle, Driver & Delivery attrs."),
    ], header_color=NAVY, bg=LIGHT_BLUE, body_size=9.8, space_after=2)

    headers = ["FD", "Entity / Scope", "Determinant → Dependent Attributes", "Alternate Candidate Key / Note"]
    rows = [
        ["FD1", "Supplier", "Supplier_ID → Supplier_Name, Contact_Person, Phone, Email, Address", "Email → Supplier attributes (UQ)"],
        ["FD2", "Product", "Product_ID → Product_Name, Category, Unit_Price, Unit_Weight, Reorder_Level", "(Product_Name, Category) → Product attrs"],
        ["FD3", "Replenishment", "(Supplier_ID, Product_ID, Supply_Date) → Supply_Price, Quantity_Supplied", "Composite replenishment key"],
        ["FD4", "Warehouse", "Warehouse_ID → Warehouse_Name, City, State, Max_Storage_Capacity", "Warehouse_Name → Warehouse attrs (UQ)"],
        ["FD5", "Staff", "Staff_ID → Warehouse_ID, First_Name, Last_Name, Designation, Phone", "1:N staff assignment"],
        ["FD6", "Inventory", "Inventory_ID → Product_ID, Warehouse_ID, Quantity_On_Hand, Reorder_Status", "(Product_ID, Warehouse_ID) → Inventory attrs"],
        ["FD7", "Transaction", "(Inventory_ID, Transaction_ID) → Transaction_Type, Transaction_Date, Qty_Changed", "Weak entity composite key"],
        ["FD8", "Customer", "Customer_ID → First_Name, Last_Name, Email, Address, Registration_Date", "Email → Customer attrs (UQ)"],
        ["FD9", "Cust. Phone", "Customer_ID ↠ Phone_Number (Multivalued Dependency — MVD)", "Not an ordinary FD; isolated in 1NF"],
        ["FD10–11", "Order & Item", "Order_ID → Customer_ID, Date, Status, Total; (Order_ID, Order_Item_ID) → Product, Qty, Price", "Historical Unit_Price_At_Order"],
        ["FD12–15", "Fulfilment", "Shipment_ID ↔ Order_ID; Vehicle_ID ↔ Vehicle_No; Driver_ID ↔ License_No; Delivery_ID ↔ Shipment_ID", "1:1 & unique business rules"],
    ]
    add_styled_table(s, 0.55, 2.86, 12.23, 4.10, headers, rows,
                     col_widths=[0.78, 1.35, 6.65, 3.45], hdr_color=AMBER, font_size=8.9)


def slide_11_candidate_key_closure(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 3: Normalization", "Candidate Key Identification & Attribute Closure (K⁺)",
               "Proving superkey completeness and minimality on UNIVERSAL_LOGISTICS_RELATION", 11, phase_color=AMBER)

    # Top highlight banner for K
    add_rect(s, 0.55, 1.48, 12.23, 0.78, fill=LIGHT_AMBER, line=AMBER, line_pt=1.5, rounded=True)
    add_text_box(s, 0.72, 1.53, 11.9, 0.30, "Minimal Candidate Key (7 Attributes):", font_size=11, bold=True, color=AMBER)
    add_text_box(s, 0.72, 1.82, 11.9, 0.36,
                 "K = { Order_ID, Order_Item_ID, Supplier_ID, Supply_Date, Staff_ID, Transaction_ID, Customer_Phone_Num }",
                 font_size=13, bold=True, color=NAVY, font_name=FONT_CODE)

    # Left: Step-by-step closure
    headers1 = ["Closure Step", "FDs Applied & Attributes Derived into K⁺"]
    rows1 = [
        ["1. Start", "K⁺ = {Order_ID, Order_Item_ID, Supplier_ID, Supply_Date, Staff_ID, Transaction_ID, Customer_Phone_Num}"],
        ["2. Order_ID", "FD10 & FD12 → +Customer_ID, Order_Date/Status/Total, Shipment_ID, Warehouse_ID, Shipment_Date/Weight/Status"],
        ["3. Customer_ID", "FD8 → +Customer First_Name, Last_Name, Email, Address, Registration_Date"],
        ["4. Order + Item", "FD11 & FD2 → +Product_ID, Qty_Ordered, Unit_Price_At_Order, Product_Name, Category, Price, Weight, Reorder_Level"],
        ["5. Supply & Staff", "FD1, FD3, FD5, FD4 → +Supplier attrs, Supply_Price/Qty, Staff attrs, Warehouse_Name, City, State, Capacity"],
        ["6. Inv & Delivery", "FD6, FD7, FD15, FD13, FD14 → +Inventory_ID, Qty/Status, Txn attrs, Delivery_ID, Vehicle & Driver attrs → ALL U"],
    ]
    add_styled_table(s, 0.55, 2.40, 6.25, 4.52, headers1, rows1,
                     col_widths=[1.45, 4.80], hdr_color=NAVY, font_size=8.9)

    # Right: Minimality check
    headers2 = ["Removed Attr.", "Why Remaining Set Fails to Determine U"]
    rows2 = [
        ["Order_ID", "Cannot derive order, customer, order-item, or shipment attributes."],
        ["Order_Item_ID", "Cannot uniquely identify line item, product, quantity, or price."],
        ["Supplier_ID", "Cannot identify supplier details or replenishment record."],
        ["Supply_Date", "Cannot identify unique supply event under FD3."],
        ["Staff_ID", "Cannot identify staff record or assigned warehouse."],
        ["Transaction_ID", "Cannot uniquely identify inventory transaction under FD7."],
        ["Customer_Phone_Num", "MVD FD9: cannot distinguish specific phone tuple in U."],
    ]
    add_styled_table(s, 7.0, 2.40, 5.78, 4.52, headers2, rows2,
                     col_widths=[1.88, 3.90], hdr_color=TEAL, font_size=9.1)


def slide_12_normalization_steps(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 3: Normalization", "Step-by-Step Decomposition: 1NF → 2NF → 3NF → BCNF",
               "Eliminating repeating groups, partial dependencies, transitive dependencies, and non-superkey determinants", 12, phase_color=AMBER)

    stages = [
        ("1NF — Atomic Values", BLUE, LIGHT_BLUE, [
            ("Rule:", "Every attribute must hold atomic values; no repeating groups."),
            ("Violation:", "Customer.Phone_Numbers is multivalued (FD9: Customer_ID ↠ Phone_Number)."),
            ("Fix:", "Split into CUSTOMER(Customer_ID, ...) and CUSTOMER_PHONE(Customer_ID, Phone_Number)."),
        ]),
        ("2NF — No Partial Deps.", TEAL, LIGHT_TEAL, [
            ("Rule:", "In 1NF, every non-prime attribute depends on the whole candidate key."),
            ("Violation:", "Supplier_ID → Supplier details; Product_ID → Product details; Warehouse_ID → Warehouse details."),
            ("Fix:", "Extract SUPPLIER, PRODUCT, WAREHOUSE, CUSTOMER, VEHICLE, DRIVER; keep composite keys in SUPPLIER_PRODUCT, ORDER_ITEM, INVENTORY_TRANSACTION."),
        ]),
        ("3NF — No Transitive Deps.", AMBER, LIGHT_AMBER, [
            ("Rule:", "In 2NF, no non-prime attribute transitively depends on a candidate key."),
            ("Violation:", "Staff_ID → Warehouse_ID → Warehouse_Name, City, State, Max_Storage_Capacity."),
            ("Fix:", "Separate WAREHOUSE & WAREHOUSE_STAFF; similarly isolate CUSTOMER_ORDER, SHIPMENT, DELIVERY, INVENTORY."),
        ]),
        ("BCNF — Superkey Determinants", PURPLE, LIGHT_PURPLE, [
            ("Rule:", "For every non-trivial FD X → Y, X must be a superkey."),
            ("Verification:", "Alternate keys (Email, (Product_Name, Category), Warehouse_Name, Vehicle_Number, License_Number, 1:1 FKs) are all candidate keys."),
            ("Result:", "All 15 tables satisfy BCNF under the stated business rules."),
        ]),
    ]

    for i, (title, col, bg, items) in enumerate(stages):
        x = 0.55 + i * 3.12
        add_card(s, x, 1.52, 2.94, 4.45, title, items, header_color=col, bg=bg, title_size=12, body_size=10.0, space_after=6)
        if i < 3:
            add_text_box(s, x + 2.93, 3.45, 0.20, 0.4, "→", font_size=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    add_rect(s, 0.55, 6.12, 12.23, 0.80, fill=NAVY, rounded=True)
    add_text_box(s, 0.75, 6.20, 11.83, 0.65,
                 "Final Normalized Output: 15 BCNF Tables  |  Zero Redundancy  |  Lossless-Join & Dependency-Preserving Schema",
                 font_size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def slide_13_sql_and_joins(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 3: SQL Implementation", "DDL Deployment, Sample Data & Analytical JOIN Queries",
               "Parent-before-child table creation and multi-table JOIN outputs in MySQL", 13, phase_color=AMBER)

    add_card(s, 0.55, 1.48, 4.35, 2.52, "Schema Deployment & Referential Integrity", [
        ("Database:", "warehouse_logistics (15 tables created in parent-before-child order)."),
        ("Cascade Rules:", "ON UPDATE CASCADE on all FKs; ON DELETE CASCADE on weak entities (INVENTORY_TRANSACTION, ORDER_ITEM, CUSTOMER_PHONE); ON DELETE RESTRICT on master data."),
        ("Sample Records:", "2+ rows per table seeded in dependency order (IDs 1–2, 101–901)."),
    ], header_color=NAVY, body_size=9.8, space_after=4)

    # Query 9.2 Card + Output
    add_card(s, 0.55, 4.15, 4.35, 2.78, "Query 9.2: Inventory & Reorder Alert (3-Table JOIN)", [
        ("Tables:", "INVENTORY JOIN PRODUCT JOIN WAREHOUSE"),
        ("Logic:", "Suggested_Replenish_Units = (Reorder_Level × 2 - Qty_On_Hand) when Qty ≤ Reorder_Level."),
    ], header_color=TEAL, body_size=9.8, space_after=3)
    add_styled_table(s, 0.68, 5.48, 4.10, 1.28,
                     ["Product", "Qty", "Lvl", "Status", "Replenish"],
                     [
                         ["9001 Laptop", "3", "5", "Reorder Req.", "7"],
                         ["9002 Keyboard", "20", "10", "Sufficient", "0"],
                     ],
                     col_widths=[1.25, 0.48, 0.48, 1.05, 0.84], hdr_color=TEAL, font_size=8.5)

    # Right: Query 9.1 (8-table JOIN) + Output Table
    add_card(s, 5.12, 1.48, 7.66, 5.45, "Query 9.1: End-to-End Customer Order Fulfilment (8-Table JOIN)", [
        ("Joins:", "CUSTOMER_ORDER → CUSTOMER → ORDER_ITEM → PRODUCT → LEFT JOIN SHIPMENT → DELIVERY → VEHICLE → DRIVER"),
        ("Purpose:", "Traces every order line from customer placement and unit price through shipment, vehicle, driver, and delivery timestamp."),
    ], header_color=BLUE, body_size=10.2, space_after=4)

    add_styled_table(s, 5.28, 3.05, 7.34, 2.45,
                     ["Order_ID", "Customer", "Order_Status", "Product", "Qty", "Subtotal", "Vehicle", "Driver", "Delivery_Status"],
                     [
                         ["9001", "Anjali Sharma", "Shipped", "Laptop", "2", "100000.00", "PB01AB9001", "Rahul Kumar", "Delivered"],
                         ["9001", "Anjali Sharma", "Shipped", "Keyboard", "1", "1500.00", "PB01AB9001", "Rahul Kumar", "Delivered"],
                         ["9002", "Karan Singh", "Delivered", "Keyboard", "3", "4500.00", "PB01CD9002", "Aman Verma", "Delivered"],
                     ],
                     col_widths=[0.70, 1.08, 0.86, 0.76, 0.40, 0.84, 0.94, 0.92, 0.84], hdr_color=BLUE, font_size=8.3)

    add_text_box(s, 5.28, 5.68, 7.34, 1.05,
                 "Execution Note: Verified in MySQL Workbench Result Grid — calculates Line_Subtotal = Quantity_Ordered × Unit_Price_At_Order and correlates last-mile delivery timestamps.",
                 font_size=9.8, color=SLATE)


def slide_14_phase4_architecture(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 4: Stored Programs", "MySQL 8.0 Applied Stored Programs Architecture",
               "8 automated database programs, 3 audit/alert tables, and structured exception handling", 14, phase_color=PURPLE)

    s.shapes.add_picture(os.path.join(DIAG_DIR, "phase4_arch.png"), Inches(0.55), Inches(1.45), width=Inches(12.23))

    # Bottom 2 cards: Execution Order + Exception Handling
    add_card(s, 0.55, 5.10, 4.9, 1.85, "6-Step Creation Dependency Order", [
        ("1–2:", "Phase 3 Schema & Data → 3 Extra Supporting Tables + Seed Rows (103, 303, 503, 603)."),
        ("3–4:", "User Functions (5, 6) → Triggers (7, 8) that fire on procedure DML."),
        ("5–6:", "Cursors (1, 2) calling functions → Stored Procedures (3, 4) firing triggers."),
    ], header_color=NAVY, body_size=9.5, space_after=3)

    add_card(s, 5.68, 5.10, 7.1, 1.85, "Exception Handling & Concurrency Controls", [
        ("Handlers:", "CONTINUE HANDLER FOR NOT FOUND (loop termination) & EXIT HANDLER FOR SQLEXCEPTION (ROLLBACK + RESIGNAL / GET DIAGNOSTICS)."),
        ("Validation & Atomicity:", "SIGNAL SQLSTATE '45000' enforces business rules; START TRANSACTION / COMMIT / ROLLBACK + SELECT ... FOR UPDATE prevent race conditions."),
    ], header_color=PURPLE, body_size=9.5, space_after=3)


def slide_15_cursors(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 4: Stored Programs", "Cursor Programs — Batch Inventory & Order Reconciliation",
               "Row-by-row processing with DECLARE, OPEN, FETCH, CLOSE and duplicate/audit guards", 15, phase_color=TEAL)

    # Left: Cursor 1
    add_card(s, 0.55, 1.50, 5.95, 5.42, "Program 1: sp_cursor_reorder_alerts (OUT p_alerts_created)", [
        ("Aim:", "Inspect every INVENTORY row, sync Reorder_Status, and insert non-duplicate REORDER_ALERT entries."),
        ("Logic:", "Calls fn_suggested_reorder_qty(Inventory_ID); if > 0, sets status = 'Reorder Required' & checks NOT EXISTS open alert."),
        ("Exception Handling:", "NOT FOUND sets v_done = 1; SQLEXCEPTION triggers ROLLBACK, returns -1, and RESIGNALs."),
    ], header_color=TEAL, body_size=10.0, space_after=4)
    add_styled_table(s, 0.72, 4.18, 5.61, 2.55,
                     ["Run / Inventory", "Qty / Lvl", "Suggested_Qty", "Reorder_Status", "Alerts Created"],
                     [
                         ["301 (Laptop)", "8 / 10", "12", "Reorder Required", "Alert #3 (Open)"],
                         ["302 (Chair)", "20 / 5", "0", "Sufficient", "—"],
                         ["303 (Mouse)*", "4 / 15", "26", "Fixed → Reorder Req.", "Alert #4 (Open)"],
                         ["Run 1 vs Run 2", "—", "—", "Idempotent check", "2 (Run 1) | 0 (Run 2)"],
                     ],
                     col_widths=[1.32, 0.80, 1.00, 1.38, 1.11], hdr_color=TEAL, font_size=8.6)

    # Right: Cursor 2
    add_card(s, 6.75, 1.50, 6.03, 5.42, "Program 2: sp_cursor_reconcile_order_totals (checked, corrected)", [
        ("Aim:", "Compare stored CUSTOMER_ORDER.Total_Amount against SUM of ORDER_ITEM lines and log fixes."),
        ("Logic:", "Filters out Cancelled & itemless orders; calls fn_order_total(Order_ID); inserts mismatch into ORDER_TOTAL_AUDIT."),
        ("Exception Handling:", "ROLLBACK & both OUT params = -1 on SQLEXCEPTION; prevents half-reconciled ledgers."),
    ], header_color=BLUE, body_size=10.0, space_after=4)
    add_styled_table(s, 6.92, 4.18, 5.69, 2.55,
                     ["Order_ID", "Stored Total", "Calculated Total", "Action & Audit Log"],
                     [
                         ["501 (Shipped)", "55000.00", "55000.00", "Matched — no change"],
                         ["502 (Placed)", "4500.00", "4500.00", "Matched — no change"],
                         ["503 (Placed)*", "1000.00", "9000.00", "Updated; Audit #1 (1000→9000)"],
                         ["Batch Summary", "Checked: 3", "Corrected: 1", "100% order-item consistency"],
                     ],
                     col_widths=[1.25, 1.05, 1.20, 2.19], hdr_color=BLUE, font_size=8.6)


def slide_16_procedures(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 4: Stored Programs", "Stored Procedures — Atomic Order Placement & Dispatch",
               "Multi-table transactional workflows with row locking (FOR UPDATE) and GET DIAGNOSTICS", 16, phase_color=AMBER)

    # Left: Procedure 3
    add_card(s, 0.55, 1.50, 5.95, 5.42, "Program 3: sp_place_order", [
        ("Inputs / Outputs:", "IN (customer, product, warehouse, qty) → OUT (p_order_id, p_message)."),
        ("Workflow:", "Validates qty > 0, customer & product existence; locks INVENTORY (FOR UPDATE) & verifies stock; creates CUSTOMER_ORDER + ORDER_ITEM + 'Ordered' INVENTORY_TRANSACTION (fires Trigger 7) + updates Total_Amount."),
    ], header_color=AMBER, body_size=9.9, space_after=4)
    add_styled_table(s, 0.72, 4.12, 5.61, 2.60,
                     ["Test Call", "Result (OUT)", "Database Effect"],
                     [
                         ["(402, 102, 2, 3)", "Order 504 | SUCCESS", "Total 13500.00; Inv 302: 20 → 17; Txn #2"],
                         ["(402, 102, 2, 500)", "NULL | FAILED", "Insufficient stock in selected warehouse"],
                         ["(999, 102, 2, 1)", "NULL | FAILED", "Customer does not exist (rolled back)"],
                     ],
                     col_widths=[1.50, 1.75, 2.36], hdr_color=AMBER, font_size=8.6)

    # Right: Procedure 4
    add_card(s, 6.75, 1.50, 6.03, 5.42, "Program 4: sp_dispatch_shipment", [
        ("Inputs / Outputs:", "IN (shipment_id, vehicle_id, driver_id) → OUT (p_delivery_id, p_message)."),
        ("Workflow:", "Locks SHIPMENT, VEHICLE, DRIVER (FOR UPDATE); checks 1:1 no prior delivery, both 'Available', Total_Weight ≤ Max_Load_Capacity; inserts DELIVERY ('In Transit') & updates 4 tables atomically."),
    ], header_color=DARK_BLUE, body_size=9.9, space_after=4)
    add_styled_table(s, 6.92, 4.12, 5.69, 2.60,
                     ["Test Call", "Result (OUT)", "Database Effect"],
                     [
                         ["(602, 701, 802)", "NULL | FAILED", "Vehicle 701 not available (On Trip)"],
                         ["(602, 702, 802)", "Delivery 902 | SUCCESS", "702/802→On Trip; Ship 602→Dispatched; Ord 502→Shipped"],
                         ["(602, 702, 802) 2x", "NULL | FAILED", "Shipment already has a delivery"],
                     ],
                     col_widths=[1.50, 1.75, 2.44], hdr_color=DARK_BLUE, font_size=8.5)


def slide_17_functions(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 4: Stored Programs", "User-Defined Functions — Reusable Business Calculations",
               "Deterministic READS SQL DATA functions invoked in SQL queries, cursors, and procedures", 17, phase_color=BLUE)

    # Left: Function 5
    add_card(s, 0.55, 1.50, 5.95, 5.42, "Program 5: fn_suggested_reorder_qty(p_inventory_id INT)", [
        ("Returns:", "INT — Centralizes the reorder replenishment rule from Phase 3."),
        ("Business Rule:", "If Quantity_On_Hand ≤ Reorder_Level → (Reorder_Level × 2) - Quantity_On_Hand; else 0."),
        ("Error Handling:", "NULL input → SIGNAL '45000' (Error 1644); missing Inventory_ID → returns -1 via NOT FOUND handler."),
        ("Reused By:", "sp_cursor_reorder_alerts & inventory reporting queries."),
    ], header_color=BLUE, body_size=9.9, space_after=4)
    add_styled_table(s, 0.72, 4.55, 5.61, 2.18,
                     ["Input / Query", "Qty / Lvl", "Returned Output"],
                     [
                         ["301 (Laptop)", "8 / 10", "12"],
                         ["302 (Office Chair)", "17 / 5", "0"],
                         ["303 (Wireless Mouse)", "4 / 15", "26"],
                         ["999 (Unknown) / NULL", "—", "-1  /  Error 1644: must not be NULL"],
                     ],
                     col_widths=[1.85, 0.90, 2.86], hdr_color=BLUE, font_size=8.7)

    # Right: Function 6
    add_card(s, 6.75, 1.50, 6.03, 5.42, "Program 6: fn_order_total(p_order_id INT)", [
        ("Returns:", "DECIMAL(12,2) — Computes COALESCE(SUM(Quantity_Ordered × Unit_Price_At_Order), 0)."),
        ("Validation:", "Checks Order_ID IS NOT NULL and verifies existence in CUSTOMER_ORDER before summing."),
        ("Error Handling:", "SIGNAL '45000' raises 'Order does not exist' so invalid IDs never silently return 0."),
        ("Reused By:", "sp_cursor_reconcile_order_totals & sp_place_order."),
    ], header_color=TEAL, body_size=9.9, space_after=4)
    add_styled_table(s, 6.92, 4.55, 5.69, 2.18,
                     ["Order_ID", "Stored Total", "Calculated Output"],
                     [
                         ["501", "55000.00", "55000.00"],
                         ["502", "4500.00", "4500.00"],
                         ["503 / 504", "9000.00 / 13500.00", "9000.00 / 13500.00"],
                         ["999 (Unknown)", "—", "Error 1644: Order does not exist"],
                     ],
                     col_widths=[1.45, 1.75, 2.49], hdr_color=TEAL, font_size=8.7)


def slide_18_triggers(prs):
    s = add_blank_slide(prs)
    add_header(s, "Phase 4: Stored Programs", "Database Triggers — Real-Time Stock & Delivery Governance",
               "Automatic enforcement on DML events using NEW/OLD row images and SIGNAL SQLSTATE '45000'", 18, phase_color=PURPLE)

    # Left: Trigger 7
    add_card(s, 0.55, 1.50, 5.95, 5.42, "Program 7: trg_inventory_txn_after_insert", [
        ("Event:", "AFTER INSERT ON INVENTORY_TRANSACTION (FOR EACH ROW)."),
        ("Guard:", "Locks INVENTORY row (FOR UPDATE); if (Qty + NEW.Quantity_Changed) < 0 → SIGNAL '45000' cancels insert."),
        ("Automation:", "Updates Quantity_On_Hand & automatically flips Reorder_Status ('Reorder Required' vs 'Sufficient')."),
    ], header_color=PURPLE, body_size=9.9, space_after=4)
    add_styled_table(s, 0.72, 4.18, 5.61, 2.52,
                     ["Action on Inv 303 (Start: Qty=4, Reorder Req.)", "Outcome"],
                     [
                         ["INSERT ('Received', +20)", "Accepted → Qty=24, Status='Sufficient'"],
                         ["INSERT ('Damaged', -50)", "Error 1644: Insufficient stock; row rejected"],
                         ["Post-check Count", "Still 2 txn rows; Qty remains 24"],
                     ],
                     col_widths=[2.75, 2.86], hdr_color=PURPLE, font_size=8.6)

    # Right: Trigger 8
    add_card(s, 6.75, 1.50, 6.03, 5.42, "Program 8: trg_delivery_before_update", [
        ("Event:", "BEFORE UPDATE ON DELIVERY (FOR EACH ROW)."),
        ("Guards:", "FIELD() blocks backward status transitions & blocks Vehicle_ID changes once 'Delivered'."),
        ("Automation:", "Logs every transition to DELIVERY_AUDIT (USER()); on 'Delivered', sets Delivery_Time = NOW(), frees VEHICLE & DRIVER ('Available'), marks CUSTOMER_ORDER 'Delivered'."),
    ], header_color=NAVY, body_size=9.7, space_after=3)
    add_styled_table(s, 6.92, 4.32, 5.69, 2.38,
                     ["Update on Delivery 902", "Observed Result"],
                     [
                         ["→ 'Out for Delivery'", "Allowed; Audit #1 (root@localhost)"],
                         ["→ 'Delivered'", "Audit #2; Delivery_Time set; 702 & 802 Available; Order 502 Delivered"],
                         ["→ 'In Transit' (backward)", "Error 1644: delivery cannot move backwards"],
                     ],
                     col_widths=[1.95, 3.74], hdr_color=NAVY, font_size=8.5)


def slide_19_summary_takeaways(prs):
    s = add_blank_slide(prs)
    add_header(s, "Project Synthesis", "End-to-End Automation Summary & Engineering Takeaways",
               "How Phases 1–4 integrate into a reliable, audit-ready logistics database", 19, phase_color=DARK_BLUE)

    headers = ["Program", "Type", "Automated Workflow", "Key Reliability Benefit"]
    rows = [
        ["sp_cursor_reorder_alerts", "Cursor", "Low-stock scan, status sync & alert creation", "Idempotent (0 duplicates); prevents stockouts"],
        ["sp_cursor_reconcile_order_totals", "Cursor", "Active order total vs. line-item audit", "Auto-corrects drift; writes ORDER_TOTAL_AUDIT"],
        ["sp_place_order", "Procedure", "Customer/stock check, order + item + stock txn", "Atomic COMMIT/ROLLBACK; row-locked stock"],
        ["sp_dispatch_shipment", "Procedure", "Capacity, vehicle & driver dispatch check", "Prevents double-booking; updates 4 tables"],
        ["fn_suggested_reorder_qty", "Function", "Centralized reorder quantity formula", "Single source of truth across queries & cursors"],
        ["fn_order_total", "Function", "Sum of Quantity_Ordered × Unit_Price_At_Order", "Consistent billing & audit verification"],
        ["trg_inventory_txn_after_insert", "Trigger", "Real-time stock math & Reorder_Status update", "Zero negative stock; no stale inventory counts"],
        ["trg_delivery_before_update", "Trigger", "Forward-only status, fleet release & audit log", "Protects completed trips; frees fleet instantly"],
    ]
    add_styled_table(s, 0.55, 1.48, 12.23, 3.88, headers, rows,
                     col_widths=[2.65, 1.05, 4.35, 4.18], hdr_color=NAVY, font_size=9.1)

    add_card(s, 0.55, 5.52, 12.23, 1.42, "Key Architectural & Implementation Takeaways", [
        ("Database-Enforced Integrity:", "Business rules live inside BCNF constraints, triggers, and procedures — independent of external application code."),
        ("Cross-Platform SQL Hygiene:", "Consistent UPPERCASE table identifiers ensure portability across Windows and case-sensitive Linux MySQL servers."),
    ], header_color=TEAL, bg=LIGHT_TEAL, body_size=10.2, space_after=3)


def slide_20_thank_you(prs):
    s = add_blank_slide(prs)
    add_rect(s, 0, 0, 13.333, 7.5, fill=NAVY)
    add_rect(s, 0, 0, 0.22, 7.5, fill=TEAL)
    add_rect(s, 0.22, 0, 0.08, 7.5, fill=BLUE)

    add_text_box(s, 1.0, 2.0, 11.3, 1.0, "Thank You!", font_size=46, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(s, 1.0, 3.05, 11.3, 0.55,
                 "Smart Warehouse & Logistics Management System — DBMS Project (Phases 1–4)",
                 font_size=18, color=RGBColor(147, 197, 253), align=PP_ALIGN.CENTER)

    add_rect(s, 3.1, 4.05, 7.1, 1.35, fill=RGBColor(30, 41, 59), line=BLUE, line_pt=1.2, rounded=True)
    add_text_box(s, 3.2, 4.22, 6.9, 0.40,
                 "Presented by: Yashika  |  Roll No.: 2510993665  |  Section: G8",
                 font_size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(s, 3.2, 4.72, 6.9, 0.40,
                 "13 Entities  •  13 Relationships  •  15 BCNF Tables  •  8 MySQL 8.0 Stored Programs",
                 font_size=11.5, color=RGBColor(203, 213, 225), align=PP_ALIGN.CENTER)

    add_text_box(s, 1.0, 5.95, 11.3, 0.45, "Questions & Discussion",
                 font_size=15, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER)


def build_all():
    prs = new_prs()
    slide_01_title(prs)
    slide_02_overview(prs)
    slide_03_scope_refs_reviews(prs)
    slide_04_entities_rules(prs)
    slide_05_er_relationships_matrix(prs)
    slide_06_er_part1(prs)
    slide_07_er_part2(prs)
    slide_08_er_to_relational(prs)
    slide_09_tables_summary(prs)
    slide_10_universal_and_fds(prs)
    slide_11_candidate_key_closure(prs)
    slide_12_normalization_steps(prs)
    slide_13_sql_and_joins(prs)
    slide_14_phase4_architecture(prs)
    slide_15_cursors(prs)
    slide_16_procedures(prs)
    slide_17_functions(prs)
    slide_18_triggers(prs)
    slide_19_summary_takeaways(prs)
    slide_20_thank_you(prs)
    prs.save(OUT_PPT)
    print("Saved presentation to:", OUT_PPT)


if __name__ == "__main__":
    build_all()
