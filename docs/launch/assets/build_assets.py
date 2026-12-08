from pathlib import Path
from xml.sax.saxutils import escape
import cairosvg, subprocess, json, hashlib
from PIL import Image
P=Path(__file__).resolve().parent; P.mkdir(exist_ok=True)
BG='#070706'; PANEL='#11100e'; LINE='#3a342b'; BONE='#e4dbc9'; TEXT='#e7e1d7'; MUT='#b3aa9d'; BLUE='#839cac'; AMB='#e2bc69'; INK='#201e19'; PAPER='#dcd3bf'
SER='EB Garamond, Georgia, serif'; SANS='Inter, Arial, sans-serif'; MONO='DejaVu Sans Mono, monospace'
def t(x,y,s,size=24,color=TEXT,f=SANS,weight=400,anchor='start',space=0):
 return f'<text x="{x}" y="{y}" fill="{color}" font-family="{f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{space}">{escape(s)}</text>'
def rect(x,y,w,h,fill='none',stroke='none',sw=1):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x,y,x2,y2,c=LINE,sw=1,dash=''):return f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{sw}" fill="none" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def path(d,c=LINE,sw=1,dash=''):return f'<path d="{d}" stroke="{c}" stroke-width="{sw}" fill="none" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def circ(x,y,r,fill='none',stroke=LINE,sw=1,dash=''):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def multi(x,y,ss,size=24,leading=32,color=TEXT,f=SANS,weight=400):return ''.join(t(x,y+i*leading,s,size,color,f,weight) for i,s in enumerate(ss))
def small(x,y,s,color=MUT,anchor='start'):return t(x,y,s,15,color,MONO,400,anchor,1)
def doc(x,y,w,h,k,ls,active=False):
 return rect(x,y,w,h,PAPER if active else PANEL, 'none' if active else LINE)+small(x+17,y+27,k,INK if active else MUT)+line(x+17,y+41,x+w-17,y+41,'#a39884' if active else LINE)+multi(x+17,y+69,ls,21,27,INK if active else TEXT,SER)
def svg(name,w,h,body,desc):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(desc)}</title>{rect(0,0,w,h,BG)}{body}</svg>'
 (P/f'{name}.svg').write_text(s); cairosvg.svg2png(bytestring=s.encode(),write_to=str(P/f'{name}.png'),scale=1.5)
def head(num,label,w=1200):return small(44,40,'LIVING WIKI KIT  /  '+num)+small(w-44,40,label,MUT,'end')+line(44,58,w-44,58)
def footer(s,w=1200,h=560):return line(44,h-53,w-44,h-53)+small(44,h-27,s)
# Hero: editorial title on left, a grounded constellation of a study on right.
b=head('01','A FIELD OF KNOWLEDGE')+t(44,154,'Living Wiki Kit',73,BONE,SER)+multi(44,225,['Build on what','you know.'],64,62,TEXT,SER)+multi(47,365,['Keep track of how you know it.'],30,34,AMB,SER)+multi(47,416,['A knowledge base that grows with your work.'],21,28,MUT,SANS)
b+=line(650,89,650,479)+small(683,105,'ONE STUDY / MANY SOURCES')
b+=path('M802 193L933 270L1065 180',BLUE,1.4)+path('M933 270L1066 362',AMB,1.4)+path('M802 193L807 367L933 270',LINE,1.4,'4 7')
b+=doc(685,134,170,102,'01 / INTERVIEW',['“I could not see','the delivery fee.”'],True)+doc(983,126,174,106,'02 / TEST',['Two changes.','One completion.'])
b+=circ(933,270,57,BG,LINE,1.4)+circ(933,270,44,BG,BONE,1.3)+circ(933,270,25,'none',LINE,1)+t(933,265,'Checkout',20,BONE,SER,400,'middle')+t(933,285,'study',20,BONE,SER,400,'middle')
b+=circ(807,367,15,BG,BLUE,2,'4 4')+small(683,405,'POSSIBLE EXPLANATION',BLUE)+t(683,431,'Candidate, not a fact',19,MUT,SANS)
b+=circ(1066,362,14,BG,AMB,2)+circ(1066,362,6,AMB,AMB)+small(1157,405,'03 / CORRECTION',AMB,'end')+t(1157,431,'Cause not isolated',19,TEXT,SANS,400,'end')
b+=footer('PRESERVE THE MATERIAL  /  CONNECT IDEAS  /  REVISE WITH EVIDENCE',h=552)
svg('hero',1200,552,b,'Build on what you know. Keep track of how you know it.')
# Story: actual quotes, no UI impersonation
b=head('02','ILLUSTRATED EXAMPLE')+t(44,111,'What changed at checkout?',49,BONE,SER)
b+=doc(44,150,334,160,'01 / CUSTOMER INTERVIEW',['“I stopped at checkout because','I could not see the delivery fee.”'],True)
b+=doc(398,150,358,160,'02 / USABILITY TEST',['Participant B completed checkout.','The fee display and button label','had both changed.'])
b+=doc(776,150,380,160,'03 / OWNER CORRECTION',['“We cannot attribute the','improvement to the fee alone.”'])
b+=path('M211 310V342H590 M577 310V342 M966 310V342H610',LINE,1.5)+line(590,342,610,342,BLUE,2)
b+=rect(44,368,535,140,PANEL,LINE)+small(63,398,'EARLIER AI READING',BLUE)+multi(63,434,['Showing the fee caused completion.'],27,32,MUT,SER)+line(63,426,505,426,BLUE,1.1)+t(63,478,'Superseded candidate · not established evidence',16,MUT)
b+=rect(599,368,557,140,PANEL,AMB,1)+small(619,398,'CURRENT READING',AMB)+multi(619,434,['Completion followed both changes.','The cause is unknown.'],27,30,TEXT,SER)
b+=footer('FICTIONAL MATERIAL  /  EARLIER READING AND ORIGINALS REMAIN AVAILABLE',h=575)
svg('story',1200,575,b,'Fictional checkout study showing observations, correction and revised reading.')
# Lifecycle
b=head('03','THE WORKFLOW')+t(44,112,'Keep the work moving.',48,BONE,SER)
steps=[('01','Bring material',['Documents, notes,','supported files.']),('02','Connect ideas',['Create records and','propose relationships.']),('03','Ask & trace',['Find an answer;','follow the source.']),('04','Revise',['Record a correction;','keep prior wording.'])]
for i,(n,title,ls) in enumerate(steps):
 x=44+i*290; b+=line(x,163,x+242,163,LINE)+small(x,190,n,AMB if i==3 else MUT)+t(x,228,title,35,BONE,SER)+multi(x,271,ls,20,27,MUT)
 if i<3:b+=line(x+247,202,x+276,202,BLUE,1.4)+path(f'M{x+268} 196L{x+276} 202L{x+268} 208',BLUE,1.4)
b+=path('M1040 315V358H170V315',AMB,1.5,'5 6')+path('M164 324L170 315L176 324',AMB,1.5)+t(605,393,'New material and corrections feed the next round.',22,AMB,SER,400,'middle')
b+=rect(44,427,1112,64,PANEL,LINE)+rect(64,447,17,17,BONE)+t(98,462,'Preserved originals and recorded history stay underneath the whole process.',20,TEXT)
b+=footer('A CONTINUOUS PRACTICE, NOT A ONE-TIME IMPORT',h=558)
svg('lifecycle',1200,558,b,'Continuous workflow: bring material, connect ideas, ask and trace, revise.')
# Trace
b=head('04','THE ROUTE BACK')+t(44,112,'Read the answer. Then read its source.',48,BONE,SER)
cols=[(44,247,'01 / ANSWER',['The cause is','unknown.'],AMB),(322,247,'02 / RECORD',['Revised reading','with source links.'],BONE),(600,247,'03 / PASSAGE',['“The button label','also changed.”'],BLUE),(878,278,'04 / ORIGINAL',['02-test.txt','Original bytes'],BONE)]
for i,(x,w,k,ls,c) in enumerate(cols):
 b+=rect(x,160,w,178,PAPER if i==3 else PANEL, 'none' if i==3 else LINE)+small(x+17,191,k,INK if i==3 else c)+line(x+17,206,x+w-17,206,'#a39884' if i==3 else LINE)+multi(x+17,245,ls,27,33,INK if i==3 else TEXT,SER)
 if i<3:b+=line(x+w+5,249,x+w+25,249,BLUE,1.7)+path(f'M{x+w+18} 243L{x+w+25} 249L{x+w+18} 255',BLUE,1.7)
b+=small(44,378,'WHAT THE ROUTE TELLS YOU',AMB)+multi(44,415,['Where the statement came from, what it refers to,','and which parts are evidence or interpretation.'],25,32,TEXT,SER)
b+=small(878,378,'INTEGRITY CHECK',MUT)+multi(878,413,['SHA-256 detects','changes to the file.'],23,30,MUT,SER)
b+=footer('A TRACE SUPPORTS INSPECTION. IT DOES NOT PROVE A CONCLUSION.',h=520)
svg('trace',1200,520,b,'Trace from answer to record, extracted passage and original file.')
# A short illustrated motion sequence, designed for GitHub/static viewing.
frames=[('01 / BEGIN WITH A QUESTION','Why did checkout improve?',['A customer interview and a usability test','contain clues, but not a complete explanation.'], '01 / INTERVIEW','“I could not see the delivery fee.”','02 / TEST','Two things changed.'),('02 / PRESERVE THE MATERIAL','Keep the notes intact.',['The original files remain available.','The wiki creates searchable records.'],'ORIGINAL FILE','01-interview.txt','ORIGINAL FILE','02-test.txt'),('03 / CONNECT IDEAS','Let AI propose an explanation.',['A possible relationship can be explored','without treating it as established evidence.'],'AI CANDIDATE','Showing the fee caused completion.','STATUS','Unconfirmed interpretation'),('04 / FOLLOW THE SOURCE','Read what the test actually says.',['The fee display changed. So did the button label.','The observation does not isolate a cause.'],'SOURCE PASSAGE','“The button label also changed.”','STATUS','Observation, not causal proof'),('05 / RECORD THE CORRECTION','Change the current reading.',['The owner’s words become another source.','The earlier reading remains visible.'],'OWNER CORRECTION','“We cannot attribute the improvement to the fee alone.”','EARLIER READING','Superseded candidate'),('06 / CONTINUE THE WORK','Keep the question open.',['Completion followed both changes. The cause is unknown.','The next test can investigate one change at a time.'],'CURRENT READING','Cause not isolated.','NEXT QUESTION','What happens if only the fee changes?')]
# use wrap with exact sizing using PIL measurement conservative
import textwrap,tempfile
D=Path(tempfile.mkdtemp(prefix='lwkframes'))
for i,(k,title,ls,k1,v1,k2,v2) in enumerate(frames):
 b=head('STUDY',f'{i+1:02d} / 06')+small(44,113,k,AMB)+t(44,183,title,55,BONE,SER)+multi(47,235,ls,24,33,MUT)
 b+=rect(44,322,540,154,PANEL,LINE)+small(63,353,k1,BLUE if i in (2,3) else MUT)+multi(63,393,textwrap.wrap(v1,42),27,30,TEXT,SER)
 b+=rect(604,322,552,154,PANEL,AMB if i>=4 else LINE)+small(623,353,k2,AMB if i>=4 else MUT)+multi(623,393,textwrap.wrap(v2,41),27,30,TEXT,SER)
 b+=footer('FICTIONAL ILLUSTRATION  /  NOT A SOFTWARE RECORDING',h=540)
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="540" viewBox="0 0 1200 540">{rect(0,0,1200,540,BG)}{b}</svg>'
 cairosvg.svg2png(bytestring=s.encode(),write_to=str(D/f'{i:02}.png'))
ims=[Image.open(D/f'{i:02}.png').convert('RGB') for i in range(6)]
ims[0].save(P/'walkthrough.gif',save_all=True,append_images=ims[1:],duration=4500,loop=0,optimize=True)
ims[0].save(P/'walkthrough-still.png')
concat=D/'frames.txt';concat.write_text(''.join(f"file '{D/f'{i:02}.png'}'\nduration 5\n" for i in range(6))+f"file '{D/'05.png'}'\n")
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-t','30','-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','fast','-crf','20','-movflags','+faststart',str(P/'walkthrough.mp4')],check=True)
print('assets',[(x.name,x.stat().st_size) for x in P.iterdir()])
