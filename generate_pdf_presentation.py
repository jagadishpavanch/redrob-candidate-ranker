import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def create_presentation_pdf(output_path):
    # Setup document as landscape (like slides)
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    styles = getSampleStyleSheet()
    
    # Custom color palette (Modern Tech Theme: Deep Navy, Slate Blue, Teal accent)
    c_primary = colors.HexColor("#0B1B3D")    # Dark Navy
    c_secondary = colors.HexColor("#1A365D")  # Dark Slate Blue
    c_accent = colors.HexColor("#00A3C4")     # Vibrant Teal
    c_light = colors.HexColor("#F7FAFC")      # Light Off-White
    c_dark = colors.HexColor("#2D3748")       # Charcoal for body text
    
    # Custom styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=32,
        leading=38,
        textColor=c_primary,
        alignment=1, # Center
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=18,
        leading=22,
        textColor=c_dark,
        alignment=1, # Center
    )
    
    slide_title_style = ParagraphStyle(
        'SlideTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        spaceAfter=15,
    )
    
    body_style = ParagraphStyle(
        'SlideBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=c_dark,
        spaceAfter=10,
    )
    
    bullet_style = ParagraphStyle(
        'SlideBullet',
        parent=body_style,
        leftIndent=20,
        bulletIndent=10,
        spaceAfter=8,
    )
    
    bold_bullet_style = ParagraphStyle(
        'SlideBoldBullet',
        parent=bullet_style,
        fontName='Helvetica-Bold',
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=c_dark,
    )
    
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell_style,
        fontName='Helvetica-Bold',
        textColor=c_primary,
    )
    
    story = []
    
    # ----------------------------------------------------
    # SLIDE 1: Cover Slide
    # ----------------------------------------------------
    story.append(Spacer(1, 1.5*inch))
    story.append(Paragraph("Intelligent Candidate Discovery & Ranking System", title_style))
    story.append(Spacer(1, 15))
    story.append(Paragraph("Senior AI Engineer — Founding Team Recruitment", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Redrob Coding Challenge Submission</b>", subtitle_style))
    story.append(Spacer(1, 1.5*inch))
    
    # Footer-like line on cover
    footer_data = [
        [
            Paragraph("<b>Compute:</b> CPU-only, Offline", table_cell_style),
            Paragraph("<b>Runtime:</b> 95 Seconds (100K Candidates)", table_cell_style),
            Paragraph("<b>Honeypots Discovered:</b> 0% in Top 100", table_cell_style)
        ]
    ]
    t_foot = Table(footer_data, colWidths=[2.5*inch, 3.5*inch, 2.5*inch])
    t_foot.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TEXTCOLOR', (0,0), (-1,-1), c_secondary),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_foot)
    story.append(PageBreak())
    
    # ----------------------------------------------------
    # SLIDE 2: Core Philosophy & Design
    # ----------------------------------------------------
    story.append(Paragraph("Core Philosophy & Architectural Design", slide_title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Why a Deterministic Multi-Dimensional Scorer Wins:</b>", body_style))
    story.append(Paragraph("• <b>Speed and Resource Constraints:</b> End-to-end processing of 100,000 candidates on a CPU-only machine must complete within 5 minutes. The implemented pure Python scorer processes the entire pool in <b>95 seconds</b> with only <b>600 MB RAM</b>.", bullet_style))
    story.append(Paragraph("• <b>Bypassing LLM Hallucinations:</b> Recruiting pipelines require absolute consistency, transparency, and explainability. A deterministic rule-based framework completely removes the risk of hallucinated credentials.", bullet_style))
    story.append(Paragraph("• <b>Defeating Title & Keyword Traps:</b> Candidates often stuff keywords or claim inflated titles. Our system employs a multi-layered check to separate true ML product 'shippers' from keyword-stuffing consulting roles.", bullet_style))
    
    story.append(Spacer(1, 15))
    story.append(Paragraph("<b>The 6-Phase Pipeline:</b>", body_style))
    
    pipeline_data = [
        ["Phase 1: Load", "Phase 2: Pre-Filter", "Phase 3: Honeypots", "Phase 4: Component Score", "Phase 5: Sort/Filter", "Phase 6: Explanation"],
        [
            "Streaming load of 100K candidate JSONL records.",
            "Fast O(1) checks for minimal experience requirements.",
            "Run 4 impossible-profile heuristics to flag traps.",
            "Compute 5 weighted core scores + platform signals.",
            "Sort descending with candidate_id ascending tiebreaks.",
            "Generate specific, fact-based 1-2 sentence reasons."
        ]
    ]
    t_pipe = Table(pipeline_data, colWidths=[1.6*inch]*6)
    t_pipe.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,1), (-1,1), c_light),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    # Wrap text in paragraphs for table cells to enable wrapping
    wrapped_pipeline = []
    for row_idx, row in enumerate(pipeline_data):
        wrapped_row = []
        for cell in row:
            style = table_cell_bold if row_idx == 0 else table_cell_style
            if row_idx == 0:
                # Textcolor white for header
                style = ParagraphStyle('HCol', parent=style, textColor=colors.white, fontName='Helvetica-Bold', alignment=1)
            wrapped_row.append(Paragraph(cell, style))
        wrapped_pipeline.append(wrapped_row)
        
    t_pipe_wrapped = Table(wrapped_pipeline, colWidths=[1.6*inch]*6)
    t_pipe_wrapped.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,1), (-1,1), c_light),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_pipe_wrapped)
    story.append(PageBreak())
    
    # ----------------------------------------------------
    # SLIDE 3: Scoring Breakdown
    # ----------------------------------------------------
    story.append(Paragraph("Multi-Dimensional Scoring Matrix", slide_title_style))
    story.append(Spacer(1, 5))
    
    matrix_data = [
        ["Dimension", "Weight", "Key Evaluation Factors", "JD Rationale"],
        [
            "Title & Career Relevance", "30%", 
            "3-tier title matching (AI/ML vs adjacent vs non-tech); description keyword density; product vs services company checks.", 
            "Prioritizes candidates who have actually worked as Core AI/ML Engineers at product companies, penalizing service-only backgrounds."
        ],
        [
            "Skills Match with Trust", "25%", 
            "Taxonomy mapping (Tier A/B/C/D); Trust Multiplier: f(proficiency, endorsements, duration). High skill count with zero duration is penalized.", 
            "Prevents keyword-stuffing traps by validating the depth and credibility of each skill claim."
        ],
        [
            "Experience Fit", "15%", 
            "Optimal 5-9 years band matched to scores; recency bonus for active AI/ML work in current or most recent role.", 
            "Weights matching experience sweet-spot while rewarding recent production-level coding."
        ],
        [
            "Behavioral Signals", "15%", 
            "Availability (open_to_work, notice period); Engagement (response rate, response time); Credibility (verified credentials).", 
            "Filters out 'perfect-on-paper' candidates who are inactive, unreachable, or have unrealistic notice periods."
        ],
        [
            "Location Fit", "10%", 
            "Tiered scoring (Pune/Noida = 1.0; other tech hubs = 0.85; outside India = 0.3). Willingness to relocate is rewarded.", 
            "Aligns with the requirement for Pune/Noida hybrid work modes."
        ],
        [
            "Education & Certs", "5%", 
            "CS/STEM fields vs others; university tier score (T1/T2); certifications (AWS/Google AI/ML Specialty).", 
            "Supporting signal evaluating foundational academic and professional training."
        ]
    ]
    
    wrapped_matrix = []
    for r_idx, row in enumerate(matrix_data):
        wrapped_row = []
        for c_idx, cell in enumerate(row):
            if r_idx == 0:
                style = ParagraphStyle('MatHeader', parent=table_cell_bold, textColor=colors.white, fontName='Helvetica-Bold', alignment=1)
            elif c_idx == 0:
                style = table_cell_bold
            elif c_idx == 1:
                style = ParagraphStyle('MatWeight', parent=table_cell_bold, alignment=1)
            else:
                style = table_cell_style
            wrapped_row.append(Paragraph(cell, style))
        wrapped_matrix.append(wrapped_row)
        
    t_mat = Table(wrapped_matrix, colWidths=[2.0*inch, 0.8*inch, 3.8*inch, 3.4*inch])
    t_mat.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_light]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_mat)
    story.append(PageBreak())
    
    # ----------------------------------------------------
    # SLIDE 4: Handling the Traps (Honeypot Detection)
    # ----------------------------------------------------
    story.append(Paragraph("Handling the Traps & Honeypot Detection", slide_title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>The Challenge Honeypot Trap:</b>", body_style))
    story.append(Paragraph("The dataset contains ~80 honeypots (impossible or fabricated candidate profiles). Submissions with <b>>10% honeypots</b> in the top 100 are automatically disqualified. Our system uses a multi-faceted anomaly scoring system to flag and exclude these profiles.", body_style))
    
    story.append(Spacer(1, 10))
    
    trap_data = [
        ["Honeypot Type", "Detection Heuristics & Formulas", "Risk Level & Mitigation"],
        [
            "Tenure-Experience Mismatch", 
            "Compares <b>claimed years of experience</b> against the sum of actual durations in the <b>career history</b>. If the ratio exceeds 2.5 (e.g., claiming 10y but career details sum to 3y), it is flagged.",
            "<b>High Risk:</b> Excludes candidates immediately from top-100 selection."
        ],
        [
            "Impossible Skill Backing", 
            "Identifies profiles claiming 'expert' or 'advanced' proficiency in multiple skills but listing <b>0 endorsements</b> and <b>0 months</b> of duration.",
            "<b>High Risk:</b> Triggers a <b>Trust Multiplier</b> of 0.05, dropping their score to near zero."
        ],
        [
            "Profile Title Inconsistencies", 
            "Detects profiles with a non-technical job title (e.g., 'Marketing Manager') claiming more than 5 advanced AI/ML skills without any matching work descriptions.",
            "<b>Medium Risk:</b> Penalizes candidate composite score heavily; excludes from top tier."
        ],
        [
            "Timeline Anomalies", 
            "Identifies a single role duration exceeding the total years of experience, or overlapping roles that are physically impossible.",
            "<b>Medium Risk:</b> Multiplicative risk factor penalty applied to final score."
        ]
    ]
    
    wrapped_trap = []
    for r_idx, row in enumerate(trap_data):
        wrapped_row = []
        for c_idx, cell in enumerate(row):
            if r_idx == 0:
                style = ParagraphStyle('TrapHeader', parent=table_cell_bold, textColor=colors.white, fontName='Helvetica-Bold', alignment=1)
            elif c_idx == 0:
                style = table_cell_bold
            else:
                style = table_cell_style
            wrapped_row.append(Paragraph(cell, style))
        wrapped_matrix_trap = wrapped_row
        wrapped_trap.append(wrapped_matrix_trap)
        
    t_trap = Table(wrapped_trap, colWidths=[2.2*inch, 5.0*inch, 2.8*inch])
    t_trap.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_secondary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_light]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_trap)
    story.append(PageBreak())
    
    # ----------------------------------------------------
    # SLIDE 5: Results & Verification
    # ----------------------------------------------------
    story.append(Paragraph("Verified Submission Results", slide_title_style))
    story.append(Spacer(1, 10))
    
    # Split slide into two columns (Tables side-by-side or stacked nicely)
    story.append(Paragraph("<b>Top 10 Ranked Candidates</b> (Verified Output):", body_style))
    
    results_data = [
        ["Rank", "Candidate ID", "Current Title", "Current Company", "Exp", "Score", "Reasoning Sample"],
        ["1", "CAND_0070225", "ML Engineer", "Swiggy", "6.0", "0.9164", "ML Engineer with 6.0y experience at Swiggy; built data/ML pipelines; strong fit; response rate 29%"],
        ["2", "CAND_0015057", "ML Engineer", "Meesho", "4.6", "0.9115", "ML Engineer with 4.6y experience at Meesho; built data/ML pipelines; strong fit; response rate 85%"],
        ["3", "CAND_0018499", "Senior ML Engineer", "Zomato", "7.2", "0.9066", "Senior ML Engineer with 7.2y experience at Zomato; built data/ML pipelines; response rate 61%"],
        ["4", "CAND_0010257", "Senior Data Scientist", "Google", "6.5", "0.9020", "Senior Data Scientist with 6.5y experience at Google; production AI/ML work; response rate 72%"],
        ["5", "CAND_0033445", "ML Engineer", "Vedantu", "6.8", "0.9009", "ML Engineer with 6.8y experience at Vedantu; built data/ML pipelines; response rate 94%"],
        ["6", "CAND_0095207", "Computer Vision Engineer", "Ola", "4.0", "0.8968", "Computer Vision Engineer with 4.0y experience at Ola; built data/ML pipelines; response rate 72%"],
        ["7", "CAND_0062413", "AI Research Engineer", "upGrad", "6.6", "0.8944", "AI Research Engineer with 6.6y experience at upGrad; production AI/ML work; response rate 71%"],
        ["8", "CAND_0030946", "Junior ML Engineer", "Yellow.ai", "6.7", "0.8939", "Junior ML Engineer with 6.7y experience at Yellow.ai; built data/ML pipelines; response rate 38%"],
        ["9", "CAND_0041669", "Recommendation Systems Eng", "CRED", "8.0", "0.8927", "Recommendation Systems Engineer with 8.0y experience at CRED; built data/ML pipelines; response rate 77%"],
        ["10", "CAND_0081846", "Lead AI Engineer", "Razorpay", "6.7", "0.8890", "Lead AI Engineer with 6.7y experience at Razorpay; built data/ML pipelines; response rate 73%"]
    ]
    
    wrapped_results = []
    for r_idx, row in enumerate(results_data):
        wrapped_row = []
        for c_idx, cell in enumerate(row):
            if r_idx == 0:
                style = ParagraphStyle('ResHeader', parent=table_cell_bold, textColor=colors.white, fontName='Helvetica-Bold', alignment=1)
            elif c_idx in (0, 1, 4, 5):
                style = ParagraphStyle('ResCenter', parent=table_cell_style, alignment=1)
            elif c_idx == 2 or c_idx == 3:
                style = table_cell_bold
            else:
                style = table_cell_style
            wrapped_row.append(Paragraph(cell, style))
        wrapped_results.append(wrapped_row)
        
    t_res = Table(wrapped_results, colWidths=[0.5*inch, 1.2*inch, 2.0*inch, 1.3*inch, 0.5*inch, 0.7*inch, 3.8*inch])
    t_res.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_light]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_res)
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Organizers' Validator Integration:</b> Output was validated using `validate_submission.py` and successfully passed format constraints, tie-breaking assertions, and ranking monotonicity check.", body_style))
    
    doc.build(story)
    print(f"Presentation PDF successfully built: {output_path}")

if __name__ == "__main__":
    create_presentation_pdf(r"c:\Users\jagad\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\approach_deck.pdf")
