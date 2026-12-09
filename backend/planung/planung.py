"""Standalone MVP 0.2; synthetic data only. Python 3.10+, openpyxl."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from html import escape
import argparse

@dataclass(frozen=True)
class Exam:
    id: str
    candidate: str
    group: str
    subject: str
    examiner: str
    assessor: str
    priority: bool = False
    duration: int = 15
    preparation: int = 30

@dataclass(frozen=True)
class Session:
    start: datetime
    end: datetime
    room: str
    prep_room: str
    group: str
    chair: str
    supervisor: str
    prep_capacity: int = 2

@dataclass(frozen=True)
class Slot:
    exam: Exam
    session: Session
    start: datetime
    @property
    def end(self): return self.start + timedelta(minutes=self.exam.duration)
    @property
    def prep(self): return self.start - timedelta(minutes=self.exam.preparation)
    @property
    def people(self): return {self.exam.examiner,self.exam.assessor,self.session.chair,self.session.supervisor}

def overlap(a,b,c,d): return a < d and c < b

def conflicts(slot, plan, unavailable=()):
    e,s=slot.exam,slot.session
    errors=[]
    if e.duration<=0 or e.preparation<0 or not all((e.id,e.candidate,e.examiner,e.assessor,s.chair,s.supervisor,s.room,s.prep_room)) or e.examiner==e.assessor: errors.append('Ungültige Stammdaten')
    if s.group!=e.group or slot.prep<s.start or slot.end>s.end: errors.append('Außerhalb Halbtag/Klasse')
    for person,a,b in unavailable:
        if person in slot.people and overlap(slot.start,slot.end,a,b): errors.append('Lehrperson nicht verfügbar')
        if person==e.candidate and overlap(slot.prep,slot.end,a,b): errors.append('Kandidat nicht verfügbar')
    prep_events=[(slot.prep,1),(slot.start,-1)] if e.preparation else []
    for other in plan:
        if other.exam.id==e.id: errors.append('Prüfung doppelt')
        if overlap(slot.start,slot.end,other.start,other.end):
            if s.room==other.session.room: errors.append('Raum doppelt')
            if slot.people & other.people: errors.append('Kommission doppelt')
        if e.candidate==other.exam.candidate and overlap(slot.prep,slot.end,other.prep,other.end): errors.append('Kandidat doppelt')
        if s.prep_room==other.session.prep_room and other.exam.preparation and overlap(slot.prep,slot.start,other.prep,other.start):
            prep_events.extend([(max(slot.prep,other.prep),1),(min(slot.start,other.start),-1)])
        if s.room==other.session.prep_room and overlap(slot.start,slot.end,other.prep,other.start): errors.append('Raum in Vorbereitung belegt')
        if s.prep_room==other.session.room and overlap(slot.prep,slot.start,other.start,other.end): errors.append('Vorbereitungsraum belegt')
    count=0
    for _,delta in sorted(prep_events):
        count+=delta
        if count>s.prep_capacity: errors.append('Vorbereitungskapazität überschritten'); break
    return sorted(set(errors))

def schedule(exams,sessions,unavailable=()):
    if len({e.id for e in exams})!=len(exams): raise ValueError('Doppelte Prüfungs-ID')
    plan=[]; pending=[]
    for e in sorted(exams,key=lambda e:(not e.priority,e.id)):
        options=[]
        for s in sessions:
            if s.group!=e.group or e.duration<=0 or e.preparation<0: continue
            t=s.start+timedelta(minutes=e.preparation)
            while t+timedelta(minutes=e.duration)<=s.end:
                options.append(Slot(e,s,t)); t+=timedelta(minutes=5)
        reasons=set()
        for slot in sorted(options,key=lambda x:(x.start,x.session.room)):
            errors=conflicts(slot,plan,unavailable)
            if not errors: plan.append(slot); break
            reasons.update(errors)
        else: pending.append((e.id,', '.join(sorted(reasons)) or 'Kein passendes Zeitfenster'))
    return sorted(plan,key=lambda x:(x.start,x.session.room)),pending

def validate(plan,unavailable=()):
    return [(s.exam.id,err) for i,s in enumerate(plan) for err in conflicts(s,plan[:i]+plan[i+1:],unavailable)]

def demo():
    exams=[]; sessions=[]
    for g,group in enumerate(('5AHWIM','5BHWII','5CHWIL')):
        for i in range(10):
            for j,subject in enumerate(('Religion' if i<2 else 'Wahlfach','Betriebstechnik')):
                exams.append(Exam(f'P{g}{i:02}{j}',f'Demo-{g+1}-{i+1:02}',group,subject,'R' if i<2 and j==0 else f'L{g}-{j}',f'B{g}',i<2 and j==0))
        for day in (14,15):
            for hour in (8,13):
                sessions.append(Session(datetime(2027,6,day,hour),datetime(2027,6,day,hour+4),f'R{g+1}',f'V{g+1}',group,f'C{g}',f'J{g}'))
    unavailable=[('R',datetime(2027,6,14,8),datetime(2027,6,14,9))]
    return exams,sessions,unavailable

HEAD=['ID','Klasse','Kandidat','Fach','Datum','Vorbereitung','Beginn','Ende','Raum','Vorbereitungsraum','Prüfer','Beisitzer','Vorsitz','Jahrgangsvorstand']
def rows(plan):
    return [[x.exam.id,x.exam.group,x.exam.candidate,x.exam.subject,x.start.strftime('%d.%m.%Y'),x.prep.strftime('%H:%M'),x.start.strftime('%H:%M'),x.end.strftime('%H:%M'),x.session.room,x.session.prep_room,x.exam.examiner,x.exam.assessor,x.session.chair,x.session.supervisor] for x in plan]

def export(plan,pending,out):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb=Workbook(); ws=wb.active; ws.title='Gesamtplan'
    def fill(ws,head,data):
        ws.append(head)
        for row in data: ws.append(row)
        for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='183C56')
        ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
        for i,col in enumerate(ws.columns,1): ws.column_dimensions[get_column_letter(i)].width=min(65,max(12,max(len(str(c.value or '')) for c in col)+3))
    fill(ws,HEAD,rows(plan))
    for group in sorted({s.exam.group for s in plan}):
        fill(wb.create_sheet(group),HEAD,rows([s for s in plan if s.exam.group==group]))
    fill(wb.create_sheet('Offene Prüfungen'),['ID','Grund'],pending)
    fill(wb.create_sheet('Hinweise'),['Parameter','Wert'],[['Status','Demo – synthetische Daten'],['Regeln','Nicht vom Auftraggeber freigegeben'],['Prüfungsdauer','15 min'],['Vorbereitung','30 min'],['Aufsicht','Nicht implementiert']])
    wb.save(out/'pruefungsplan.xlsx')
    def table(head,data): return '<table><thead><tr>'+''.join('<th>'+escape(str(v))+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in r)+'</tr>' for r in data)+'</tbody></table>'
    html='''<!doctype html><html lang="de"><meta charset="utf-8"><title>RDP Planungsdemo</title><style>body{font:15px system-ui;margin:32px;color:#183c56;background:#f5f7fa}h1{font-size:30px}section{background:white;padding:20px;margin:20px 0;border-radius:10px;overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:9px;border-bottom:1px solid #dce4ea;white-space:nowrap}th{background:#183c56;color:white}tr:nth-child(even){background:#f0f5f8}input{padding:10px;width:300px}</style><h1>RDP · Planungsmodul V0.2</h1><p>Klenti Zoto | Synthetische Daten | Nicht freigegebene Demo-Regeln</p>'''
    html+=f'<section><h2>{len(plan)} geplant · {len(pending)} offen</h2><p>Greedy-Verfahren | 15 Minuten Prüfung | 30 Minuten Vorbereitung</p><input id="q" placeholder="Klasse, Kandidat oder Fach filtern" oninput="document.querySelectorAll(\' #plan tbody tr\').forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(this.value.toLowerCase()))"></section><section id="plan">'+table(HEAD,rows(plan))+'</section><section><h2>Offene Prüfungen</h2>'+table(['ID','Grund'],pending)+'</section></html>'
    (out/'vorschau.html').write_text(html,encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--ausgabe',type=Path,default=Path(__file__).parent/'ausgabe'); a=p.parse_args(); a.ausgabe.mkdir(parents=True,exist_ok=True)
    exams,sessions,unavailable=demo(); plan,pending=schedule(exams,sessions,unavailable); errors=validate(plan,unavailable)
    if errors: raise RuntimeError(errors)
    export(plan,pending,a.ausgabe); print(f'{len(plan)} geplant, {len(pending)} offen, {len(errors)} Konflikte. Ausgabe: {a.ausgabe}')
