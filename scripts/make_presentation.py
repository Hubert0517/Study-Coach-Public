"""[LEGACY / ARCHIVED SCRIPT] Initial prototype slide deck generator.

NOTE: This script generates an early draft version of the presentation slides
(`COMP4431_StudyCoach_Presentation_LegacyDraft.pptx`) and does NOT match the
final edited presentation deck. It is retained in `scripts/` for historical
reference only; do not use it to overwrite the final presentation slides.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / 'COMP4431_StudyCoach_Presentation_LegacyDraft.pptx'
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
NAVY = (10,16,32)
PANEL = (20,30,50)
PANEL2 = (26,37,62)
PANEL3 = (40,51,79)
WHITE = (242,245,255)
MUTED = (168,184,213)
PURPLE = (168,139,250)
CYAN = (101,226,220)
GREEN = (111,224,175)
GOLD = (251,202,112)
RED = (242,123,137)
BORDER = (48,64,91)

def c(t): return RGBColor(*t)

def bg(slide, label=None, num=None):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb=c(NAVY)
    bar=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,Inches(.07))
    bar.fill.solid(); bar.fill.fore_color.rgb=c(PURPLE); bar.line.fill.background()
    if label:
        text(slide, .56,.27,8,.23, label.upper(), 11, MUTED, bold=True)
    line(slide,.54,7.08,12.8,7.08,BORDER,1)
    text(slide,.56,7.14,7,.18,'STUDYCOACH  /  COMP4431  /  INITIAL PROTOTYPE DRAFT',9,MUTED)
    if num is not None: text(slide,12.33,7.13,.45,.19,f'{num:02d}',9,MUTED,align=PP_ALIGN.RIGHT)

def shape(slide,x,y,w,h,fill=PANEL,radius=True,line_col=BORDER):
    s=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb=c(fill)
    s.line.color.rgb=c(line_col)
    return s

def line(slide,x1,y1,x2,y2,col=BORDER,width=1):
    s=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    s.line.color.rgb=c(col); s.line.width=Pt(width); return s

def text(slide,x,y,w,h,body,size=18,col=WHITE,bold=False,align=None,leading=None):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=box.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=Inches(.02); tf.margin_right=Inches(.02)
    tf.margin_top=Inches(.02); tf.margin_bottom=Inches(.02)
    for n, content in enumerate(str(body).split('\n')):
        p=tf.paragraphs[0] if n==0 else tf.add_paragraph()
        p.text=content; p.alignment=align or PP_ALIGN.LEFT
        p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=c(col)
        if leading is not None: p.space_after=Pt(leading)
    return box

def heading(slide, title, sub, chapter, num):
    bg(slide, chapter, num)
    text(slide,.63,.76,11.6,.7,title,31,WHITE,True)
    if sub: text(slide,.65,1.56,11.7,.6,sub,16,MUTED)

def pill(slide,x,y,w,name,color=PURPLE):
    shape(slide,x,y,w,.4,fill=PANEL2)
    text(slide,x+.13,y+.085,w-.2,.21,name,11,color,True)

def card(slide,x,y,w,h,header,body,accent=PURPLE,headsize=17,body_size=13):
    shape(slide,x,y,w,h)
    shape(slide,x+.2,y+.25,.06,.35,accent,False,accent)
    text(slide,x+.4,y+.24,w-.59,.42,header,headsize,WHITE,True)
    text(slide,x+.27,y+.83,w-.54,h-1.0,body,body_size,MUTED)

def circle(slide,x,y,d,fill=PURPLE):
    s=slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x),Inches(y),Inches(d),Inches(d))
    s.fill.solid();s.fill.fore_color.rgb=c(fill);s.line.fill.background()

def step(slide,x,y,w,num,title_,description,accent=PURPLE):
    shape(slide,x,y,w,1.35)
    circle(slide,x+.18,y+.2,.43,accent)
    text(slide,x+.27,y+.305,.22,.2,str(num),11,NAVY,True,PP_ALIGN.CENTER)
    text(slide,x+.77,y+.18,w-.85,.4,title_,16,WHITE,True)
    text(slide,x+.78,y+.64,w-.9,.49,description,12,MUTED)

# 01
s=prs.slides.add_slide(BLANK);bg(s,'Final project / domain-specific chatbot',1)
shape(s,8.97,.8,3.65,5.48,PANEL)
text(s,9.35,1.31,3,.52,'AI Learning Flow',21,WHITE,True)
for i,(a,b) in enumerate([('01','Ask a question'),('02','Retrieve evidence'),('03','Practise MCQs'),('04','Track weak topics')]):
    yy=2.15+i*.86
    circle(s,9.4,yy,.42,[PURPLE,CYAN,GREEN,GOLD][i]); text(s,9.51,yy+.1,.22,.2,a,9,NAVY,True)
    text(s,10.06,yy+.075,2.12,.36,b,15,WHITE)
    if i<3: line(s,9.61,yy+.46,9.61,yy+.8,BORDER,2)
text(s,.74,1.35,7.83,.95,'STUDYCOACH',48,WHITE,True)
text(s,.77,2.44,7.2,1.21,'A grounded AI tutor that turns study notes into answers, practice, and progress.',26,MUTED)
pill(s,.76,4.40,2.45,'RAG + SOURCES',CYAN)
pill(s,3.36,4.40,2.36,'EXPLAINABLE QUIZZES',PURPLE)
pill(s,5.92,4.40,2.31,'LEARNING ANALYTICS',GREEN)
text(s,.79,6.03,7.65,.6,'Hubert0517   ·   Team Member 2   ·   Team Member 3   |   COMP4431',15,WHITE)

# 02
s=prs.slides.add_slide(BLANK);heading(s,'Students need more than answers','Project motivation: the gap between knowing and understanding','The problem',2)
card(s,.7,2.42,3.77,3.24,'Unverified explanations','Generic chatbots may answer confidently without showing where the information came from.',RED)
card(s,4.79,2.42,3.77,3.24,'Passive reading','Reviewing long lectures does not automatically provide active recall or feedback.',GOLD)
card(s,8.88,2.42,3.77,3.24,'Invisible weaknesses','Students often do not know which topics need attention until the test.',PURPLE)
text(s,1.28,6.23,11,.35,'Design objective  →  Grounding + Active Recall + Personalised Revision',18,CYAN,True,PP_ALIGN.CENTER)

# 03
s=prs.slides.add_slide(BLANK);heading(s,'The complete study loop','Four connected features, built for introductory Artificial Intelligence','Product',3)
card(s,.75,2.37,5.77,1.67,'01   DOMAIN Q&A','Ask about A*, minimax, Naive Bayes, evaluation metrics and more.',PURPLE,18,13)
card(s,6.75,2.37,5.77,1.67,'02   TRACEABLE EVIDENCE','Source filename, Markdown section or PDF page for each retrieved passage.',CYAN,18,13)
card(s,.75,4.3,5.77,1.67,'03   PRACTICE LAB','Multiple-choice questions, automatic grading and explanations.',GREEN,18,13)
card(s,6.75,4.3,5.77,1.67,'04   LEARNING ANALYTICS','Local performance dashboard with per-topic weakness detection.',GOLD,18,13)

# 04
s=prs.slides.add_slide(BLANK);heading(s,'Architecture: from a file to an answer','Lightweight, inspectable retrieval-augmented workflow','Technical system',4)
items=[('Study notes','PDF / Markdown / TXT'),('Parsing & chunking','PyMuPDF + metadata'),('Hybrid retrieval','TF-IDF + BM25'),('Answer engine','LLM API or extracts')]
for i,(h,b) in enumerate(items):
    x=.72+i*3.12
    shape(s,x,2.58,2.83,1.63,PANEL2)
    text(s,x+.22,2.85,2.41,.38,h,17,WHITE,True,PP_ALIGN.CENTER)
    text(s,x+.22,3.37,2.41,.40,b,13,CYAN,False,PP_ALIGN.CENTER)
    if i<3:
        text(s,x+2.88,3.13,.25,.3,'›',26,PURPLE,True)
shape(s,1.36,4.78,10.64,1.17,PANEL)
text(s,1.67,5.06,9.99,.6,'SOURCE INSPECTOR   ·   Filename  /  Section  /  Page number  /  Retrieved text',18,WHITE,True,PP_ALIGN.CENTER)
text(s,1.7,6.37,9.8,.35,'Online mode sends retrieved excerpts to a configured OpenAI-compatible endpoint.',13,MUTED,False,PP_ALIGN.CENTER)

# 05
s=prs.slides.add_slide(BLANK);heading(s,'RAG makes the response inspectable','End-to-end question and source evidence workflow','Evidence',5)
shape(s,.69,2.31,11.95,.67,PANEL2)
text(s,1.02,2.48,11.21,.3,'QUESTION   “Explain alpha-beta pruning and when a branch is cut off.”',18,WHITE,True)
card(s,.69,3.32,5.8,2.6,'RETRIEVED SOURCE','02_Adversarial_Search.md  ·  Alpha-Beta Pruning\n\n“... If alpha >= beta at a node, the remaining children can be pruned ...”',CYAN,16,12)
card(s,6.79,3.32,5.84,2.6,'OUTPUT MODES','LLM configured: grounded explanation with [1] references.\n\nOffline fallback: labelled source extracts for direct reading.',PURPLE,16,12)
text(s,1.3,6.33,11.0,.4,'Key principle: the passage, filename and location are inspectable by the student.',16,GREEN,True,PP_ALIGN.CENTER)

# 06
s=prs.slides.add_slide(BLANK);heading(s,'Practice Lab: active recall','Questions contain 4 unique options, 1 valid answer, and an explanation','Additional feature',6)
shape(s,.76,2.35,7.76,3.73,PANEL)
text(s,1.08,2.68,6.9,.5,'Q. What does a MIN node do in minimax?',18,WHITE,True)
for i,opt in enumerate(['A. Select the maximum child value','B. Select the minimum child value','C. Select the mean child value','D. Ignore its children']):
    yy=3.4+i*.53
    shape(s,1.13,yy,.24,.24,PURPLE if i==1 else PANEL3,True,PURPLE if i==1 else BORDER)
    text(s,1.55,yy-.03,6.5,.34,opt,14,GREEN if i==1 else MUTED,i==1)
card(s,8.85,2.35,3.71,1.68,'GENERATION','LLM + document excerpts\nor curated offline bank',CYAN,15,12)
card(s,8.85,4.25,3.71,1.83,'AFTER SUBMISSION','Score, correct answer, explanation and topic reference',GREEN,15,12)

# 07
s=prs.slides.add_slide(BLANK);heading(s,'Learning Analytics: targeted revision','Aggregated from student quiz attempts stored in local SQLite','Additional feature',7)
for i,(n,h,b) in enumerate([('1','SAVE','Record each question and whether the answer is correct.'),('2','AGGREGATE','Compute per-topic correct / attempted percentages.'),('3','RECOMMEND','Suggest the lowest-accuracy topic for practice.')]):
    step(s,.83,2.4+i*1.32,11.65,n,h,b,[PURPLE,CYAN,GREEN][i])
shape(s,1.18,6.47,11,.38,PANEL2)
text(s,1.55,6.54,10.3,.23,'Local SQLite database  ·  No authentication  ·  Single-device classroom prototype',12,MUTED,False,PP_ALIGN.CENTER)

# 08
s=prs.slides.add_slide(BLANK);heading(s,'Retrieval benchmark & unit tests','Offline retrieval benchmark on the eight built-in AI study documents','Evaluation',8)
shape(s,.73,2.32,5.66,2.49,PANEL2)
text(s,1.06,2.62,5.05,.92,'16 / 16',43,CYAN,True)
text(s,1.11,3.59,4.99,.71,'Source Hit@3 (Retrieval Benchmark Only)\n16 hand-labelled in-domain retrieval queries',15,WHITE)
shape(s,6.73,2.32,5.66,2.49,PANEL2)
text(s,7.07,2.62,5.04,.92,'16 / 16',43,GREEN,True)
text(s,7.12,3.59,4.99,.71,'Backend unit tests passed\nParsing · retrieval · quiz · SQLite',15,WHITE)
shape(s,.73,5.2,11.65,1.19,PANEL)
text(s,1.06,5.42,10.8,.74,'Scope note: 16/16 measures passage retrieval (Source Hit@3) and unit tests only. It does NOT measure end-to-end LLM generation accuracy or unseen PDF recall.',15,GOLD)

# 09
s=prs.slides.add_slide(BLANK);heading(s,'7-minute live demonstration','End-to-end student revision workflow','Demo',9)
for i,(num,title_,desc) in enumerate([('01','Ask','Alpha-beta pruning'),('02','Inspect','Actual source excerpt'),('03','Practise','MCQ → feedback'),('04','Review','Progress → weak topic')]):
    x=.83+(i%2)*6.05;y=2.43+(i//2)*1.86
    shape(s,x,y,5.67,1.55,PANEL)
    circle(s,x+.29,y+.37,.68,[PURPLE,CYAN,GREEN,GOLD][i]);text(s,x+.38,y+.57,.48,.24,num,13,NAVY,True,PP_ALIGN.CENTER)
    text(s,x+1.18,y+.22,4.1,.44,title_,21,WHITE,True)
    text(s,x+1.2,y+.83,4.2,.4,desc,15,MUTED)
text(s,.95,6.44,11.6,.32,'Offline reference mode also supports passage retrieval, citations, curated quizzes, and analytics.',13,GOLD,False,PP_ALIGN.CENTER)

# 10
s=prs.slides.add_slide(BLANK);heading(s,'Team responsibilities, limitations & future work','Module ownership and technical boundaries','Wrap-up',10)
for i,(head,member,role) in enumerate([
    ('DOCUMENT & RAG','Hubert0517','Parsing / Chunking / Hybrid Index'),
    ('UI & LLM CLIENT','Team Member 2','Streamlit / Uploads / Integration'),
    ('QUIZ & ANALYTICS','Team Member 3','Quiz Validation / SQLite / Benchmark'),
]):
    x=.72+i*4.23
    card(s,x,2.39,3.93,2.1,head,member+'\n'+role,[PURPLE,CYAN,GREEN][i],17,12)
shape(s,.73,4.87,11.89,1.6,PANEL)
text(s,1.02,5.11,5.4,.36,'LIMITATIONS',17,GOLD,True)
text(s,1.02,5.55,5.43,.7,'Lexical retrieval scope · API dependency · No OCR · Local SQLite storage',13,MUTED)
line(s,6.66,5.12,6.66,6.27,BORDER,1)
text(s,7.0,5.11,5.18,.36,'NEXT STEPS',17,CYAN,True)
text(s,7.0,5.55,5.13,.7,'Expanded lecture corpus · answer faithfulness checks · multi-user auth',13,MUTED)

prs.save(OUT)
print(f"[Legacy Draft Script] Generated prototype slides at: {OUT}")
print("Note: This script produces an early prototype deck and differs from the final presentation.")
