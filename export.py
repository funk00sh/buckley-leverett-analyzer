"""PDF report generation for Buckley-Leverett analysis results."""

import io
import os
import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
    PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def generate_pdf(filepath, results, params, plot_tabs):
    """Generate a PDF report with all plots and results."""
    doc = SimpleDocTemplate(
        filepath, pagesize=letter,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Title'],
        fontSize=20, textColor=colors.HexColor('#00bcd4'),
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#808080'),
        spaceAfter=18, alignment=TA_CENTER
    )

    heading_style = ParagraphStyle(
        'CustomHeading', parent=styles['Heading2'],
        fontSize=14, textColor=colors.HexColor('#00bcd4'),
        spaceBefore=12, spaceAfter=6
    )

    normal_style = ParagraphStyle(
        'CustomNormal', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#333333')
    )

    elements = []

    # Title
    elements.append(Paragraph("Buckley-Leverett Analysis Report", title_style))
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elements.append(Paragraph(f"Generated: {now}", subtitle_style))

    # Input parameters table
    elements.append(Paragraph("Input Parameters", heading_style))

    param_data = [
        ["Parameter", "Symbol", "Value", "Unit"],
        ["Connate Water Saturation", "Swc", f"{params.Swc:.3f}", "fraction"],
        ["Residual Oil Saturation", "Sor", f"{params.Sor:.3f}", "fraction"],
        ["End-pt Water Rel. Perm.", "krw\u00b0", f"{params.krw_end:.3f}", "-"],
        ["End-pt Oil Rel. Perm.", "kro\u00b0", f"{params.kro_end:.3f}", "-"],
        ["Corey Water Exponent", "nw", f"{params.nw:.1f}", "-"],
        ["Corey Oil Exponent", "no", f"{params.no:.1f}", "-"],
        ["Water Viscosity", "\u03bcw", f"{params.mu_w:.1f}", "cp"],
        ["Oil Viscosity", "\u03bco", f"{params.mu_o:.1f}", "cp"],
        ["Porosity", "\u03c6", f"{params.phi:.3f}", "fraction"],
        ["Cross-sectional Area", "A", f"{params.area:.0f}", "ft\u00b2"],
        ["Reservoir Length", "L", f"{params.length:.0f}", "ft"],
        ["Injection Rate", "qt", f"{params.qt:.0f}", "RB/day"],
        ["Initial Water Saturation", "Swi", f"{params.Swi:.3f}", "fraction"],
    ]

    param_table = Table(param_data, colWidths=[2.5 * inch, 0.8 * inch, 1.0 * inch, 0.8 * inch])
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f3460')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#ffffff')),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (2, 0), (3, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.HexColor('#f8f8f8'), colors.HexColor('#ffffff')]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(param_table)
    elements.append(Spacer(1, 12))

    # Key results table
    elements.append(Paragraph("Key Results", heading_style))

    tBT_str = f"{results.tBT:.1f}" if results.tBT < 1e6 else "N/A"
    results_data = [
        ["Parameter", "Value", "Unit"],
        ["Shock Front Saturation (Swf)", f"{results.Swf:.4f}", "fraction"],
        ["Avg. Water Sat. at BT (\u0100w)", f"{results.Sw_avg:.4f}", "fraction"],
        ["Breakthrough Time (tBT)", tBT_str, "days"],
        ["Recovery at Breakthrough", f"{results.RF_BT:.1f}", "% OOIP"],
        ["Recovery at 1.0 PVI", f"{results.RF_1PVI:.1f}", "% OOIP"],
        ["fw at Breakthrough", f"{results.fw_BT:.4f}", "fraction"],
        ["Front Velocity (vf)", f"{results.vf:.2f}", "ft/day"],
    ]

    results_table = Table(results_data, colWidths=[2.8 * inch, 1.2 * inch, 0.8 * inch])
    results_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00bcd4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#ffffff')),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (1, 1), (1, -1), 'Helvetica-Bold'),
        ('ALIGN', (1, 0), (2, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.HexColor('#e8f8f8'), colors.HexColor('#ffffff')]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(results_table)

    # Plots
    plot_titles = [
        "Relative Permeability Curves",
        "Fractional Flow Curve",
        "Fractional Flow Derivative",
        "Saturation Profile",
        "Recovery Factor vs PVI"
    ]

    for i, tab in enumerate(plot_tabs):
        elements.append(PageBreak())
        elements.append(Paragraph(plot_titles[i], heading_style))

        buf = io.BytesIO()
        # Save with white background for PDF readability
        tab.fig.savefig(buf, format='png', dpi=150, bbox_inches='tight',
                        facecolor='white', edgecolor='none')
        buf.seek(0)

        img = Image(buf, width=6.5 * inch, height=4.0 * inch)
        elements.append(img)
        elements.append(Spacer(1, 8))

    # Footer
    elements.append(Spacer(1, 24))
    footer_style = ParagraphStyle(
        'Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.HexColor('#aaaaaa'),
        alignment=TA_CENTER
    )
    elements.append(Paragraph(
        "Buckley-Leverett Analyzer | Petroleum Reservoir Engineering Analysis Tool",
        footer_style
    ))

    doc.build(elements)
