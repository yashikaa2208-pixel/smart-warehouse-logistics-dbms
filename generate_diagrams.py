import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Polygon

OUT_DIR = os.path.join(os.path.dirname(__file__), "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = "#0F172A"
BLUE = "#2563EB"
LIGHT_BLUE = "#DBEAFE"
TEAL = "#0D9488"
LIGHT_TEAL = "#CCFBF1"
AMBER = "#D97706"
LIGHT_AMBER = "#FEF3C7"
SLATE = "#475569"
BORDER = "#334155"
WHITE = "#FFFFFF"


def draw_entity(ax, x, y, w, h, label, weak=False, bg=LIGHT_BLUE, ec=NAVY):
    rect = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=bg, edgecolor=ec, linewidth=2.0, zorder=3
    )
    ax.add_patch(rect)
    if weak:
        inner = FancyBboxPatch(
            (x - w / 2 + 0.08, y - h / 2 + 0.08), w - 0.16, h - 0.16,
            boxstyle="round,pad=0.01,rounding_size=0.05",
            facecolor="none", edgecolor=ec, linewidth=1.3, zorder=4
        )
        ax.add_patch(inner)
    ax.text(x, y, label, ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY, zorder=5)


def draw_diamond(ax, x, y, w, h, label, identifying=False):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    poly = Polygon(pts, closed=True, facecolor=LIGHT_AMBER, edgecolor=AMBER, linewidth=1.8, zorder=3)
    ax.add_patch(poly)
    if identifying:
        pts2 = [(x, y + h / 2 - 0.09), (x + w / 2 - 0.13, y), (x, y - h / 2 + 0.09), (x - w / 2 + 0.13, y)]
        poly2 = Polygon(pts2, closed=True, facecolor="none", edgecolor=AMBER, linewidth=1.2, zorder=4)
        ax.add_patch(poly2)
    ax.text(x, y, label, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#78350F", zorder=5)


def draw_conn(ax, p1, p2, double=False, card="", offset=(0, 0.15)):
    x1, y1 = p1
    x2, y2 = p2
    if double:
        dx, dy = x2 - x1, y2 - y1
        length = (dx ** 2 + dy ** 2) ** 0.5 or 1.0
        nx, ny = -dy / length * 0.045, dx / length * 0.045
        ax.plot([x1 + nx, x2 + nx], [y1 + ny, y2 + ny], color=BORDER, linewidth=1.4, zorder=2)
        ax.plot([x1 - nx, x2 - nx], [y1 - ny, y2 - ny], color=BORDER, linewidth=1.4, zorder=2)
    else:
        ax.plot([x1, x2], [y1, y2], color=BORDER, linewidth=1.5, zorder=2)
    if card:
        mx, my = (x1 + x2) / 2 + offset[0], (y1 + y2) / 2 + offset[1]
        ax.text(mx, my, card, ha="center", va="center", fontsize=8, fontweight="bold", color=BLUE,
                bbox=dict(boxstyle="round,pad=0.12", facecolor=WHITE, edgecolor="none", alpha=0.85), zorder=6)


def make_er_part1():
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Entities
    draw_entity(ax, 1.5, 4.9, 2.1, 0.85, "SUPPLIER\n(PK: Supplier_ID)")
    draw_entity(ax, 6.0, 4.9, 2.2, 0.85, "PRODUCT\n(PK: Product_ID)")
    draw_entity(ax, 10.3, 4.9, 2.4, 0.85, "WAREHOUSE\n(PK: Warehouse_ID)")
    draw_entity(ax, 10.3, 1.6, 2.5, 0.9, "WAREHOUSE_STAFF\n(PK: Staff_ID)")
    draw_entity(ax, 6.0, 1.6, 2.3, 0.9, "INVENTORY\n(PK: Inventory_ID)")
    draw_entity(ax, 1.6, 1.6, 2.6, 0.95, "INVENTORY_\nTRANSACTION\n(Partial: Transaction_ID)", weak=True, bg=LIGHT_TEAL, ec=TEAL)

    # Diamonds
    draw_diamond(ax, 3.75, 4.9, 1.6, 0.9, "R1\nSUPPLIES")
    draw_diamond(ax, 10.3, 3.25, 1.7, 0.9, "R2\nEMPLOYS")
    draw_diamond(ax, 8.2, 3.25, 1.7, 0.9, "R3\nSTORES")
    draw_diamond(ax, 6.0, 3.25, 1.85, 0.95, "R4\nIS STOCKED AS")
    draw_diamond(ax, 3.85, 1.6, 1.7, 0.95, "R5\nRECORDS", identifying=True)

    # Connections
    draw_conn(ax, (2.55, 4.9), (2.95, 4.9), card="M (0,N)", offset=(0, 0.28))
    draw_conn(ax, (4.55, 4.9), (4.9, 4.9), card="N (0,N)", offset=(0, 0.28))

    draw_conn(ax, (10.3, 4.47), (10.3, 3.7), card="1 (0,N)", offset=(0.55, 0))
    draw_conn(ax, (10.3, 2.8), (10.3, 2.05), double=True, card="N (1,1)", offset=(0.55, 0))

    draw_conn(ax, (9.4, 4.47), (8.6, 3.62), card="1 (0,N)", offset=(-0.45, 0.12))
    draw_conn(ax, (7.8, 2.88), (6.95, 2.05), double=True, card="N (1,1)", offset=(0.45, -0.18))

    draw_conn(ax, (6.0, 4.47), (6.0, 3.72), card="1 (0,N)", offset=(-0.52, 0))
    draw_conn(ax, (6.0, 2.77), (6.0, 2.05), double=True, card="N (1,1)", offset=(-0.52, 0))

    draw_conn(ax, (4.85, 1.6), (4.7, 1.6), card="1 (0,N)", offset=(0.05, 0.34))
    draw_conn(ax, (3.0, 1.6), (2.9, 1.6), double=True, card="N (1,1)", offset=(0.05, 0.34))

    # Relationship attribute annotation for R1
    ax.text(3.75, 5.75, "Attributes: Supply_Price, Supply_Date, Quantity_Supplied",
            ha="center", va="center", fontsize=8, style="italic", color="#78350F",
            bbox=dict(boxstyle="round,pad=0.25", facecolor=LIGHT_AMBER, edgecolor=AMBER, linewidth=0.9))
    ax.plot([3.75, 3.75], [5.35, 5.55], color=AMBER, linewidth=1.1, linestyle="--")

    # Legend
    ax.text(0.2, 0.3,
            "Legend:  Single line = Partial (0,N)   |   Double line = Total (1,1)   |   Double box/diamond = Weak Entity / Identifying Rel.",
            fontsize=8.2, color=SLATE,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor="#CBD5E1"))

    plt.tight_layout(pad=0.2)
    plt.savefig(os.path.join(OUT_DIR, "er_part1.png"), dpi=300)
    plt.close()


def make_er_part2():
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Row 1 (top)
    draw_entity(ax, 1.5, 5.0, 2.2, 0.85, "CUSTOMER\n(PK: Customer_ID)")
    draw_entity(ax, 5.4, 5.0, 2.3, 0.85, "CUSTOMER_ORDER\n(PK: Order_ID)")
    draw_entity(ax, 9.7, 5.0, 2.4, 0.85, "ORDER_ITEM\n(Partial: Order_Item_ID)", weak=True, bg=LIGHT_TEAL, ec=TEAL)

    # Row 2 (middle)
    draw_entity(ax, 1.5, 2.9, 2.2, 0.85, "WAREHOUSE\n(PK: Warehouse_ID)")
    draw_entity(ax, 5.4, 2.9, 2.2, 0.85, "SHIPMENT\n(PK: Shipment_ID)")
    draw_entity(ax, 9.7, 2.9, 2.2, 0.85, "PRODUCT\n(PK: Product_ID)")

    # Row 3 (bottom)
    draw_entity(ax, 1.5, 0.9, 2.2, 0.85, "VEHICLE\n(PK: Vehicle_ID)")
    draw_entity(ax, 5.4, 0.9, 2.2, 0.85, "DELIVERY\n(PK: Delivery_ID)")
    draw_entity(ax, 9.7, 0.9, 2.2, 0.85, "DRIVER\n(PK: Driver_ID)")

    # Diamonds
    draw_diamond(ax, 3.45, 5.0, 1.45, 0.8, "R6\nPLACES")
    draw_diamond(ax, 7.55, 5.0, 1.55, 0.85, "R7\nCONTAINS", identifying=True)
    draw_diamond(ax, 9.7, 3.95, 1.85, 0.85, "R8\nIS ORDERED AS")
    draw_diamond(ax, 5.4, 3.95, 1.7, 0.85, "R9\nGENERATES")
    draw_diamond(ax, 3.45, 2.9, 1.55, 0.8, "R10\nDISPATCHES")
    draw_diamond(ax, 5.4, 1.9, 1.9, 0.85, "R11\nIS FULFILLED BY")
    draw_diamond(ax, 3.45, 0.9, 1.45, 0.8, "R12\nUSED FOR")
    draw_diamond(ax, 7.55, 0.9, 1.65, 0.8, "R13\nASSIGNED TO")

    # Conns
    draw_conn(ax, (2.6, 5.0), (2.72, 5.0), card="1 (0,N)", offset=(-0.1, 0.3))
    draw_conn(ax, (4.18, 5.0), (4.25, 5.0), double=True, card="N (1,1)", offset=(0.05, 0.3))

    draw_conn(ax, (6.55, 5.0), (6.77, 5.0), double=True, card="1 (1,N)", offset=(-0.05, 0.3))
    draw_conn(ax, (8.33, 5.0), (8.5, 5.0), double=True, card="N (1,1)", offset=(0.08, 0.3))

    draw_conn(ax, (9.7, 3.32), (9.7, 3.52), card="1 (0,N)", offset=(0.55, 0))
    draw_conn(ax, (9.7, 4.38), (9.7, 4.57), double=True, card="N (1,1)", offset=(0.55, 0))

    draw_conn(ax, (5.4, 4.57), (5.4, 4.38), card="1 (0,1)", offset=(0.55, 0))
    draw_conn(ax, (5.4, 3.52), (5.4, 3.32), double=True, card="1 (1,1)", offset=(0.55, 0))

    draw_conn(ax, (2.6, 2.9), (2.67, 2.9), card="1 (0,N)", offset=(-0.08, 0.3))
    draw_conn(ax, (4.23, 2.9), (4.3, 2.9), double=True, card="N (1,1)", offset=(0.05, 0.3))

    draw_conn(ax, (5.4, 2.47), (5.4, 2.33), double=True, card="1 (1,1)", offset=(0.55, 0))
    draw_conn(ax, (5.4, 1.47), (5.4, 1.33), double=True, card="1 (1,1)", offset=(0.55, 0))

    draw_conn(ax, (2.6, 0.9), (2.72, 0.9), card="1 (0,N)", offset=(-0.08, 0.3))
    draw_conn(ax, (4.18, 0.9), (4.3, 0.9), double=True, card="N (1,1)", offset=(0.05, 0.3))

    draw_conn(ax, (8.6, 0.9), (8.38, 0.9), card="1 (0,N)", offset=(0.1, 0.3))
    draw_conn(ax, (6.72, 0.9), (6.5, 0.9), double=True, card="N (1,1)", offset=(-0.05, 0.3))

    # Annotation for Customer multivalued
    ax.text(1.5, 5.75, "Multivalued: Phone_Numbers  |  Derived: Total_Amount, Total_Weight",
            ha="left", va="center", fontsize=8, style="italic", color=SLATE,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#F8FAFC", edgecolor="#CBD5E1"))

    plt.tight_layout(pad=0.2)
    plt.savefig(os.path.join(OUT_DIR, "er_part2.png"), dpi=300)
    plt.close()


def make_schema_diagram():
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(-0.35, 8.0)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    def tbl(x, y, name, cols, kind="strong"):
        bg = "#EFF6FF" if kind == "strong" else ("#CCFBF1" if kind == "weak" else "#FEF3C7")
        hdr = BLUE if kind == "strong" else (TEAL if kind == "weak" else AMBER)
        w = 2.65
        h = 0.34 + 0.23 * len(cols)
        box = FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                             facecolor=bg, edgecolor=hdr, linewidth=1.4, zorder=3)
        ax.add_patch(box)
        hbar = FancyBboxPatch((x, y - 0.34), w, 0.34, boxstyle="round,pad=0.02,rounding_size=0.04",
                              facecolor=hdr, edgecolor=hdr, linewidth=1.0, zorder=4)
        ax.add_patch(hbar)
        ax.text(x + w / 2, y - 0.17, name, ha="center", va="center", fontsize=7.6, fontweight="bold", color=WHITE, zorder=5)
        for i, c in enumerate(cols):
            ax.text(x + 0.08, y - 0.48 - i * 0.23, c, ha="left", va="center", fontsize=6.7, color=NAVY, zorder=5)
        return (x, y, w, h)

    # Column 1: Supply & Warehouse
    tbl(0.25, 7.6, "SUPPLIER", ["PK Supplier_ID", "Supplier_Name, Email [UQ]", "Contact, Phone, Address"])
    tbl(0.25, 5.65, "SUPPLIER_PRODUCT", ["PK,FK Supplier_ID", "PK,FK Product_ID", "PK Supply_Date, Price, Qty"], kind="assoc")
    tbl(0.25, 3.65, "WAREHOUSE", ["PK Warehouse_ID", "Warehouse_Name [UQ]", "City, State, Max_Cap"])
    tbl(0.25, 1.75, "WAREHOUSE_STAFF", ["PK Staff_ID", "FK Warehouse_ID", "Name, Designation, Phone"])

    # Column 2: Product & Inventory
    tbl(3.65, 7.6, "PRODUCT", ["PK Product_ID", "Product_Name, Category [UQ]", "Price, Weight, Reorder_Lvl"])
    tbl(3.65, 5.35, "INVENTORY", ["PK Inventory_ID", "FK Product_ID, Warehouse_ID", "Qty_On_Hand, Reorder_Status"])
    tbl(3.65, 2.85, "INVENTORY_TRANSACTION", ["PK,FK Inventory_ID", "PK Transaction_ID", "Type, Date, Qty_Changed"], kind="weak")

    # Column 3: Customer & Orders
    tbl(7.15, 7.6, "CUSTOMER", ["PK Customer_ID", "First/Last_Name, Email [UQ]", "Address, Reg_Date"])
    tbl(7.15, 5.75, "CUSTOMER_PHONE", ["PK,FK Customer_ID", "PK Phone_Number"], kind="assoc")
    tbl(7.15, 4.15, "CUSTOMER_ORDER", ["PK Order_ID", "FK Customer_ID", "Date, Status, Total_Amt"])
    tbl(7.15, 1.95, "ORDER_ITEM", ["PK,FK Order_ID", "PK Order_Item_ID", "FK Product_ID, Qty, Price"], kind="weak")

    # Column 4: Shipment & Delivery
    tbl(10.7, 7.6, "SHIPMENT", ["PK Shipment_ID", "FK Order_ID [UQ]", "FK Warehouse_ID, Weight, Status"])
    tbl(10.7, 5.45, "VEHICLE", ["PK Vehicle_ID", "Vehicle_Number [UQ]", "Type, Max_Load_Cap, Status"])
    tbl(10.7, 3.55, "DRIVER", ["PK Driver_ID", "Name, License_No [UQ]", "Phone, Status"])
    tbl(10.7, 1.75, "DELIVERY", ["PK Delivery_ID", "FK Shipment_ID [UQ]", "FK Vehicle_ID, Driver_ID, Status"])

    # Legend
    ax.text(7.0, 0.0,
            "Blue = Strong Entity (11)   |   Teal = Weak Entity (2)   |   Amber = M:N / Multivalued Table (2)   |   Total = 15 BCNF Relations",
            ha="center", va="center", fontsize=8, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#F1F5F9", edgecolor="#94A3B8"))

    plt.tight_layout(pad=0.2)
    plt.savefig(os.path.join(OUT_DIR, "schema_15_tables.png"), dpi=300)
    plt.close()


def make_phase4_arch():
    fig, ax = plt.subplots(figsize=(10.5, 4.4), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    def box(x, y, w, h, title, items, bg, ec):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.1",
                           facecolor=bg, edgecolor=ec, linewidth=1.8, zorder=3)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 0.3, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=ec, zorder=4)
        ax.plot([x + 0.15, x + w - 0.15], [y + h - 0.52, y + h - 0.52], color=ec, linewidth=1.0, alpha=0.5, zorder=4)
        ax.text(x + 0.18, y + h - 0.72, items, ha="left", va="top", fontsize=8.0, color=NAVY, linespacing=1.45, zorder=4)

    box(0.3, 2.75, 2.65, 1.9, "2 User Functions",
        "• fn_suggested_reorder_qty()\n   -> 2 * Reorder_Lvl - Qty\n• fn_order_total()\n   -> SUM(Qty * Price)",
        "#EFF6FF", BLUE)

    box(3.35, 2.75, 2.75, 1.9, "2 Cursors (Batch)",
        "• sp_cursor_reorder_alerts\n   -> Updates status & alerts\n• sp_cursor_reconcile_\n   order_totals -> Audits fix",
        "#CCFBF1", TEAL)

    box(6.5, 2.75, 2.65, 1.9, "2 Stored Procedures",
        "• sp_place_order\n   -> Order + Item + Stock txn\n• sp_dispatch_shipment\n   -> Capacity & fleet assign",
        "#FEF3C7", AMBER)

    box(9.45, 2.75, 2.35, 1.9, "2 Triggers (Auto)",
        "• trg_inventory_txn_\n   after_insert (Stock)\n• trg_delivery_before_\n   update (Fleet & Audit)",
        "#F3E8FF", "#7C3AED")

    # Supporting Tables Bar
    box(0.3, 0.35, 11.5, 1.55, "3 Phase-4 Supporting Tables  +  15 Phase-3 Core Tables",
        "• REORDER_ALERT (Alert_ID, Inventory_ID, Suggested_Qty, Alert_Status)   <-- Populated by sp_cursor_reorder_alerts\n"
        "• ORDER_TOTAL_AUDIT (Audit_ID, Order_ID, Old_Total, New_Total)   <-- Populated by sp_cursor_reconcile_order_totals\n"
        "• DELIVERY_AUDIT (Audit_ID, Delivery_ID, Old_Status, New_Status, Changed_By)   <-- Populated by trg_delivery_before_update",
        "#F8FAFC", SLATE)

    # Arrows
    ax.annotate("", xy=(3.3, 3.7), xytext=(2.98, 3.7), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))
    ax.annotate("", xy=(6.45, 3.7), xytext=(6.13, 3.7), arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.8))
    ax.annotate("", xy=(9.4, 3.7), xytext=(9.18, 3.7), arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.8))
    ax.annotate("", xy=(4.7, 1.95), xytext=(4.7, 2.7), arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.6))
    ax.annotate("", xy=(10.6, 1.95), xytext=(10.6, 2.7), arrowprops=dict(arrowstyle="->", color="#7C3AED", lw=1.6))

    plt.tight_layout(pad=0.2)
    plt.savefig(os.path.join(OUT_DIR, "phase4_arch.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    make_er_part1()
    make_er_part2()
    make_schema_diagram()
    make_phase4_arch()
    print("Generated all diagrams in", OUT_DIR)
